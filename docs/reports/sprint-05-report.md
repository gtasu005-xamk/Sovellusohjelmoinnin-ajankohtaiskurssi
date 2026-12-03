# Sprint 5 report — AI insights with Ollama

Copy this file to `docs/reports/sprint-05.md` in **your** repo and fill the blanks. Keep it a process log: no pasted source, no secrets, no API keys, no `.env` values.

| Field | Your answer |
| ----- | ----------- |
| **Dates** |3/12/2026 |
| **Names** |Tatu Suuripää |
| **Repo URL** |https://github.com/gtasu005-xamk/Sovellusohjelmoinnin-ajankohtaiskurssi |
| **Branch** |master |

Tickets: [sprint-05-tickets.md](../tickets/sprint-05-tickets.md) · Index: [../README.md](../README.md)

## Sprint goal

From the tickets: give users personalized feedback from local AI, with a clean path to a future cloud LLM. You are done when Ollama + history yields structured insight fields; downtime/timeout fails softly; a `CloudProvider` stub exists and `AI_PROVIDER` selects the provider; the Insights page renders results from **only** the logged-in user’s data; classmate-facing pull docs exist.

In your words (2–3 sentences): did you meet that, and what is still rough?

Tavoite täyttyi: Ollama antaa käyttäjän omista sessioista ja tavoitteista valmennuksen neljässä kentässä, ja jos Ollama on alhaalla tai ei vastaa ajoissa, sivu näyttää selkeän virheen eikä kaadu. `AI_PROVIDER` valitsee Ollaman tai Cloud-stubin, ja asennusohjeet ovat `docs/ollama.md`:ssä. Karkeaa on vielä nopeus: omalla koneella (4 Gt näytönohjain) vastaus kestää 15–40 sekuntia, ja näytönohjaimen muisti voi loppua jos muita ohjelmia on auki.

## Tickets

For **each** ticket fill **Status** and **PR / commit**.

Fill **Demonstration** only where this template includes that section. Follow the numbered steps exactly. Store images under `docs/reports/images/sprint-05/` using the suggested filename. Crop tokens and raw prompts (especially prompts that embed personal training history).

For **every** ticket: set **Used AI?** to `Yes` or `No` (coding assistants such as Cursor, ChatGPT, Copilot—not product Insights via Ollama alone). Write the sprint-level **AI usage** reflection at the end of this report (not under each ticket).

Skip stretch tickets you did not do. Stretch: Status, PR, and Used AI? for each stretch you did; add a Demonstration only where listed below. S5-11 remains Stretch—fill it only if you did that ticket.

### S5-01 — Install Ollama locally (Must)

- **Status:** Done 
- **PR / commit:** S5-01: Install Ollama locally
- **Demonstration:**
  1. **Do this:** On the host, run `ollama --version` and/or call the local tags/API (for example `http://localhost:11434`). Confirm a model is available if you already pulled one (`ollama list`).
  2. **Capture:** Terminal or browser screenshot of version/tags responding.
  3. **Must show:** Ollama installed and reachable (version and/or API/tags). You do **not** need the full model download progress bar.
  4. **Must not show:** Unrelated secrets; crop huge download logs if they clutter the proof.
  5. **Save as:** `docs/reports/images/sprint-05/s5-01-ollama.png`
  6. **Caption (1–2 sentences):** Ollama versio, asennettu malli, sekä smoke-test curl
- **Used AI?** No

### S5-02 — AIProvider protocol (Must)

- **Status:** Done 
- **PR / commit:** S5-02: AIProvider protocol
- **Used AI?** No

### S5-03 — Ollama provider (Must)

- **Status:** Done 
- **PR / commit:** S5-03: Ollama provider
- **Demonstration:**
  1. **Do this:** With Ollama up, run a successful generate/chat via your provider (small script, temporary call, or later `POST /ai/insights`).
  2. **Capture:** Screenshot of a successful response (terminal or `/docs`).
  3. **Must show:** Local Ollama returned a model response through your code path.
  4. **Must not show:** Full prompts that dump another user’s data; crop or redact long histories. No API keys (none required for local Ollama).
  5. **Save as:** `docs/reports/images/sprint-05/s5-03-ollama-provider.png`
  6. **Caption (1–2 sentences):** OllamaProvider kutsuu paikallista qwen3.5:4b-mallia /api/generate-endpointin kautta ja palauttaa suomenkielisen yhteenvedon annetuista testitilastoista.
