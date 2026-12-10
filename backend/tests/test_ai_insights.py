import json
from datetime import datetime, timezone

from app.main import app
from app.services.ai.base import AIProviderError, AIUnavailableError
from app.services.ai.cloud import CloudProvider
from app.services.ai.factory import get_ai_provider
from app.services.ai.ollama import OllamaProvider

INSIGHT = {
    "summary": "Hyvä viikko.",
    "strengths": ["Treenasit säännöllisesti"],
    "recommendations": ["Lisää yksi pitkä lenkki"],
    "caveats": ["Dataa on vähän"],
}


class FakeProvider:
    def __init__(self):
        self.contexts = []

    async def generate_insight(self, context):
        self.contexts.append(context)
        return INSIGHT

    async def stream_insight(self, context):
        for part in ['{"summary": "Hyvä viikko.", ', '"strengths": [], "recommendations": [], "caveats": []}']:
            yield part


class DownProvider:
    async def generate_insight(self, context):
        raise AIUnavailableError("AI service is not reachable, is Ollama running?")

    async def stream_insight(self, context):
        raise AIUnavailableError("AI service is not reachable, is Ollama running?")
        yield ""


class BrokenProvider:
    async def generate_insight(self, context):
        raise AIProviderError("AI provider returned an error (500)")


def use_provider(provider):
    app.dependency_overrides[get_ai_provider] = lambda: provider


def add_session_today(client, headers, name):
    session_at = datetime.now(timezone.utc).replace(hour=12, minute=0, second=0, microsecond=0)
    client.post("/sessions", headers=headers, json={"name": name, "session_at": session_at.isoformat()})


def test_success_returns_structured_fields(client, auth_headers):
    use_provider(FakeProvider())

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 200
    body = response.json()
    assert body["period"] == "week"
    assert body["summary"] == INSIGHT["summary"]
    assert body["strengths"] == INSIGHT["strengths"]
    assert body["recommendations"] == INSIGHT["recommendations"]
    assert body["caveats"] == INSIGHT["caveats"]
    assert body["cached"] is False


def test_second_call_uses_cache(client, auth_headers):
    provider = FakeProvider()
    use_provider(provider)

    client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.json()["cached"] is True
    assert len(provider.contexts) == 1

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week", "refresh": True})
    assert response.json()["cached"] is False
    assert len(provider.contexts) == 2


def test_context_only_has_own_sessions(client, user_a, user_b):
    provider = FakeProvider()
    use_provider(provider)
    add_session_today(client, user_a["headers"], "A:n sessio")
    add_session_today(client, user_b["headers"], "B:n sessio 1")
    add_session_today(client, user_b["headers"], "B:n sessio 2")

    client.post("/ai/insights", headers=user_a["headers"], json={"period": "week"})
    context = provider.contexts[0]
    assert context["stats"]["session_count"] == 1
    assert [s["name"] for s in context["sessions"]] == ["A:n sessio"]


def test_provider_unavailable_returns_503(client, auth_headers):
    use_provider(DownProvider())

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 503
    assert "not reachable" in response.json()["detail"]


def test_provider_error_returns_502(client, auth_headers):
    use_provider(BrokenProvider())

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 502


def test_cloud_stub_returns_503(client, auth_headers):
    use_provider(CloudProvider())

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 503
    assert response.json()["detail"] == "Cloud AI provider is not configured"


def test_ollama_not_running_returns_503(client, auth_headers):
    use_provider(OllamaProvider("http://127.0.0.1:1", "test-model", 5))

    response = client.post("/ai/insights", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 503


def test_insights_require_login(client):
    use_provider(FakeProvider())
    assert client.post("/ai/insights", json={"period": "week"}).status_code == 401


def test_invalid_period_returns_422(client, auth_headers):
    use_provider(FakeProvider())
    response = client.post("/ai/insights", headers=auth_headers, json={"period": "year"})
    assert response.status_code == 422


def read_events(text):
    events = []
    for block in text.strip().split("\n\n"):
        lines = block.split("\n")
        events.append((lines[0].removeprefix("event: "), json.loads(lines[1].removeprefix("data: "))))
    return events


def test_stream_success_ends_with_done(client, auth_headers):
    use_provider(FakeProvider())

    response = client.post("/ai/insights/stream", headers=auth_headers, json={"period": "week"})
    assert response.status_code == 200
    events = read_events(response.text)
    assert [name for name, data in events] == ["token", "token", "done"]
    assert events[-1][1]["summary"] == "Hyvä viikko."


def test_stream_failure_sends_error_event(client, auth_headers):
    use_provider(DownProvider())

    response = client.post("/ai/insights/stream", headers=auth_headers, json={"period": "week"})
    events = read_events(response.text)
    assert events == [("error", {"status": 503, "detail": "AI service is not reachable, is Ollama running?"})]
