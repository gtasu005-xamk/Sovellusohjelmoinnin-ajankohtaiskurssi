# Testit

Backendin testit ajetaan pytestillä `backend`-kansiosta:

```
cd backend
.venv\Scripts\python -m pytest
```

Pelkät auth-testit (rekisteröinti, kirjautuminen, `/auth/me`):

```
.venv\Scripts\python -m pytest tests/test_auth.py
```

Omistajuus- ja tilastotestit (käyttäjä B ei näe eikä muokkaa A:n dataa, tilastot vain omista sessioista):

```
.venv\Scripts\python -m pytest tests/test_sessions_ownership.py tests/test_stats.py
```

AI-testit (`/ai/insights` ja stream). Provider korvataan feikillä (`app.dependency_overrides[get_ai_provider]`), joten Ollamaa ei tarvita:

```
.venv\Scripts\python -m pytest tests/test_ai_insights.py
```

Pelkkä testien listaus (ei aja niitä):

```
.venv\Scripts\python -m pytest --collect-only -q
```

## Frontend (Vitest)

```
cd frontend
npm test
```

Testit ovat `src/**/*.test.ts`-tiedostoissa ja testaavat pelkkiä apufunktioita (token-tallennus, rekisteröinnin validointi, session lomakkeen muunnos). Backendiä ei tarvita, ja `localStorage` korvataan testissä feikillä.


## Testikanta: SQLite muistissa

Testit käyttävät SQLite-muistikantaa (`sqlite://`), eivät Postgresia.

- Ei tarvitse Dockeria eikä `.env`:iä, ja testit eivät voi koskea omaan Docker-volumeen tallennettuun dataan.
- `get_db` korvataan testeissä (`app.dependency_overrides`), joten API käyttää testikantaa.
- Jokaiselle testille luodaan tyhjä kanta: taulut luodaan, aktiviteetit ja yksiköt seedataan, ja testin jälkeen taulut poistetaan. Testit eivät näe toistensa dataa.
- Huono puoli: SQLite ei ole täysin sama kuin Postgres (esim. aikavyöhykkeet tallentuvat ilman vyöhykettä). Migraatiot testataan erikseen ajamalla `alembic upgrade head` Dockerissa.

## Fixturet (`backend/tests/conftest.py`)

| Fixture | Mitä antaa |
| ------- | ---------- |
| `client` | `TestClient` sovellukselle |
| `db` | SQLAlchemy-sessio testikantaan (suoraan kannan tarkistamiseen) |
| `create_user` | Funktio, joka rekisteröi ja kirjaa sisään uuden käyttäjän ja palauttaa `{"email", "headers"}` |
| `user_a`, `user_b` | Kaksi valmista käyttäjää omistajuustesteihin |
| `auth_headers` | `user_a`:n `Authorization`-header |

Esimerkki:

```python
def test_my_sessions(client, auth_headers):
    response = client.get("/sessions", headers=auth_headers)
    assert response.status_code == 200
```