- **Used AI?** Yes 

### S5-04 — Cloud provider stub (Must)

- **Status:** Done 
- **PR / commit:** S5-04: Cloud provider stub
- **Used AI?** No

### S5-05 — Provider factory and env (Must)

- **Status:** Done 
- **PR / commit:** S5-05: Provider factory and env
- **Used AI?** No

### S5-06 — Optional Ollama Compose profile (Should)

- **Status:** Done
- **PR / commit:** S5-06:  Optional Ollama Compose profile
- **Demonstration:**
  1. **Do this:** If you implemented the profile, start Compose with the `ollama` profile and show the service running. If you **skipped** this Should ticket, write `Skipped` in the caption and omit the image.
  2. **Capture:** `docker compose ps` (or equivalent) showing the ollama service—or note skipped.
  3. **Must show:** Profile running **or** an explicit skip note.
  4. **Must not show:** Secrets in Compose env output.
  5. **Save as:** `docs/reports/images/sprint-05/s5-06-compose-ollama.png` (omit if skipped)
  6. **Caption (1–2 sentences):** docker compose --profile ollama käynnistää Ollaman omana konttinaan, ja API-kontti tavoittaa sen osoitteesta http://ollama:11434.

- **Used AI?** Yes

### S5-07 — Context builder (Must)

- **Status:** Done 
- **PR / commit:** S5-07: Context builder
- **Used AI?** Yes 

### S5-08 — AI insights endpoint (Must)

- **Status:** Done 
- **PR / commit:** S5-08: AI insights endpoint
- **Demonstration:**
  1. **Do this:** With Ollama up and session history for the logged-in user, call `POST /ai/insights` in `/docs`.
  2. **Capture:** Screenshot of a successful response in `/docs`.
  3. **Must show:** Authenticated success path for `/ai/insights` with Ollama available.
  4. **Must not show:** Full JWT; crop Authorize. Prefer not to paste huge raw prompts.
  5. **Save as:** `docs/reports/images/sprint-05/s5-08-insights-api.png`
  6. **Caption (1–2 sentences):** POST /ai/insights kirjautuneena.
- **Used AI?** No

### S5-09 — Structured response parsing (Must)

- **Status:** Done
- **PR / commit:** S5-09: Structured response parsing
- **Demonstration:**
  1. **Do this:** From `/ai/insights` (or the Insights UI), show a parsed payload that includes `summary`, `strengths`, `recommendations`, and `caveats`.
  2. **Capture:** Screenshot of the JSON or UI sections naming all four fields.
  3. **Must show:** All four structured fields present (not a single undifferentiated blob of prose only).
  4. **Must not show:** Tokens or another user’s insights.
  5. **Save as:** `docs/reports/images/sprint-05/s5-09-structured.png`
  6. **Caption (1–2 sentences):** POST /ai/insights palauttaa vastauksen jäsenneltynä neljään kenttään: summary, strengths, recommendations ja caveats
- **Used AI?** Yes

### S5-10 — Timeouts and soft failure (Must)

- **Status:** Done
- **PR / commit:** S5-10: Timeouts and soft failure
- **Demonstration:**
  1. **Do this:** Stop Ollama (or force a timeout). Call Insights (`/docs` or UI) and confirm a clear error. Then open Sessions and/or Progress and confirm they still load.
  2. **Capture:** Screenshot of the Insights error **and** Sessions or Progress still working.
  3. **Must show:** Soft failure on Insights; rest of the app remains usable.
  4. **Must not show:** Tokens or raw stack traces with secrets.
  5. **Save as:** `docs/reports/images/sprint-05/s5-10-soft-fail.png`
  6. **Caption (1–2 sentences):** Ollama suljettu -> POST /ai/insights palauttaa 503 ja selkeän viestin. Edistyminen-sivu toimii samaan aikaan normaalisti.
- **Used AI?** Yes

### S5-11 — Optional AiInsight cache (Stretch)

Fill this block only if you did the cache stretch (otherwise skip).

