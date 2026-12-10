from datetime import datetime, timedelta, timezone

OCTOBER = "from=2026-10-01T00:00:00Z&to=2026-10-31T23:59:59Z"


def running_session(client, headers, session_at, duration, distance, intensity):
    running = None
    for activity in client.get("/activity-types", headers=headers).json():
        if activity["slug"] == "running":
            running = activity

    measurements = []
    for link in running["unit_links"]:
        if link["unit_type"]["slug"] == "duration_min":
            measurements.append({"unit_type_id": link["unit_type_id"], "actual_value": duration})
        if link["unit_type"]["slug"] == "distance_km":
            measurements.append({"unit_type_id": link["unit_type_id"], "actual_value": distance})

    client.post("/sessions", headers=headers, json={
        "name": "Juoksu",
        "session_at": session_at,
        "intensity": intensity,
        "items": [{"activity_type_id": running["id"], "measurements": measurements}],
    })


def create_two_users(client, user_a, user_b):
    a = user_a["headers"]
    b = user_b["headers"]
    running_session(client, a, "2026-10-05T17:00:00Z", 30, 5, 6)
    running_session(client, a, "2026-10-12T17:00:00Z", 40, 7.5, 8)
    running_session(client, b, "2026-10-06T17:00:00Z", 100, 50, 1)
    running_session(client, b, "2026-10-13T17:00:00Z", 100, 50, 1)
    running_session(client, b, "2026-10-20T17:00:00Z", 100, 50, 1)
    return a, b


def test_summary_only_counts_own_sessions(client, user_a, user_b):
    a, b = create_two_users(client, user_a, user_b)

    summary_a = client.get(f"/stats/summary?{OCTOBER}", headers=a).json()
    assert summary_a["session_count"] == 2
    assert summary_a["total_duration_min"] == 70
    assert summary_a["total_distance_km"] == 12.5
    assert summary_a["avg_intensity"] == 7.0

    summary_b = client.get(f"/stats/summary?{OCTOBER}", headers=b).json()
    assert summary_b["session_count"] == 3
    assert summary_b["total_distance_km"] == 150


def test_progress_only_counts_own_sessions(client, user_a, user_b):
    a, b = create_two_users(client, user_a, user_b)

    points = client.get(f"/stats/progress?{OCTOBER}&metric=distance_km&granularity=week", headers=a).json()
    values = [point["value"] for point in points]
    assert values == [5, 7.5]


def test_streaks_only_use_own_sessions(client, user_a, user_b):
    a = user_a["headers"]
    b = user_b["headers"]
    today = datetime.now(timezone.utc).replace(hour=12, minute=0, second=0, microsecond=0)
    for days_ago in [0, 1, 2, 3]:
        running_session(client, b, (today - timedelta(days=days_ago)).isoformat(), 30, 5, 5)
    running_session(client, a, today.isoformat(), 30, 5, 5)

    streaks_a = client.get("/stats/streaks", headers=a).json()
    assert streaks_a["current_days"] == 1
    assert streaks_a["longest_days"] == 1

    streaks_b = client.get("/stats/streaks", headers=b).json()
    assert streaks_b["current_days"] == 4


def test_user_id_from_query_is_ignored(client, user_a, user_b):
    a, b = create_two_users(client, user_a, user_b)

    normal = client.get(f"/stats/summary?{OCTOBER}", headers=a).json()
    with_user_id = client.get(f"/stats/summary?{OCTOBER}&user_id=999", headers=a).json()
    assert with_user_id == normal


def test_stats_require_login(client):
    assert client.get(f"/stats/summary?{OCTOBER}").status_code == 401
    assert client.get(f"/stats/progress?{OCTOBER}").status_code == 401
    assert client.get("/stats/streaks").status_code == 401


def test_summary_date_filter(client, user_a, user_b):
    a, b = create_two_users(client, user_a, user_b)

    first_week = "from=2026-10-01T00:00:00Z&to=2026-10-08T23:59:59Z"
    summary = client.get(f"/stats/summary?{first_week}", headers=a).json()
    assert summary["session_count"] == 1
    assert summary["total_distance_km"] == 5


def test_compare_and_export_only_use_own_sessions(client, user_a, user_b):
    a, b = create_two_users(client, user_a, user_b)

    compare = client.get(f"/stats/compare?{OCTOBER}", headers=a).json()
    assert compare["current"]["session_count"] == 2
    assert compare["previous"]["session_count"] == 0

    response = client.get(f"/stats/export?{OCTOBER}", headers=a)
    assert response.status_code == 200
    last_row = response.text.strip().splitlines()[-1]
    assert last_row == "total,2,70.0,12.5"


def test_goal_progress_only_shows_own_goals(client, user_a, user_b):
    a = user_a["headers"]
    b = user_b["headers"]
    units = client.get("/activity-types", headers=a).json()[0]["unit_links"]
    client.post("/goals", headers=a, json={"unit_type_id": units[0]["unit_type_id"], "target_value": 10, "period": "week"})

    assert len(client.get("/stats/goals", headers=a).json()) == 1
    assert client.get("/stats/goals", headers=b).json() == []
