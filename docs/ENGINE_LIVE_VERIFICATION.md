# Discovery Engine — live deployment & verification log

**Date:** 2026-12-28 (UTC) · **Service:** <https://splitwise-discovery-engine.onrender.com/> · **Host:** Render free web service `splitwise-discovery-engine` (Singapore, Python 3.12.2, branch `main`, health check `/api/health`), defined in [`../render.yaml`](../render.yaml) next to the ClearBy MVP service.
**What it is:** the Part 1 deliverable — the public, testable 7-mode Discovery Engine (the same stdlib-only app as `py app.py`: `web/` + `engine/`, 126 local tests + 2 new hosting-port tests). The separate AI Evidence Log is at <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>.

---

## 1. Changes made to host it

| Change | Where | Why |
|---|---|---|
| Second Render web service `splitwise-discovery-engine` (free plan, Singapore, Python 3.12.2) | `render.yaml` | Public link for the engine (Part 1). Blueprint sync created it automatically after the push (`cff34ca`). |
| `default_port()` reads the `PORT` environment variable (valid 1–65535), else 8000; `--port` still overrides; help text updated | `engine/server.py` | Render assigns the port via `PORT`. Local default unchanged (`py app.py` → 8000). |
| 2 unit tests for the `PORT` handling (valid, padded, missing, non-numeric, 0, 70000, −1) | `tests/test_server.py` (`HostingPortTests`) | Keep hosting config covered. `tests.test_server` → 21 tests OK. |
| Start command `python app.py --host 0.0.0.0 --db /tmp/engine.db --reset` | `render.yaml` | Binds all interfaces; boots with a **fresh ephemeral SQLite DB seeded from `data/seed_corpus.json`** so the hosted instance always starts from the documented seed corpus. |
| Bumped to `2dbe1fe` | — | First boot used the committed `data/engine.db` and showed 79 items / 30 sources (local DB had extra items from earlier testing). After the ephemeral-reset start command it reports **66 items / 28 sources** as documented. |

Local pre-deploy check (2026-12-28): started `app.py --host 0.0.0.0 --db <temp>/engine.db` with `PORT=8123` → `GET http://127.0.0.1:8123/api/health` 200 (`evidence 66`, `sources 28`), `GET /` 200, `/api/meta` and `/api/report` 200 on a freshly seeded DB.

---

## 2. Live checks (2026-12-28, logged-out)

| Check | Result |
|---|---|
| `GET /api/health` | **200** — `status: ok`, `app: Shared Expense AI Discovery Engine`, `version: 1.0.0`, **`evidence: 66`, `sources: 28`**, `provider: {configured: false, provider: "none", mode: "deterministic only"}` |
| `GET /` | **200**, 2,914 bytes; `<title>Shared Expense AI Discovery Engine</title>` |
| Static assets | `/app.js` 200 (86,115 B), `/styles.css` 200 (34,468 B), `/favicon.svg` 200 (445 B) |
| `GET /api/meta` | 200, 7,762 B |
| `GET /api/evidence` | 200, 313,526 B (`total: 66`) |
| `GET /api/patterns` | 200, 109,282 B |
| `GET /api/opportunities` | 200, 63,517 B |
| `GET /api/golden-set` | 200, 91,681 B |
| `GET /api/evaluation` | 200, 1,785 B; `evaluation: null`, `history: []`, benchmark metadata present; **provider: deterministic only** |
| `GET /api/report` | 200, 300,481 B (~1.3 s) |
| Security headers on `/` | `content-security-policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'` · `referrer-policy: no-referrer` · `x-content-type-options: nosniff` |
| Browser run (logged-out tab) | Page loaded; **all 7 modes present** in the nav. Clicked each: Evidence ingestion → h1 "Evidence ingestion" ("MODE 1 OF 7"); Classification → "MODE 2 OF 7" (15,710 chars); Pattern discovery → "MODE 3 OF 7" (13,247); Opportunity analysis → "MODE 4 OF 7" (9,305); Evidence validation → "MODE 5 OF 7" (14,049); AI quality evaluation → "MODE 6 OF 7" (11,879); Research reporting → "MODE 7 OF 7" (118,385). **0 console errors.** |
| Cold start | First request after >~15 min idle may take 30–60 s (Render free plan sleeps). Warm responses above were 0.1–1.3 s. |

---

## 3. What the hosted engine runs — and what it does not

- **Deterministic analyzer only.** No LLM key (`GEMINI_API_KEY` / `OPENAI_API_KEY`) is configured for this service, so `provider.mode = "deterministic only"`. That is the same frozen cue-based analyzer scored on the 22-item golden set (timing 19/22, evidence type 15/22, theme sets 10/22 — see [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md)). The optional LLM refinement layer is **not exercised** on this hosted URL; it stays off unless a key is added for this service in the Render Dashboard.
- **Ephemeral corpus.** The DB lives at `/tmp/engine.db` on the instance and is reset to the seed corpus on every boot/redeploy. Items a visitor adds in Mode 1 live only for that instance's lifetime — this is a demo/research workflow, not a persistent user database.
- **Write paths not exercised on the live instance.** Adding evidence and review edits were left untested live so no synthetic test item stays in the public corpus; they are covered by the local automated suite (e.g. `tests.test_server`, `tests.test_ingestion`, `tests.test_evaluation`, `tests.test_patterns`, `tests.test_report`, `tests.test_llm` — 126 engine tests; `tests.test_server` 21 OK on 2026-12-28 including the 2 new `PORT` tests). The 7 read/render modes and APIs above were verified live.
- **No claim changes.** Hosting adds no accuracy, prevalence or validation claim. Public evidence remains complaint-skewed; golden-set labels are AI-drafted, author-confirmed as drafted by a single labeler; the 22/22 bundled benchmark is a development-set upper bound.

---

## 4. Links for the deck / README

- **Discovery Engine (live):** <https://splitwise-discovery-engine.onrender.com/>
- **AI Evidence Log (live):** <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>
- **ClearBy MVP (live):** <https://clearby-mvp.onrender.com/>
- **Repo:** <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine>

## 5. Status

| Item | Status |
|---|---|
| Public engine link | ✅ live and verified (this file) |
| 7 modes render live, logged-out, no console errors | ✅ |
| Fresh seed corpus on boot (66 items / 28 sources) | ✅ |
| Optional LLM refinement on the hosted engine | ⬜ off (no key in this service; deterministic analyzer active) — by choice; not required for the 7-mode workflow |
| Write-path smoke test on the live instance | ⬜ not done live (covered by local tests) — optional |