- **Status:** Done
- **PR / commit:** S5-11: Optional AiInsight cache
- **Demonstration:**
  1. **Do this:** Show reuse of a cached insight vs a forced refresh (UI toggle, second identical request, or documented behavior).
  2. **Capture:** Screenshot proving cache hit vs refresh.
  3. **Must show:** Cache behavior distinguishable from a cold generate.
  4. **Must not show:** Tokens.
  5. **Save as:** `docs/reports/images/sprint-05/s5-11-cache.png`
  6. **Caption (1–2 sentences):** 1. pyyntö, cached=false, 2. pyyntö , cached=true, 3. pyyntö request bodyyn lisätty "refresh": true, cached=false.
- **Used AI?** Yes

### S5-12 — Insights page (Must)

- **Status:** Done
- **PR / commit:** S5-12: Insights page
- **Demonstration:**
  1. **Do this:** While logged out, confirm Insights is gated. Log in and open the Insights page.
  2. **Capture:** Screenshot of the auth-gated Insights page for the logged-in user.
  3. **Must show:** Insights route available only when authenticated.
  4. **Must not show:** Tokens.
  5. **Save as:** `docs/reports/images/sprint-05/s5-12-insights-page.png`
  6. **Caption (1–2 sentences):**AI-Coach-sivu (/insights) on kirjautumisen takana; uloskirjautuneena osoite ohjaa /login-sivulle. Sivulla valitaan jakso ja valinnainen painotus, lomake lukittuu pyynnön ajaksi.
- **Used AI?** No

### S5-13 — Render structured insight (Must)

- **Status:** Done 
- **PR / commit:** S5-13 — Render structured insight
- **Demonstration:**
  1. **Do this:** Generate an insight on the Insights page so all four fields render.
  2. **Capture:** Screenshot of the page with `summary`, `strengths`, `recommendations`, and `caveats` visible.
  3. **Must show:** All four fields on the page (labels or clear sections).
  4. **Must not show:** Tokens; crop unrelated PII if needed.
  5. **Save as:** `docs/reports/images/sprint-05/s5-13-insights.png`
  6. **Caption (1–2 sentences):** Listat ovat bulletteina ja rajoitukset näkyvät omassa korostetussa laatikossa.
- **Used AI?** No

### S5-14 — Loading and error UX (Must)

- **Status:** Done
- **PR / commit:** S5-14: Loading and error UX
- **Demonstration:**
  1. **Do this:** Trigger a request and capture the loading state. Then capture the downtime/timeout error state on the Insights page (Ollama stopped).
  2. **Capture:** Two screenshots (loading + error).
  3. **Must show:** Distinct loading UX and a friendly error on the page (not a blank crash).
  4. **Must not show:** Tokens or raw exception dumps with secrets.
  5. **Save as:** `docs/reports/images/sprint-05/s5-14-loading-error.png`
  6. **Caption (1–2 sentences):**
- **Used AI?**  No

### S5-15 — Ollama setup docs (Must)

- **Status:** Done
- **PR / commit:** S5-15: Ollama setup docs
- **Demonstration:**
  1. **Do this:** Open the classmate-facing docs for installing Ollama, pulling a model, and setting URLs/env (`AI_PROVIDER`, Ollama base URL).
  2. **Capture:** Screenshot of that documentation section.
  3. **Must show:** Steps a classmate can follow without reading your source (`ollama pull`, ports/URLs).
  4. **Must not show:** Paid API keys (none should be required).
  5. **Save as:** `docs/reports/images/sprint-05/s5-15-ollama-docs.png`
  6. **Caption (1–2 sentences):** docs/ollama.md: Ollaman asennus, ollama pull qwen3.5:4b, ympäristömuuttujat sekä host- ja Docker-osoitteet. 
- **Used AI?** Yes

### S5-16 — Dashboard CTA to Insights (Should)

- **Status:** Done 
- **PR / commit:** S5-16: Dashboard CTA to Insights
- **Demonstration:** (only if you did this ticket)
  1. **Do this:** Open Dashboard and use the link/CTA to Insights; confirm navigation works.
  2. **Capture:** Screenshot of the CTA and the Insights page after click.
  3. **Must show:** Dashboard entry point to Insights.
  4. **Must not show:** Tokens.
  5. **Save as:** `docs/reports/images/sprint-05/s5-16-cta.png`
  6. **Caption (1–2 sentences):** Etusivun tilastojen alla on linkki "Pyydä AI-Coachilta vinkki tälle jaksolle", joka vie AI-Coach-sivulle.
