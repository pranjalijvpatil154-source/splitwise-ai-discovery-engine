# ClearBy — live deployment verification log

**Date:** 2026-12-26 (UTC) · **Service:** <https://clearby-mvp.onrender.com/> · **Host:** Render free web service `clearby-mvp` (Singapore, Python 3.12.2, branch `main`, health check `/api/health`)
**Reader:** Google Gemini `gemini-3.5-flash-lite` (temperature 0, JSON mode, output cap 8,192 tokens; prompt `clearby-1.1` after the change below)

This is an engineering check that the **deployed** live-LLM path works. It is not a quality benchmark and not user testing: all notes below are the four built-in sample notes plus one synthetic note. The 3-user target-segment test is still to be run.

## 1. Configuration checks

| Check | Result |
|---|---|
| `GET /api/health` before the key | `{"ok": true, ..., "provider": "demo", "prompt_version": "clearby-1.0"}` |
| `GET /api/health` after the key (`MVP_GEMINI_API_KEY` added in Render → Environment) | `{"ok": true, "service": "clearby-mvp", "version": "1.0.0", "provider": "gemini", "prompt_version": "clearby-1.1"}` |
| `GET /api/meta` | `mode: gemini`, `is_llm: true`, `label: "Google Gemini"`, `model: "gemini-3.5-flash-lite"`, `prompt: {version: "clearby-1.1", sha256: "2eb626fd6d46160695f0d39f1dddd97fae1082d5c2accda175c192c55d31ef81"}` |
| Key secrecy | No secret-shaped string (`AIza…`, `sk-…`) and no `api_key` / `base_url` field in `/api/health`, `/api/meta`, `/api/prompt` or any extract response. |
| `GET /api/prompt` | Returns the full `system_prompt` (5,792 characters) with the same SHA-256 as the local `mvp/prompts.py`. |

## 2. Live API calls

All calls used `POST /api/extract` (and `POST /api/apply-answers` where noted). "Expected" balances are the values the product design predicts for each sample.

### Prompt `clearby-1.0` (first pass)

| Note | Result | Balances / notes |
|---|---|---|
| Synthetic simple note: "A paid 1200 for dinner, all 3 / B paid 600 for cab, only B and C" | `200`, `ready`, 1 attempt, not repaired, ~2.2 s model time | A +₹800.00, B −₹100.00, C −₹700.00 — correct |
| Trip · Goa weekend sample | `200`, `draft`, 1 attempt, 7 items, 1 payment, 1 left out (D's smoothie), 1 open question (snacks) | Draft balances A +₹387.50, B +₹1,387.00, C −₹122.50, D −₹1,152.00, E −₹500.00 — matches expected draft. Answering "A, B, C, D" → `ready`, A +₹365.00, B +₹1,364.50, C −₹145.00, D −₹1,174.50, E −₹410.00 — expected |
| Flatmates · December sample | First call: **HTTP 502 `provider_error`** (transient). Immediate retry: `200`, `draft`, 1 attempt, 1 open question (plumber ₹540) | Draft balances A +₹11,760.25, B −₹3,759.75, C −₹3,240.75, D −₹4,759.75 — expected. Typed answer "Only A, B and C (D is left out)" → `200`, `ready`, 0 questions, A +₹11,715.25, B −₹3,804.75, C −₹3,285.75, D −₹4,624.75 — expected |
| Friends · Friday night sample | `200`, `ready`, 1 attempt | A +₹511.66, B +₹126.67, C −₹638.33 — expected |
| Trip · Manali sample | `200`, `ready`, 1 attempt | A +₹1,116.66, B +₹733.33, C −₹516.67, D −₹1,333.32 — expected |
| Note containing an e-mail/UPI-like string | `422`, `pii_detected`, text not echoed | Rejected before any model call |
| Burst: 6 rapid simple-note calls | All `200`, `ready`, 1 attempt; 1.1–5.3 s | — |

Across these rapid calls, **1 of 16 returned a transient HTTP 502** (the Flatmates call above); the immediate retry succeeded. The exact provider status behind the 502 was not captured, so it is recorded as an unexplained transient provider error.

### Observed live-LLM error (prompt `clearby-1.0`, browser run)

In a browser run of the Trip sample, the live LLM misread the lunch line:

- Note: `C paid 840 for lunch — all except D (D was at the beach)` (members A–E).
- LLM output: Lunch split equally among **A, B, C** (it dropped E) instead of A, B, C, E.
- After answering the snacks question "A, B, C, D", the card showed **Confirmed — nothing left open** with A +₹295.00, B +₹1,294.50, C −₹215.00, D −₹1,174.50, E −₹200.00 (expected with the correct lunch split: A +₹365.00, B +₹1,364.50, C −₹145.00, D −₹1,174.50, E −₹410.00).
- All deterministic audit checks passed, because the JSON was internally consistent (quote verbatim, shares summed, balances netted to zero). The misread split was visible on the card ("Split equally among 3: A, B, C") but was **not** flagged as an open question. The deterministic validator cannot detect a semantically wrong split that is arithmetically valid.

The same browser run otherwise passed: top-bar pill **"Live LLM · gemini-3.5-flash-lite"**, draft → answer → confirmed flow completed, 0 external resources, no cookies or browser storage, 0 horizontal overflow at a 985 px viewport, no console warnings.

### Change made after the misread: prompt `clearby-1.1`

Added one rule to the system prompt (nothing else changed):

> Read split words carefully against the full members list: "all", "everyone" and "all 5" mean every member. "all except X" and "everyone except X" mean every member EXCEPT X — do not drop any other member. For example, with members A, B, C, D, E, "all except D" means ["A","B","C","E"]. "Only B and D" means exactly B and D. If a line names a subgroup, "among" must list exactly that subgroup and nobody else.

Prompt version `clearby-1.0` → `clearby-1.1`; SHA-256 `2eb626fd6d46160695f0d39f1dddd97fae1082d5c2accda175c192c55d31ef81`; 131 ClearBy tests pass.

### Prompt `clearby-1.1` (live re-test, after redeploy)

| Note | Result | Balances / notes |
|---|---|---|
| Trip · Goa weekend sample, 3 consecutive runs | All `200`, `draft`, 1 attempt, not repaired, 2.9–4.3 s | Lunch split `["A","B","C","E"]` in **3/3** runs; draft balances A +₹387.50, B +₹1,387.00, C −₹122.50, D −₹1,152.00, E −₹500.00 in 3/3 runs; 1 open question (snacks) in each run |
| Synthetic simple note | `200`, `ready`, 1 attempt, ~1.3 s | A +₹800.00, B −₹100.00, C −₹700.00 |

**What this does and does not show:** after the prompt change, the one observed misread did not recur in three Trip-sample runs. Three runs are not a guarantee: LLM output still varies between calls (for example, the snacks question's wording and option list differed in each of the three runs), so live accuracy on arbitrary messy notes is not established. The 3-user target-segment test is the next check, and it must record the mode used (live LLM), every failure and every misread it finds.
