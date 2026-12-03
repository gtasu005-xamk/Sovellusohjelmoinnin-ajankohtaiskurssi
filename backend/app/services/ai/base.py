from typing import AsyncIterator, Protocol, TypedDict


class AIUnavailableError(Exception):
    pass


class AIProviderError(Exception):
    pass


class Insight(TypedDict):
    """Providerin palauttama insight.
    summary: lyhyt yhteenveto treenijaksosta
    strengths: asiat jotka menivät hyvin
    recommendations: ehdotukset seuraavalle jaksolle
    caveats: rajoitukset, esim. vähän dataa tai puuttuvia actual-arvoja"""
    summary: str
    strengths: list[str]
    recommendations: list[str]
    caveats: list[str]


    

class AIProvider(Protocol):
    """Rajapinta jota servicet ja routerit käyttävät. Toteutukset (Ollama, cloud)
    tekevät saman metodin, joten provideria voi vaihtaa ilman että /ai/insights muuttuu."""

    async def generate_insight(self, context: dict) -> Insight:
        """context = käyttäjän tilastot dictinä (esim. /stats/summary).
        Palauttaa Insight-dictin."""
        ...

    def stream_insight(self, context: dict) -> AsyncIterator[str]:
        """Sama kuin generate_insight, mutta antaa mallin tekstin paloina sitä mukaa kun se syntyy.
        Kutsuja kokoaa palat ja jäsentää lopuksi Insightiksi."""
        ...