- **Used AI?**  No

### Stretch (only if you did them)

For each stretch below that you completed: Status, PR / commit, Used AI? Add Demonstration for [S5-S1](../tickets/sprint-05-tickets.md#s5-s1--sse-streaming) (streaming UI) and [S5-S2](../tickets/sprint-05-tickets.md#s5-s2--model-picker). If you already filled S5-11 above, do not duplicate it here.

#### S5-S1 — SSE streaming (if done)

- **Status:** Done 
- **PR / commit:** S5-S1: SSE streaming
- **Demonstration:**
  1. **Do this:** Show streaming Insights UI updating as tokens arrive (or equivalent SSE demo).
  2. **Capture:** Screenshot or short sequence of streaming output.
  3. **Must show:** Streaming behavior distinct from a single final payload.
  4. **Must not show:** Tokens (JWT) or huge unredacted prompts.
  5. **Save as:** `docs/reports/images/sprint-05/s5-s1-streaming.png`
  6. **Caption (1–2 sentences):** Streaming-valinnalla mallin teksti näkyy sivulla sitä mukaa kun se syntyy
- **Used AI?** Yes

#### S5-S2 — Model picker (if done)

- **Status:** Done
- **PR / commit:** S5-S2: Model picker
- **Demonstration:**
  1. **Do this:** Open the model picker; select a model; generate an insight.
  2. **Capture:** Screenshot of the picker and resulting insight.
  3. **Must show:** Model selection affecting the Insights request.
  4. **Must not show:** Tokens.
  5. **Save as:** `docs/reports/images/sprint-05/s5-s2-model-picker.png`
  6. **Caption (1–2 sentences):** Asetuksista valittu malli lähtee mukaan AI-Coachin pyyntöön
- **Used AI?** Yes

## How we worked

Sprint 5 is **three weeks**.

- **Week 1** (Ollama install, provider protocol, factory): Asensin Ollaman ja `qwen3.5:4b`-mallin koneelle. Tein `AIProvider`-rajapinnan, Ollama-providerin httpx:llä, Cloud-stubin ja factoryn joka valitsee providerin `AI_PROVIDER`-asetuksesta. Lisäksi valinnainen Ollama-profiili Composeen.
- **Week 2** (context, `/ai/insights`, structured parse, soft failure): Context builder kokoaa jakson tilastot, tavoitteet ja rajatun määrän sessioita. `/ai/insights`-endpoint, mallin vastauksen jäsennys neljään kenttään, timeoutit (503/502) ja välimuisti, ettei samaa jaksoa kysytä mallilta joka kerta.
- **Week 3** (Insights UI + setup docs): AI-Coach-sivu, vastauksen näyttäminen osioina, latausilmaisin ja virheviestit, Ollaman asennusohjeet ja Dashboardin linkki. Lopuksi stretchit: streaming ja mallin valinta asetuksista.
- Who did what: Tein kaikki osiot.
- One blocker and how you unblocked it: Ollama palautti välillä virheen 500, ja lokissa luki `cudaMalloc failed: out of memory`. Näytönohjaimen muisti (4 Gt) oli täynnä muiden ohjelmien takia. Sulkemalla ylimääräiset ohjelmat ja käynnistämällä Ollaman uudelleen malli mahtui muistiin. Lisäsin tämän ohjeisiin.

## Decisions

Two to four technical choices with why (for example timeout value, how you pack context, stub vs fake coaching).

1. Timeout on 120 sekuntia ja sen voi muuttaa `OLLAMA_TIMEOUT_SECONDS`-asetuksella. Aluksi 60 s ei riittänyt, kun malli ladattiin ensimmäistä kertaa muistiin. Yhteyden muodostukselle on oma 5 s timeout, jotta "Ollama ei päällä" huomataan heti.
2. Malliin lähetetään valmiiksi lasketut tilastot ja enintään 20 sessiota, muistiinpanot lyhennettynä 200 merkkiin. Näin prompti pysyy pienenä eikä mallin tarvitse laskea itse.
3. Ollamalta pyydetään JSON-muotoinen vastaus (`format: json`), ja se jäsennetään aina samaan neljän kentän muotoon. Jos JSON on rikki, koko teksti näytetään yhteenvetona eikä pyyntö kaadu.
4. Cloud-provider on pelkkä stub, joka palauttaa 503 "not configured". Valmennusta ei teeskennellä, ja maksullisia API-avaimia ei tarvita.

## What we learned

Note what you actually used. Tools this sprint: Ollama, `AIProvider` protocol, httpx (or equivalent), Compose profiles (optional), structured JSON insights.

- What clicked: Kun providerit toteuttavat saman rajapinnan, muu koodi ei tiedä kumpaa käytetään, ja testeissä mallin voi korvata feikillä joka vastaa heti. Myös virheiden muuttaminen omiksi poikkeusluokiksi ja niistä 503/502-vastauksiksi selkeytti virheiden käsittelyä.
- One thing you would do differently: Tarkistaisin heti alussa, paljonko mallille riittää näytönohjaimen muistia ja kauanko vastaus kestää. Nyt timeoutia ja ohjeita piti korjata jälkikäteen.

## Carry-over

Deferred Must/Should, stretch leftovers. Next is optional [Sprint 6 tickets](../tickets/sprint-06-tickets.md) (tests, security, deployment) or course handoff—say which you plan.

Kaikki Must/Should-tiketit ja stretchit (välimuisti, streaming, mallin valinta) tehty. Suunnitelma on jatkaa Sprint 6:een (testit, tietoturva, julkaisu). Avoimia asioita: streaming ei käytä välimuistia, mallin valinta tallentuu vain selaimeen, ja backendin UTC-päivät vs. frontendin paikallinen aika on edelleen sama kuin Sprint 4:ssä.

## AI usage (sprint-level reflection)

Mark **Used AI?** under each ticket above (`Yes` / `No`). Do **not** write per-ticket reflections there.

Here, cover your **overall** AI use during this sprint (Cursor, ChatGPT, Copilot, local coding assistants, etc.). Product Insights via Ollama in Sprint 5 does **not** count unless you also used an AI assistant to write code.

If you marked **No** on every ticket, write a short note that you did not use AI coding assistants this sprint (you may still answer verification / independence questions briefly).

- **Where AI helped most this sprint** (themes, ticket IDs, or areas—not a ticket-by-ticket dump): Ollama-providerin httpx-kutsussa (S5-03), mallin vastauksen jäsennyksessä ja virheiden käsittelyssä (S5-09, S5-10), context builderissa (S5-07), välimuistissa (S5-11), streamingissa (S5-S1) sekä Composen Ollama-profiilissa ja asennusohjeissa (S5-06, S5-15).
- **What I typically accepted from AI suggestions:** httpx-virheiden jaon (timeout, yhteysvirhe, HTTP-virhe), JSON-jäsennyksen varatoiminnon, SSE-viestien muodon ja ohjeiden virhetaulukon.
- **What I typically rejected or reworked, and why:** Lyhensin pitkiä kommentteja ja ohjetekstejä ja pidin koodin samassa yksinkertaisessa tyylissä kuin muu projekti. Timeoutin arvoa muutin, kun 60 s ei riittänyt omalla koneella.
- **How I verified AI-assisted work** (tests, `/docs`, manual demos, reviews): Ajoin pytestit (context builderille omat testit), kokeilin endpointit Swaggerissa oikealla Ollamalla ja Ollama sammutettuna, sekä tarkistin että välimuisti palauttaa saman vastauksen toisella kerralla. Streamingin tarkistin katsomalla, että teksti tulee sivulle paloina eikä kerralla.
- **What I can now explain or do independently** that I relied on AI for earlier: Miten provider-rajapinta ja factory toimivat, miten ulkoisen palvelun virheet muutetaan selkeiksi HTTP-vastauksiksi ja miten Docker-kontista otetaan yhteys koneella pyörivään Ollamaan (`host.docker.internal`).
- **Anything I would do differently with AI next sprint:** Kävisin ehdotukset läpi tiketin hyväksymiskriteerejä vasten ennen kuin otan ne käyttöön, jotta toteutus pysyy tiketin rajoissa eikä paisu turhaan.

Do not paste secrets, full JWTs, or `.env` values.

