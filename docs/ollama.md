# Ollama ja AI-Coach: asennus ja demo

AI-Coach (`/insights` frontendissä, `POST /ai/insights` API:ssa) käyttää paikallista kielimallia Ollaman kautta. Maksullista API-avainta ei tarvita.

## 1. Asenna Ollama koneelle

1. Lataa ja asenna Ollama: https://ollama.com/download (Windows / macOS / Linux).
2. Avaa **uusi** terminaali ja tarkista asennus:
   ```
   ollama --version
   ```
3. Lataa projektin malli (noin 3,3 Gt):
   ```
   ollama pull qwen3.5:4b
   ```
4. Tarkista, että malli on ladattu ja API vastaa:
   ```
   ollama list
   curl http://localhost:11434/api/tags
   ```
   Vastauksessa pitää näkyä `qwen3.5:4b`.

Ollama jää pyörimään taustalle (Windowsissa ilmoitusalueen kuvake) portissa **11434**.

## 2. Ympäristömuuttujat

Kopioi `.env.example` → `.env` (projektin juuri), jos et ole vielä tehnyt sitä. AI-asetukset:

| Muuttuja | Oletus | Tarkoitus |
|---|---|---|
| `AI_PROVIDER` | `ollama` | `ollama` = paikallinen malli. `cloud` ei ole toteutettu ja antaa aina 503. Muu arvo kaataa API:n käynnistyksen. |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollaman osoite, kun backend ajetaan suoraan koneella. |
| `OLLAMA_MODEL` | `qwen3.5:4b` | Mallin nimi. Pitää olla sama kuin `ollama pull` -komennossa. |
| `OLLAMA_TIMEOUT_SECONDS` | `120` | Kauanko vastausta odotetaan ennen 503-virhettä. |

### Host vs. Docker

| Missä API pyörii | Osoite Ollamaan | Mistä tulee |
|---|---|---|
| Koneella (`uvicorn` venvistä) | `http://localhost:11434` | `.env`: `OLLAMA_BASE_URL` |
| Docker Composessa (`api`-kontti) | `http://host.docker.internal:11434` | `docker-compose.yml` asettaa tämän automaattisesti |

Kontin sisällä `localhost` tarkoittaa konttia itseään, siksi Docker käyttää `host.docker.internal`-osoitetta. Sitä ei tarvitse asettaa itse.

## 3. Käynnistä ja kokeile (onnistunut demo)

```
docker compose up -d --build
docker compose exec api alembic upgrade head
```

1. Avaa http://localhost:5173 ja kirjaudu.
2. Lisää tälle viikolle muutama sessio, joissa on **actual**-arvoja (esim. juoksu: kesto ja matka). Ilman dataa malli kertoo lähinnä, ettei dataa ole.
3. Avaa yläpalkista **AI-Coach**, valitse jakso ja paina **Luo valmennus**.
4. Odota (ensimmäinen kutsu voi kestää noin minuutin, koska malli ladataan muistiin). Tulos näkyy neljänä osiona: Yhteenveto, Vahvuudet, Suositukset ja Huomioitavaa.

Saman jakson toinen pyyntö palautuu heti tallennettuna vastauksena. Rastita **Hae uusi**, jos haluat mallin vastaavan uudelleen.

API:n kautta: http://localhost:8000/docs → **Authorize** → `POST /ai/insights` → body `{"period": "week"}`.

## 4. "AI alhaalla" -demo

1. Sulje Ollama (Windows: ilmoitusalueen Ollama-kuvake → **Quit Ollama**).
2. AI-Coach → rastita **Hae uusi** → **Luo valmennus**.
3. Sivulle tulee virhe: *"AI-valmennus ei ole juuri nyt käytettävissä. Tarkista että Ollama on käynnissä ja yritä uudelleen."* API palauttaa `503`.
4. Sessiot, Edistyminen ja Etusivu toimivat normaalisti. AI on lisäominaisuus, eikä sen katkos kaada muuta sovellusta.
5. Käynnistä Ollama uudelleen ja paina **Luo valmennus**, niin valmennus toimii taas.

| API-vastaus | Syy |
|---|---|
| `503` "AI service is not reachable" | Ollama ei ole käynnissä tai osoite on väärä |
| `503` "AI did not answer within N seconds" | Malli oli liian hidas, nosta `OLLAMA_TIMEOUT_SECONDS` |
| `502` "AI provider returned an error (404)" | Mallia ei ole ladattu tai `OLLAMA_MODEL` on kirjoitettu väärin |
| `502` "AI provider returned an error (500)" | Ollama kaatui, usein näytönohjaimen muisti loppui (ks. alla) |
| `503` "Cloud AI provider is not configured" | `AI_PROVIDER=cloud` |

## Mallin vaihto (Asetukset)

Oletusmalli on aina `.env`:n `OLLAMA_MODEL` (`qwen3.5:4b`). Asetukset-sivulla (`/settings`) voi valita toisen koneelle ladatun mallin, lista tulee `GET /ai/models` (Ollaman `/api/tags`). Valinta tallentuu selaimeen (localStorage) ja lähetetään `/ai/insights`-pyynnössä `model`-kenttänä. "Oletus" poistaa valinnan. Uusi malli ladataan esim. `ollama pull llama3.2:1b`. Cloud-providerilla lista on tyhjä ja kutsut palauttavat edelleen 503.

## Yleiset ongelmat

- **Mallia ei ole ladattu** → `502 (404)`. Aja `ollama pull qwen3.5:4b` ja tarkista `ollama list`.
- **Väärä osoite** → `503 not reachable`. Dockerissa osoite on `host.docker.internal`, ei `localhost`. Jos olet lisännyt `.env`:iin `COMPOSE_OLLAMA_BASE_URL`-rivin, API käyttää kontin Ollamaa (ks. alla).
- **Timeout liian pieni** → `503 did not answer`. Hitaalla koneella (tai kun malli ladataan ensimmäistä kertaa) vastaus voi kestää yli minuutin. Nosta `OLLAMA_TIMEOUT_SECONDS`, esim. `240`, ja käynnistä API uudelleen (`docker compose up -d api`).
- **Näytönohjaimen muisti loppuu** → `502 (500)`, Ollaman virheessä `cudaMalloc failed: out of memory`. Sulje näytönohjainta käyttävät ohjelmat (pelit, Discord, ylimääräiset selainvälilehdet), sulje Ollama kokonaan ja käynnistä uudelleen.
- **`ollama`-komentoa ei löydy** → terminaali oli auki ennen asennusta. Avaa uusi terminaali tai käynnistä VS Code uudelleen.

## Valinnainen: Ollama Docker-kontissa

Ensisijainen tapa on Ollama koneella (yllä). Jos haluat ajaa Ollaman Composessa:

1. Lisää `.env`:iin `COMPOSE_OLLAMA_BASE_URL=http://ollama:11434`.
2. Käynnistä ja lataa malli konttiin:
   ```
   docker compose --profile ollama up -d --build
   docker compose exec ollama ollama pull qwen3.5:4b
   ```

Kontin Ollama käyttää vain prosessoria, joten se on hitaampi. Ilman `--profile ollama` -lippua konttia ei käynnistetä. Palaa koneen Ollamaan kommentoimalla rivi pois ja ajamalla `docker compose up -d api`.

Seuraavaksi (Sprint 6): rate limit ja julkaisu.
