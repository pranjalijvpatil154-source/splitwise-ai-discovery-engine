# Part 1 — Discovery Engine: 1-slide explanation (draft for the deck)

**Status:** draft copy for the single "how it works" panel on deck slide 3 (see [`DECK_OUTLINE.md`](DECK_OUTLINE.md)). The Discovery Engine itself is built and tested (126 engine tests + 2 hosting-port tests) and **publicly live at <https://splitwise-discovery-engine.onrender.com/>** (verified 2026-12-28, logged-out, all 7 modes rendered: [`ENGINE_LIVE_VERIFICATION.md`](ENGINE_LIVE_VERIFICATION.md); hosted service runs the deterministic analyzer only — no LLM key on that service). Final slide layout in the deck is still pending.
**Facts verified against:** `README.md`, `docs/METHODOLOGY.md`, `docs/RESEARCH_DATA.md`, `docs/GOLDEN_SET_EVALUATION.md`, `docs/SAMPLE_REPORT.md`, live Evidence Log <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/>.

---

## Slide message (title)

**The Discovery Engine turns 2,229 public signals into traceable, auditable findings — and shows its own error rate.**

*(If the 7 modes are shown on their own panel: "Seven modes take public feedback from raw post to evidence-graded finding — every label traceable, every uncertainty kept.")*

---

## Slide content (draft — two columns)

### Left: How it works — 7 modes, one evidence trail

| # | Mode | What it does |
|---|---|---|
| 1 | **Evidence ingestion** | Paste a public comment or review with its source URL; it is classified on save. The 66-item seed corpus is preloaded. |
| 2 | **Evidence classification** | Every item gets timing (fast 0–1 d · within 7 d · after 7 d · periodic · unclear), evidence type and behavioural themes — each with the verbatim quote that produced it. When evidence is insufficient the label is **unclear**, not guessed. |
| 3 | **Pattern discovery** | Groups similar experiences into patterns with support units, affected segments, source IDs, contradiction notes and unanswered questions; counts a discussion once unless distinct experiences are established. |
| 4 | **Opportunity analysis** | Nine ranked opportunity **hypotheses** (weighted index + rubric + constraint check) — not feature recommendations. |
| 5 | **Evidence validation** | Human review queue: edit final labels/notes; the automatic output is kept; reset to automatic any time. |
| 6 | **AI quality evaluation** | Frozen analyzer scored against the 22-item golden set: metric cards, confusion matrix, per-item results, corrected AI-output cards (G18–G20). |
| 7 | **Research reporting** | Eight-section report: coverage, patterns, fast-vs-delayed comparison, segments, alternatives, opportunity comparison, limitations, primary-research questions. |

### Right: What went in, how we checked it, what it cannot say

**Input**
- **Engine seed corpus:** 66 items from 28 public sources (Hacker News threads, public Reddit excerpts, Splitwise/Tricount/Settle Up App Store feeds, product docs, one UX case study).
- **India research corpus:** **2,229 included items from 73 public sources** (9,080 raw items captured; 59 sources contributed ≥1 item; 2,089 first-hand public, 140 secondary) — App Store/Play India reviews (Splitwise 1,795; Google Pay 19; PhonePe 5), 33 Indian Reddit threads (226 comments + 31 posts), 20 YouTube videos' comments (13 included), 14 articles/blogs. Public, logged-out sources only.

**How insights are generated**
- A deterministic, cue-based analyzer labels every item and attaches the verbatim quote / cue base; an optional LLM is treated only as an untrusted proposal (quotes must be verbatim, enums validated, failure falls back).
- Patterns aggregate support units (not raw comment counts); opportunities carry a constraint check against the brief (no reminders, no incentives, no payment changes).

**How quality was validated (golden set, n = 22)**
- 13 stratified-random + 9 targeted items from the Splitwise-scoped corpus; the engine was frozen before the set was drawn.
- Labels were **AI-drafted from the verbatim excerpts and confirmed as drafted by the author (single labeler; no independent second annotator; no inter-annotator agreement)**.
- **Timing agreement 19/22 (86.4%, Wilson 95% CI 66.7–95.3)** — random 13/13, targeted 6/9. **Evidence type 15/22 (68.2%)**. **Theme exact-set 10/22 (45.5%)** — themes are the weakest field.
- **Three corrected AI outputs** kept public (G18–G20: timing disagreements; deterministic analyzer, no LLM).
- The bundled 22/22 benchmark is a development-set upper bound, not independent accuracy.

**What it cannot say**
- 15 of 22 gold timing labels are `unclear`; public feedback is self-selected and complaint-skewed (49.4% of Splitwise reviews included are 1★). **No prevalence, market-share or settlement-rate claims from public data.** Findings are hypotheses for primary research, not population facts.

**Live links (tiny, bottom of slide):** AI Evidence Log <https://pranjalijvpatil154-source.github.io/splitwise-ai-discovery-engine/> · Discovery Engine <https://splitwise-discovery-engine.onrender.com/> · ClearBy MVP <https://clearby-mvp.onrender.com/> · public repo <https://github.com/pranjalijvpatil154-source/splitwise-ai-discovery-engine>

---

## Speaker notes (15–20 seconds)

"Before proposing anything, we built a 7-mode discovery engine. It ingests public posts with their source URL, labels each one — and when the text doesn't say when it was settled, it says unclear instead of guessing. Patterns count support units, not comment counts; opportunities are hypotheses checked against the brief's constraints. Then we tested it honestly: 22 items, labels AI-drafted and author-confirmed by me as a single labeler — timing matched 19 of 22, themes only 10 of 22, and the three timing misses are shown publicly. The Evidence Log lets you click every source and check."

---

## Verification checklist for this slide

| Fact | Source | Checked |
|---|---|---|
| 7 modes and their functions | `README.md` modes table; `web/app.js` | ✅ |
| Seed corpus 66 items / 28 sources | `docs/SOURCES.md` | ✅ |
| India corpus 2,229 items / 73 sources / 9,080 raw / 59 contributing / 2,089 first-hand / 140 secondary | `docs/RESEARCH_DATA.md` §2 | ✅ |
| Source split (Splitwise 1,795; GPay 19; PhonePe 5; Reddit 33 threads; YouTube 13 comments on 8 of 20 videos; 14 articles/blogs) | `docs/RESEARCH_DATA.md` §2 | ✅ |
| Golden set 22 = 13 random + 9 targeted; timing 19/22 (CI 66.7–95.3), random 13/13, targeted 6/9; evidence type 15/22; themes 10/22 (Jaccard 48.5%) | `docs/GOLDEN_SET_EVALUATION.md` | ✅ |
| Label status: AI-drafted + author-confirmed as drafted; single labeler; no second annotator | `README.md`, `docs/GOLDEN_SET_EVALUATION.md` | ✅ |
| 3 corrected outputs G18–G20 | Evidence Log; golden-set docs | ✅ |
| 22/22 benchmark = dev-set upper bound | `README.md` | ✅ |
| 15/22 gold timing `unclear`; 49.4% 1★ Splitwise reviews | `docs/GOLDEN_SET_EVALUATION.md`; `docs/RESEARCH_DATA.md` | ✅ |
| Discovery Engine public link | **LIVE** — <https://splitwise-discovery-engine.onrender.com/>; health 200 (66 items / 28 sources), 7 modes render logged-out, 0 console errors; hosted service runs the deterministic analyzer only | ✅ 2026-12-28 ([log](ENGINE_LIVE_VERIFICATION.md)) |
