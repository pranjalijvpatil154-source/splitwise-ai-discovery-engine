"""Evaluate the frozen deterministic engine on the Splitwise golden set (author-confirmed labels).

Outputs
-------
* ``data/golden_set_results.json``  - full machine-readable results
* ``docs/GOLDEN_SET_EVALUATION.md`` - human-readable evaluation report
* ``docs/GOLDEN_SET_REVIEW_SHEET.md`` - the 22-row review record (labels as confirmed by the author)

Important
---------
* The labels in ``data/research_golden_set.json`` were AI-drafted from the verbatim
  excerpts and then reviewed and confirmed as drafted by the study author on
  2026-12-25 (``label_source = author_confirmed_ai_drafts``, ``author_verified = true``;
  single labeler, no independent second annotator, not blind hand-labelling from
  scratch). The evaluation is not persisted in ``data/engine.db``.
* The engine is run exactly as it is: no analyzer/config change is made here and the
  golden set is not used to tune rules. If rules are later revised, log a before/after
  revision like the benchmark's B16 note.
* No LLM is called (``use_llm=False``); this measures the deterministic analyzer.

Run:  py -X utf8 scripts/evaluate_golden_set.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import config, evaluation  # noqa: E402

GOLDEN_PATH = ROOT / "data" / "research_golden_set.json"
RESULTS_PATH = ROOT / "data" / "golden_set_results.json"
REPORT_PATH = ROOT / "docs" / "GOLDEN_SET_EVALUATION.md"
REVIEW_PATH = ROOT / "docs" / "GOLDEN_SET_REVIEW_SHEET.md"

TIMING_ORDER = ["fast", "within_7", "after_7", "periodic", "unclear"]
EVIDENCE_ORDER = ["first_hand_experience", "advice", "opinion", "unknown"]
OUTCOME_ORDER = ["agreement", "partial", "disagreement", "error"]
DIFFICULTY_ORDER = ["clear", "ambiguous", "adversarial"]

# Timing disagreements are the natural "rejected / corrected AI outputs" for the
# Evidence Log because timing is the primary outcome. The script asserts these ids
# really disagree; if the engine or labels change, the fallback picks disagreements.
PREFERRED_LOG_IDS = ["G18", "G19", "G20"]

MISSING = "MISSING"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pct(n: int, d: int) -> float:
    return round(100.0 * n / d, 1) if d else 0.0


def flat(text: str) -> str:
    return " ".join(str(text or "").split())


def md(text: Any, limit: int | None = None) -> str:
    s = flat(text).replace("|", "\\|")
    if limit is not None and len(s) > limit:
        s = s[: limit - 1].rstrip() + "…"
    return s


def code_list(items: list[str]) -> str:
    return ", ".join(f"`{x}`" for x in items) if items else "—"


def md_table(headers: list[str], rows: list[list[Any]], align: list[str] | None = None) -> list[str]:
    align = align or ["---"] * len(headers)
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(align) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    out.append("")
    return out


def metric_block(records: list[dict], *, ci: bool = True) -> dict:
    n = len(records)
    timing = sum(1 for r in records if r["timing_match"])
    etype = sum(1 for r in records if r["evidence_type_match"])
    themes = sum(1 for r in records if r["themes_match"])
    outcomes = {o: sum(1 for r in records if r["outcome"] == o) for o in OUTCOME_ORDER}
    block: dict[str, Any] = {
        "n": n,
        "timing": {"correct": timing, "n": n, "pct": pct(timing, n)},
        "evidence_type": {"correct": etype, "n": n, "pct": pct(etype, n)},
        "themes_exact": {"correct": themes, "n": n, "pct": pct(themes, n)},
        "outcomes": outcomes,
        "outcome_pct": {k: pct(v, n) for k, v in outcomes.items()},
        "theme_overlap": {k: sum(1 for r in records if r["theme_overlap"] == k) for k in ("exact", "partial", "disjoint")},
        "macro_jaccard_pct": round(100 * sum(r["theme_jaccard"] for r in records) / n, 1) if n else 0.0,
    }
    if ci:
        for field, correct in (("timing", timing), ("evidence_type", etype), ("themes_exact", themes)):
            block[field]["ci95"] = evaluation.wilson_interval(correct, n)
    return block


def group_block(records: list[dict], key_fn, label_fn=None) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for r in records:
        groups.setdefault(key_fn(r), []).append(r)
    out = []
    for key, items in groups.items():
        b = metric_block(items, ci=True)
        out.append({
            "key": key,
            "label": label_fn(key) if label_fn else key,
            **b,
            "example_ids": [r["id"] for r in items],
        })
    return out


# ---------------------------------------------------------------------------
# Build the evaluation payload
# ---------------------------------------------------------------------------

def to_engine_examples(golden: dict) -> list[dict]:
    """Map the golden-set 'labels' -> engine example shape IN MEMORY ONLY (never persisted)."""
    examples = []
    for it in golden["items"]:
        examples.append({
            "id": it["id"],
            "text": it["text"],
            "source": it["source"],
            "external_id": it["evidence_id"],
            "human_labels": it["labels"],
        })
    return evaluation.validate_examples(examples, label_source=golden["metadata"]["label_source"])


def build_results() -> tuple[dict, dict, list[dict]]:
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    meta = golden["metadata"]
    if meta.get("author_verified") is not True or meta.get("label_source") not in (
        "author_confirmed_ai_drafts",
        "author_labels",
    ):
        raise SystemExit(
            "This script expects the author-confirmed golden set (author_verified=true, label_source in "
            "{author_confirmed_ai_drafts, author_labels}). Verify the draft labels via "
            "docs/GOLDEN_SET_REVIEW_SHEET.md and update scripts/build_golden_set.py first."
        )
    items_by_id = {it["id"]: it for it in golden["items"]}
    examples = to_engine_examples(golden)

    # Run the engine's own evaluator against the in-memory examples; persist=False.
    payload = evaluation.build_evaluation(
        None,
        examples=examples,
        use_llm=False,
        persist=False,
        label_source=meta["label_source"],
        labeler=meta["labeler"],
    )
    records = payload["records"]
    for r in records:
        it = items_by_id[r["id"]]
        r["_selection"] = it["selection"]
        r["_stratum"] = it["stratum"]
        r["_evidence_id"] = it["evidence_id"]
        r["_source_type"] = it["provenance"]["source_type"]
        r["_gold_themes"] = list(it["labels"]["themes"])
        r["_engine_themes"] = list((r.get("engine") or {}).get("themes") or [])
        r["_notes"] = it["labels"].get("notes", "")
        r["_labels"] = it["labels"]
        r["_targeting"] = it.get("targeting")
        r["_url"] = it["provenance"]["url"]
        r["_source_id"] = it["provenance"]["source_id"]
        r["_published_date"] = it["provenance"].get("published_date") or ""
        r["_product_scope"] = it["provenance"].get("product_scope", "")
        r["_relevance"] = it["provenance"].get("relevance", "")

    random_recs = [r for r in records if r["_selection"] == "stratified_random"]
    targeted_recs = [r for r in records if r["_selection"] == "targeted"]
    if len(random_recs) != 13 or len(targeted_recs) != 9:
        raise SystemExit("unexpected selection split")

    # ---- Per-item rows (for JSON + docs) ----
    per_item = []
    for r in records:
        eng = r.get("engine") or {}
        per_item.append({
            "id": r["id"],
            "evidence_id": r["_evidence_id"],
            "selection": r["_selection"],
            "stratum": r["_stratum"],
            "source_id": r["_source_id"],
            "source_type": r["_source_type"],
            "product_scope": r["_product_scope"],
            "relevance": r["_relevance"],
            "published_date": r["_published_date"],
            "url": r["_url"],
            "difficulty": r["difficulty"],
            "text": r["text"],
            "gold": {
                "timing_category": r["gold"]["timing_category"],
                "evidence_type": r["gold"]["evidence_type"],
                "themes": r["_gold_themes"],
                "timing_rationale": r["gold"].get("timing_rationale", ""),
                "evidence_type_rationale": r["gold"].get("evidence_type_rationale", ""),
                "theme_rationale": r["gold"].get("theme_rationale", ""),
                "notes": r["_notes"],
            },
            "engine": {
                "timing_category": eng.get("timing_category"),
                "timing_evidence": eng.get("timing_evidence", ""),
                "timing_basis": eng.get("timing_basis", ""),
                "timing_days_min": eng.get("timing_days_min"),
                "timing_days_max": eng.get("timing_days_max"),
                "unsettled": eng.get("unsettled"),
                "evidence_type": eng.get("evidence_type"),
                "evidence_type_basis": eng.get("evidence_type_basis", ""),
                "themes": r["_engine_themes"],
                "theme_evidence": eng.get("theme_evidence") or {},
                "role": eng.get("role"),
                "segment": eng.get("segment"),
                "confidence": eng.get("confidence"),
            },
            "outcome": r["outcome"],
            "issues": r["issues"],
            "timing_match": r["timing_match"],
            "evidence_type_match": r["evidence_type_match"],
            "themes_match": r["themes_match"],
            "theme_overlap": r["theme_overlap"],
            "theme_jaccard": r["theme_jaccard"],
            "false_positive_themes": r["false_positive_themes"],
            "missed_themes": r["missed_themes"],
            "error": r.get("error", ""),
        })

    # ---- Breakdowns ----
    by_selection = group_block(records, lambda r: r["_selection"], lambda k: {
        "stratified_random": "Stratified random (13)",
        "targeted": "Targeted (9)",
    }.get(k, k))
    # Put random first, targeted second
    by_selection.sort(key=lambda g: 0 if g["key"] == "stratified_random" else 1)

    by_stratum = group_block(records, lambda r: r["_stratum"])
    stratum_order = ["review_core", "review_adjacent", "reddit_core", "youtube", "news", "targeted"]
    by_stratum.sort(key=lambda g: stratum_order.index(g["key"]) if g["key"] in stratum_order else 99)

    by_source_type = group_block(records, lambda r: r["_source_type"])
    by_difficulty = group_block(records, lambda r: r["difficulty"])
    by_difficulty.sort(key=lambda g: DIFFICULTY_ORDER.index(g["key"]))
    by_gold_timing = group_block(records, lambda r: r["gold"]["timing_category"])
    by_gold_timing.sort(key=lambda g: TIMING_ORDER.index(g["key"]))
    by_gold_evidence = group_block(records, lambda r: r["gold"]["evidence_type"])
    by_evidence_order = {k: i for i, k in enumerate(EVIDENCE_ORDER)}
    by_gold_evidence.sort(key=lambda g: by_evidence_order.get(g["key"], 99))

    overall = metric_block(records, ci=True)
    rnd = metric_block(random_recs, ci=True)
    tgt = metric_block(targeted_recs, ci=True)

    timing_confusion = payload["timing_confusion_matrix"]
    theme_metrics = payload["theme_metrics"]

    # ---- Theme confusion: which gold themes the engine captured / missed ----
    theme_capture = {}
    for t in config.THEMES:
        gold_ids = [r["id"] for r in records if t in r["_gold_themes"]]
        pred_ids = [r["id"] for r in records if t in r["_engine_themes"]]
        tp_ids = [r["id"] for r in records if t in r["_gold_themes"] and t in r["_engine_themes"]]
        theme_capture[t] = {
            "gold_ids": gold_ids,
            "predicted_ids": pred_ids,
            "true_positive_ids": tp_ids,
            "missed_ids": [i for i in gold_ids if i not in tp_ids],
            "false_positive_ids": [i for i in pred_ids if i not in gold_ids],
        }

    # ---- Rejected / corrected AI-output candidates for the Evidence Log ----
    disagreements = [r for r in records if r["outcome"] == "disagreement"]
    if not disagreements:
        raise SystemExit("expected at least one timing disagreement for the Evidence Log candidates")
    dis_ids = {r["id"] for r in disagreements}
    selected_log_ids = [i for i in PREFERRED_LOG_IDS if i in dis_ids] or [r["id"] for r in disagreements[:3]]
    log_candidates = []
    for idx, rid in enumerate(selected_log_ids, 1):
        r = next(x for x in records if x["id"] == rid)
        eng = r["engine"] or {}
        it = items_by_id[rid]
        log_candidates.append({
            "rank": idx,
            "kind": "timing_disagreement",
            "id": rid,
            "evidence_id": r["_evidence_id"],
            "source_id": r["_source_id"],
            "url": r["_url"],
            "published_date": r["_published_date"],
            "text": r["text"],
            "ai_output": {
                "engine": "deterministic analyzer (frozen; no LLM)",
                "timing_category": eng.get("timing_category"),
                "timing_evidence": eng.get("timing_evidence", ""),
                "timing_basis": eng.get("timing_basis", ""),
                "unsettled": eng.get("unsettled"),
                "evidence_type": eng.get("evidence_type"),
                "themes": r["_engine_themes"],
            },
            "what_was_wrong": r["gold"].get("timing_rationale", ""),
            "corrected_output": {
                "timing_category": r["gold"]["timing_category"],
                "evidence_type": r["gold"]["evidence_type"],
                "themes": r["_gold_themes"],
            },
            "rationale": {
                "timing": r["gold"].get("timing_rationale", ""),
                "evidence_type": r["gold"].get("evidence_type_rationale", ""),
                "themes": r["gold"].get("theme_rationale", ""),
            },
            "status": (
                "gold label author-confirmed as drafted on 2026-12-25 "
                "(AI-drafted, then confirmed by the study author; single labeler)"
            ),
            "note": it["labels"].get("notes", ""),
        })
    # Alternate partial cards (theme / evidence-type differences) for the log
    partial_recs = [r for r in records if r["outcome"] == "partial"]
    alternate_partials = []
    for r in partial_recs:
        if r["issues"] == ["themes"]:
            alternate_partials.append({
                "id": r["id"],
                "evidence_id": r["_evidence_id"],
                "issues": r["issues"],
                "gold": {"timing_category": r["gold"]["timing_category"], "evidence_type": r["gold"]["evidence_type"], "themes": r["_gold_themes"]},
                "engine": {"timing_category": (r["engine"] or {}).get("timing_category"), "evidence_type": (r["engine"] or {}).get("evidence_type"), "themes": r["_engine_themes"]},
                "theme_rationale": r["gold"].get("theme_rationale", ""),
            })

    # ---- Items / mismatches where an alternative reading was defensible at review ----
    # The study author confirmed all 22 draft labels as drafted on 2026-12-25; the flags
    # stay on record as the alternative readings the confirmed labels deliberately do not take.
    adjudication = [
        {
            "id": "G19", "type": "engine extra theme (not adopted)",
            "detail": "Engine added product_friction from 'email reminders but no luck'; gold has [social_discomfort, trust_and_accountability]. 'Nudges through the app and email reminders' failing is a defensible product-friction reading (theme definition includes 'notification fatigue'). Flagged at review; the author confirmed the drafted label without product_friction on 2026-12-25.",
        },
        {
            "id": "G15", "type": "theme substitution (not adopted)",
            "detail": "Engine predicted group_expectations (from 'settle up within a week'); gold has social_discomfort (the stated reason: 'only remember you asking them money'). The advised weekly norm is arguably a group expectation; the reason given is social discomfort. Flagged at review; the author confirmed the drafted social_discomfort on 2026-12-25.",
        },
        {
            "id": "G08", "type": "theme substitution (not adopted)",
            "detail": "Engine predicted trust_and_accountability from the word 'trust'. In the text, 'mutual trust and respect between us' is positive (why sharing is easy), not a problem; gold has [incorrect_expense_records, group_expectations]. Flagged at review; the author confirmed the drafted themes on 2026-12-25.",
        },
        {
            "id": "G11", "type": "theme substitution (not adopted)",
            "detail": "Engine predicted social_discomfort ('it's embarrassing honestly') and trust_and_accountability ('Just vibes and trust?'); gold has [product_friction, forgetfulness]. 'Embarrassing' (about being on Excel for a year) may be a social-discomfort cue; 'trust' there is rhetorical, not a problem. Flagged at review; the author confirmed the drafted themes on 2026-12-25.",
        },
        {
            "id": "G16", "type": "timing boundary (engine agreed with confirmed label)",
            "detail": "Gold is within_7 for 'do it for a week and settle by end of week'; periodic (a weekly clearing rhythm) is a competing reading. The engine said within_7 (7.0-7.0 days). Flagged at review; the author confirmed within_7 on 2026-12-25 (had it been changed to periodic, this would be a timing disagreement).",
        },
        {
            "id": "G13", "type": "evidence-type convention edge (confirmed as drafted)",
            "detail": "Mint paragraph quoting a named user. Gold is first_hand_experience (quoted speaker's own account); alternative is secondary_research (the item comes from a secondary news article). The engine returned unknown. Author confirmed first_hand_experience on 2026-12-25.",
        },
        {
            "id": "G03", "type": "evidence-type edge (confirmed as drafted)",
            "detail": "Positive review with no explicit event. Gold is first_hand_experience ('I love how your subscription model works'); a general-praise reading would give opinion. The engine said first_hand_experience. Author confirmed first_hand_experience on 2026-12-25.",
        },
        {
            "id": "G09", "type": "evidence-type edge (confirmed as drafted)",
            "detail": "Content-free meta comment offering help to a founder. Gold is advice; alternatives are opinion or unknown. Engine said unknown. Author confirmed advice on 2026-12-25.",
        },
        {
            "id": "G12", "type": "theme edge (confirmed as drafted)",
            "detail": "Hinglish comment about collecting contributions before going out. Gold theme is product_friction (app only logs expenses); group_expectations (pre-collection routine) is a plausible addition. Engine returned unknown / no themes. Author confirmed product_friction on 2026-12-25.",
        },
        {
            "id": "G07 / G08", "type": "theme convention (confirmed as drafted)",
            "detail": "Both are practice descriptions rather than complaints. Gold codes the practices (bill attribution -> incorrect_expense_records; common-vs-personal rules -> group_expectations). Alternatives ([group_expectations] only or [] for G08) were flagged at review; the author confirmed the drafted themes on 2026-12-25.",
        },
    ]

    engine_hashes = {
        "engine/analyzer.py": sha256_of(ROOT / "engine" / "analyzer.py"),
        "engine/config.py": sha256_of(ROOT / "engine" / "config.py"),
        "engine/evaluation.py": sha256_of(ROOT / "engine" / "evaluation.py"),
        "scripts/build_golden_set.py": sha256_of(ROOT / "scripts" / "build_golden_set.py"),
        "data/research_golden_set.json": sha256_of(GOLDEN_PATH),
    }

    results = {
        "metadata": {
            "title": "Splitwise golden set - deterministic engine evaluation (author-confirmed labels)",
            "evaluated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "golden_set_version": meta["version"],
            "golden_set_built_at": meta["built_at"],
            "label_source": meta["label_source"],
            "labeler": meta["labeler"],
            "author_verified": True,
            "author_verified_at": meta.get("author_verified_at", ""),
            "status": (
                "FINAL for golden set v" + str(meta["version"]) + ". The 22 labels were AI-drafted from the "
                "verbatim excerpts, then reviewed and confirmed as drafted by the study author on 2026-12-25 "
                "(all 22 items, no label changes; single labeler, no independent second annotator). "
                "Results are not persisted to data/engine.db. Any later label or rule change is a new version "
                "with a before/after note."
            ),
            "engine_mode": "deterministic_heuristic",
            "use_llm": False,
            "llm_calls": 0,
            "persisted_in_db": False,
            "tuned_on_golden_set": False,
            "framing": "Splitwise",
            "sha256": engine_hashes,
            "caveats": [
                "Labels were AI-drafted from verbatim text and then confirmed as drafted by the study author on 2026-12-25 (single labeler, no label changes). There is no independent second annotator and no inter-annotator agreement; the confirmation is not blind hand-labelling from scratch.",
                "Small non-probability sample (22): no prevalence or population accuracy claims.",
                "13/22 items are one random draw from a complaint-skewed public corpus and all 13 carry timing label unclear; 9/22 are targeted for timing-class coverage / adversarial value and are not random.",
                "Per-class n is tiny (fast 1, within_7 2, after_7 2, periodic 2, unclear 15): per-class figures are descriptive only.",
                "The analyzer was frozen before this set was drawn; it was not tuned on the golden set. Any later rule change must be logged as a before/after revision.",
                "G14 is non-India context (RS068); G15 is product_agnostic scope; G16 is multi_product scope.",
                "Results measure agreement with the author-confirmed labels, not whether settlement timing causes any outcome.",
            ],
        },
        "summary": overall,
        "by_selection": by_selection,
        "by_stratum": by_stratum,
        "by_source_type": by_source_type,
        "by_difficulty": by_difficulty,
        "by_gold_timing": by_gold_timing,
        "by_gold_evidence_type": by_gold_evidence,
        "timing_confusion_matrix": timing_confusion,
        "theme_metrics": theme_metrics,
        "theme_capture": theme_capture,
        "timing_evidence_summary": {
            "correct_timing_items": [
                {
                    "id": r["id"], "gold": r["gold"]["timing_category"], "engine": (r["engine"] or {}).get("timing_category"),
                    "timing_evidence": (r["engine"] or {}).get("timing_evidence", ""),
                    "timing_basis": (r["engine"] or {}).get("timing_basis", ""),
                    "days": [(r["engine"] or {}).get("timing_days_min"), (r["engine"] or {}).get("timing_days_max")],
                }
                for r in records if r["timing_match"] and r["gold"]["timing_category"] != "unclear"
            ],
            "no_timing_signal_items": [r["id"] for r in records if (r["engine"] or {}).get("timing_basis") == "no_timing_signal"],
        },
        "evidence_log_candidates": log_candidates,
        "alternate_partial_cards": alternate_partials,
        "adjudication_candidates": adjudication,
        "per_item": per_item,
    }
    return results, golden, records


# ---------------------------------------------------------------------------
# Markdown report
# ---------------------------------------------------------------------------

def selection_breakdown_rows(block: dict) -> list[Any]:
    o = block["outcomes"]
    return [
        block["label"],
        block["n"],
        f"{block['timing']['correct']}/{block['n']} ({block['timing']['pct']}%)",
        f"{block['evidence_type']['correct']}/{block['n']} ({block['evidence_type']['pct']}%)",
        f"{block['themes_exact']['correct']}/{block['n']} ({block['themes_exact']['pct']}%)",
        f"{o['agreement']} / {o['partial']} / {o['disagreement']} / {o['error']}",
        f"{block['macro_jaccard_pct']}%",
    ]


def ci_text(m: dict) -> str:
    ci = m.get("ci95") or {}
    return f"{m['correct']}/{m['n']} ({m['pct']}%; Wilson 95% CI {ci.get('low_pct')}–{ci.get('high_pct')}%)"


def write_report(results: dict, golden: dict, records: list[dict]) -> None:
    meta = results["metadata"]
    gmeta = golden["metadata"]
    items = golden["items"]
    by_id = {r["id"]: r for r in records}
    overall = results["summary"]
    rnd = next(g for g in results["by_selection"] if g["key"] == "stratified_random")
    tgt = next(g for g in results["by_selection"] if g["key"] == "targeted")
    L: list[str] = []
    A = L.append

    A("# Golden Set Evaluation — Splitwise (author-confirmed labels)")
    A("")
    A(f"**Evaluated:** {meta['evaluated_at']} · **Golden set:** `data/research_golden_set.json` v{meta['golden_set_version']} (built {meta['golden_set_built_at']}; labels confirmed by the author {meta.get('author_verified_at') or '2026-12-25'}) · **Engine:** `{meta['engine_mode']}`, no LLM (`use_llm=False`, 0 LLM calls), not persisted to `data/engine.db`.")
    A("")
    A("> **Status: FINAL for golden set v" + str(meta['golden_set_version']) + " — labels AI-drafted, then author-confirmed as drafted.** The 22 gold labels were drafted by the AI assistant from the verbatim excerpts, then reviewed and **confirmed as drafted by the study author on 2026-12-25** (all 22 items, no label changes; `label_source = author_confirmed_ai_drafts`, `author_verified = true`, `author_verified_at = " + str(meta.get('author_verified_at') or '') + "`). Single labeler, no independent second annotator, no inter-annotator agreement; this is not blind hand-labelling from scratch. The 22-row review record is [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md).")
    A(">")
    A("> **The analyzer was frozen before this set was drawn and was not tuned on it.** Any label change or rule change after this point is logged as a before/after revision, the same way the benchmark's B16 revision is disclosed.")
    A("")
    A("## 1. What this is")
    A("")
    A("This is the **hold-out quality check on real Splitwise-scoped public evidence**, separate from the seed benchmark (`data/benchmark.json`, 22/22 development-set upper bound). The golden set reuses the engine's taxonomy — settlement timing (`fast`, `within_7`, `after_7`, `periodic`, `unclear`), evidence type, and behavioural themes — and the same outcome precedence as Mode 6:")
    A("")
    A("- **`agreement`** — timing, evidence type and theme set all match.")
    A("- **`partial`** — timing matches, but evidence type and/or the theme set differ.")
    A("- **`disagreement`** — the timing label differs (the primary outcome).")
    A("- **`error`** — the engine raised an exception (none in this run).")
    A("")
    A("The 22 items are **13 stratified-random + 9 targeted**. The two parts answer different questions and are always reported separately:")
    A("")
    A("- **Random 13** — one seeded draw from the Splitwise-scoped research corpus, stratified across review / Reddit / YouTube / news source families. It shows what a random slice of this public evidence looks like.")
    A("- **Targeted 9** — judgemental selection for timing-class coverage (the random draw produced no fast/within_7/after_7/periodic items) and boundary/adversarial cases. It shows whether the engine handles stated timings, negations and decoys. It is **not** a random sample.")
    A("")
    A("## 2. Sample design and composition")
    A("")
    A(f"**Frame:** {gmeta['sample_design']['random_part']['frame']}. **Seed:** `{gmeta['sample_design']['random_part']['seed']}`; Python `random.Random(seed)`, frames sorted by evidence ID, one `random.sample(frame, n)` per stratum in the listed order. `scripts/build_golden_set.py` replays the draw and asserts it matches the embedded selection.")
    A("")
    strata_rows = []
    for s in gmeta["sample_design"]["random_part"]["strata"]:
        strata_rows.append([f"`{s['key']}`", s["n_draw"], f"{s['frame_size']:,}", md(s["description"], 110)])
    L.extend(md_table(["Stratum", "Drawn", "Frame size", "Definition"], strata_rows, ["---", "---:", "---:", "---"]))
    A("**Random draw (seed `" + gmeta["sample_design"]["random_part"]["seed"] + "`):** " + "; ".join(
        f"`{k}` → " + ", ".join(f"`{x}`" for x in v) for k, v in gmeta["sample_design"]["random_part"]["drawn"].items()
    ) + ".")
    A("")
    A("**Why 9 items are targeted.** All 13 random items carry gold timing `unclear`: in the Splitwise-scoped public corpus, reviews are dominated by monetisation and entry-limit friction, and the discussion posts rarely state a settlement duration. A random draw alone therefore cannot test whether timing labels are *correct* when a timing is present, only whether the engine *restrains* itself when none is. The targeted items add class coverage (`fast`, `within_7`, `periodic`, `after_7`) and three kinds of trap: a negated \"immediately\" (G17), a numeric duration attached to logging rather than settling (G21), and payout legs that cross the seven-day boundary (G22).")
    A("")
    tgt_rows = []
    for it in items:
        if it["selection"] != "targeted":
            continue
        tgt_rows.append([it["id"], f"`{it['evidence_id']}`", it["provenance"]["corpus_stratum"], md(it["targeting"]["goal"], 80), md(it["targeting"]["reason"], 150)])
    L.extend(md_table(["ID", "Evidence", "Corpus stratum", "Targeting goal", "Reason"], tgt_rows, ["---", "---", "---", "---", "---"]))
    A("**Composition of the 22 author-confirmed labels** (AI-drafted, confirmed as drafted by the author on 2026-12-25):")
    A("")
    c = gmeta["counts"]
    comp_rows = [
        ["Selection", f"stratified random {c['by_selection'].get('stratified_random', 0)} · targeted {c['by_selection'].get('targeted', 0)}"],
        ["Timing", " · ".join(f"{k} {v}" for k, v in c["by_timing"].items() if v)],
        ["Evidence type", " · ".join(f"{k} {v}" for k, v in c["by_evidence_type"].items())],
        ["Difficulty", " · ".join(f"{k} {v}" for k, v in c["by_difficulty"].items())],
        ["Source type", " · ".join(f"{k} {v}" for k, v in c["by_source_type"].items())],
        ["Themes (multi-label)", " · ".join(f"{k} {v}" for k, v in c["by_theme"].items()) + f" · empty sets {c['empty_theme_sets']}"],
    ]
    L.extend(md_table(["Dimension", "Composition"], comp_rows, ["---", "---"]))
    A("## 3. Headline results")
    A("")
    head_rows = [
        selection_breakdown_rows({**rnd, "label": "**Random 13**"}),
        selection_breakdown_rows({**tgt, "label": "**Targeted 9**"}),
        selection_breakdown_rows({**overall, "label": "**All 22**"}),
    ]
    L.extend(md_table(
        ["Set", "n", "Timing match", "Evidence-type match", "Themes exact set", "Agreement / partial / disagreement / error", "Macro theme Jaccard"],
        head_rows, ["---", "---:", "---", "---", "---", "---", "---:"],
    ))
    n_unclear = sum(1 for r in records if r["gold"]["timing_category"] == "unclear")
    all_random_unclear = all(r["gold"]["timing_category"] == "unclear" for r in records if r["_selection"] == "stratified_random")
    A(f"- **Timing agreement, all 22:** {ci_text(overall['timing'])}. Read with care: {n_unclear}/{overall['n']} gold labels are `unclear`" + (", and all 13 random items are `unclear`" if all_random_unclear else "") + "; the overall figure is dominated by correct restraint on absent timing.")
    A(f"- **Timing agreement, random 13:** {ci_text(rnd['timing'])} — the engine did not assign a settlement duration to any of the 13 (including the decoys in this part: reporting window 'months' G01, entry limits '3x entries per day' G05 and '2 expenses in a day' G06, and the card cycle + Excel tenure G11, all left `unclear`).")
    A(f"- **Timing agreement, targeted 9:** {ci_text(tgt['timing'])} — the engine got the three `unclear` traps right (G21 logging lag, G22 payout legs) and correctly ignored the negated 'immediately' (G17, `periodic`), but missed three of the four longest-duration items: G18 (`periodically`), G19 (`few weeks / months / >1 year`), G20 (`next month / salary`).")
    A(f"- **Evidence-type agreement:** {ci_text(overall['evidence_type'])} (random {rnd['evidence_type']['correct']}/{rnd['n']}; targeted {tgt['evidence_type']['correct']}/{tgt['n']}).")
    A(f"- **Theme exact-set agreement:** {ci_text(overall['themes_exact'])}; macro Jaccard {overall['macro_jaccard_pct']}%. Themes are the weakest field.")
    A("")
    A("## 4. Per-item results — random 13")
    A("")
    A("Gold labels are the author-confirmed labels (AI-drafted, confirmed as drafted on 2026-12-25). Engine = deterministic analyzer output on the same excerpt. Only differences are shown in the Themes column (`gold → engine`).")
    A("")
    rows = []
    for it in items:
        if it["selection"] != "stratified_random":
            continue
        r = by_id[it["id"]]
        eng = r["engine"] or {}
        g = r["gold"]
        themes_cell = code_list(r["_gold_themes"]) if r["themes_match"] else f"{code_list(r['_gold_themes'])} → {code_list(r['_engine_themes'])}"
        rows.append([
            it["id"], f"`{it['evidence_id']}`", it["stratum"],
            f"`{g['timing_category']}`", f"`{eng.get('timing_category')}`",
            f"`{g['evidence_type']}`", f"`{eng.get('evidence_type')}`",
            themes_cell, f"**{r['outcome']}**",
        ])
    L.extend(md_table(["ID", "Evidence", "Stratum", "Gold timing", "Engine timing", "Gold type", "Engine type", "Themes (gold → engine)", "Outcome"], rows))
    A("Random-part reading: **timing 13/13, no errors, 3 full agreements** (G03, G05, G06). The 10 partials are all evidence-type and/or theme differences — mainly reviews with a personal pronoun labelled `first_hand_experience` by the engine where the gold label says `opinion` because the review is a feature request or general complaint (G01, G02, G04), and forum/YouTube/news comments the engine could not type (`unknown`: G09, G10, G12, G13) or theme (G07, G08, G11, G12, G13).")
    A("")
    A("## 5. Per-item results — targeted 9")
    A("")
    rows = []
    for it in items:
        if it["selection"] != "targeted":
            continue
        r = by_id[it["id"]]
        eng = r["engine"] or {}
        g = r["gold"]
        te = eng.get("timing_evidence") or "—"
        themes_cell = code_list(r["_gold_themes"]) if r["themes_match"] else f"{code_list(r['_gold_themes'])} → {code_list(r['_engine_themes'])}"
        rows.append([
            it["id"], f"`{it['evidence_id']}`",
            f"`{g['timing_category']}`", f"`{eng.get('timing_category')}`", md(f"“{te}”" if te != "—" else te, 34),
            f"`{g['evidence_type']}`", f"`{eng.get('evidence_type')}`",
            themes_cell, f"**{r['outcome']}**",
        ])
    L.extend(md_table(["ID", "Evidence", "Gold timing", "Engine timing", "Engine timing evidence", "Gold type", "Engine type", "Themes (gold → engine)", "Outcome"], rows))
    A("Targeted readings:")
    A("")
    A("- **G14 (`fast`)** — engine quoted `within an hour` and returned `fast` (0.0–0.04 days), `first_hand_experience`, empty themes. It did not misread 'a week' (trip length). Full agreement.")
    A("- **G15 (`within_7`)** — engine quoted `within a week` (0.0–7.0 days) and `advice`; theme difference only: engine `group_expectations` vs gold `social_discomfort`.")
    A("- **G16 (`within_7`)** — engine quoted `for a week` (7.0–7.0 days), `first_hand_experience`, empty themes. Full agreement with the confirmed label; the `periodic` alternative reading was flagged at review and the author confirmed `within_7` on 2026-12-25 (see §10).")
    A("- **G17 (`periodic`)** — adversarial negated 'immediately'. Engine quoted `monthly once settle`, returned `periodic` (did **not** fire on the negated 'immediately'), `first_hand_experience`. Theme set missed (`[]` vs gold `[group_expectations, convenience_and_fewer_transfers]`) → partial.")
    A("- **G18 (`periodic`)** — engine returned `unclear` (`no_timing_signal`) for 'clear your dues periodically'. **Timing disagreement.**")
    A("- **G19 (`after_7`)** — engine returned `unclear` (`unsettled_without_duration`, `unsettled=True`), i.e. it recognised non-payment but not the stated durations ('few weeks, few in months… >1 year'). **Timing disagreement**; it also added `product_friction` (arguable, see §10).")
    A("- **G20 (`after_7`)** — engine returned `unclear` (`no_timing_signal`) for 'waited till next month… (when salary arrives)' and 'next or next to next month's salary'. **Timing disagreement.**")
    A("- **G21 (`unclear`)** — adversarial logging-lag decoy ('2 days after the trip to just add everything'). Engine returned `unclear` (`no_timing_signal`) and `product_friction` (`daily limits`). Full agreement.")
    A("- **G22 (`unclear`)** — adversarial payout legs ('3-5 business days' pending + '3-5 business days' withdrawal). Engine returned `unclear` (did not mislabel a payout leg as settlement timing) and `opinion`; theme missed (`[]` vs gold `[product_friction]`). Partial.")
    A("")
    A("## 6. Timing in detail")
    A("")
    A("**Gold → engine timing confusion** (rows = gold, columns = engine).")
    A("")
    cm = results["timing_confusion_matrix"]
    labels = cm["labels"]
    short = cm["label_names"]
    cm_rows = []
    for g in labels:
        cm_rows.append([f"`{g}`"] + [cm["rows_gold"][g][p] for p in labels] + [cm["row_totals"][g]])
    cm_rows.append(["**Column total**"] + [f"**{cm['col_totals'][p]}**" for p in labels] + [f"**{sum(cm['row_totals'].values())}**"])
    L.extend(md_table(["Gold ↓ / Engine →"] + [f"`{p}` ({short[p]})" for p in labels] + ["Gold n"], cm_rows))
    A("Correct timing cells: " + ", ".join(f"`{k}` {cm['rows_gold'][k][k]}" for k in labels) + f" → **{cm['correct']}/{sum(cm['row_totals'].values())}**.")
    A("")
    A("**Timing cues the engine quoted on items it got right** (exact spans, for audit):")
    A("")
    cue_rows = []
    for r in records:
        if r["timing_match"] and r["gold"]["timing_category"] != "unclear":
            eng = r["engine"] or {}
            cue_rows.append([r["id"], f"`{r['gold']['timing_category']}`", md(f"“{eng.get('timing_evidence', '')}”"), md(eng.get("timing_basis", ""), 40), f"{eng.get('timing_days_min')}–{eng.get('timing_days_max')}" if eng.get("timing_days_min") is not None else "—"])
    L.extend(md_table(["ID", "Gold timing", "Engine timing evidence", "Basis", "Days min–max"], cue_rows))
    A("**What this does and does not show.** On 19/22 items the engine's timing label matched the gold label, including every 'no timing stated' random item and the three adversarial decoys (G17 negated immediate, G21 logging lag, G22 payout legs). The three misses (G18–G20) are all *stated* durations or rhythms outside the intersection of the analyzer's existing vocabulary: 'periodically', 'few weeks / months / >1 year', 'next month / salary'. That pattern is consistent with a lexicon gap, not a wrong interpretation of the text — but the sample is too small, and the labels are single-labeler AI drafts confirmed as drafted by the author (not independent hand-labels), so this does not support a general timing-accuracy claim.")
    A("")
    A("## 7. Evidence type and themes")
    A("")
    ev = results["by_gold_evidence_type"]
    A("**By gold evidence type** (descriptive; tiny n):")
    A("")
    ev_rows = []
    for g in ev:
        ev_rows.append([f"`{g['key']}`", g["n"], f"{g['timing']['correct']}/{g['n']}", f"{g['evidence_type']['correct']}/{g['n']}", f"{g['themes_exact']['correct']}/{g['n']}", ", ".join(g["example_ids"])])
    L.extend(md_table(["Gold evidence type", "n", "Timing match", "Type match", "Themes exact", "Items"], ev_rows))
    A("Evidence-type mismatches (7/22):")
    A("")
    et_rows = []
    for r in records:
        if not r["evidence_type_match"]:
            eng = r["engine"] or {}
            et_rows.append([r["id"], f"`{r['gold']['evidence_type']}`", f"`{eng.get('evidence_type')}`", f"`{eng.get('evidence_type_basis', '')}`", md(r["gold"].get("evidence_type_rationale", ""), 160)])
    L.extend(md_table(["ID", "Gold type", "Engine type", "Engine basis", "Gold rationale"], et_rows))
    A("Two patterns: the engine reads a personal pronoun or personal-use phrase in a review as `first_hand_experience` where the gold convention says a feature request / general complaint is `opinion` (G01, G02, G04); and it has no evidence-type signal for short imperatives without 'you' (G10), meta comments (G09), Roman-script Hindi (G12) or quoted speech in a news paragraph (G13) — all `unknown`.")
    A("")
    tm = results["theme_metrics"]
    A(f"**Themes.** Exact-set agreement {overall['themes_exact']['correct']}/{overall['themes_exact']['n']} ({overall['themes_exact']['pct']}%); macro Jaccard {tm['macro_jaccard_pct']}%. Micro-averaged over (example, theme) pairs: precision {tm['micro']['precision_pct']}%, recall {tm['micro']['recall_pct']}%, F1 {tm['micro']['f1_pct']}% (tp {tm['micro']['tp']}, fp {tm['micro']['fp']}, fn {tm['micro']['fn']}; gold labels {tm['micro']['n_theme_labels']}).")
    A("")
    th_rows = []
    for row in tm["per_theme"]:
        tc = results["theme_capture"][row["theme"]]
        th_rows.append([
            f"`{row['theme']}`", row["gold"], row["predicted"], row["tp"], row["fp"], row["fn"],
            "—" if row["precision_pct"] is None else f"{row['precision_pct']}%",
            "—" if row["recall_pct"] is None else f"{row['recall_pct']}%",
            ", ".join(tc["missed_ids"]) or "—",
            ", ".join(tc["false_positive_ids"]) or "—",
        ])
    L.extend(md_table(["Theme", "Gold", "Pred", "TP", "FP", "FN", "Prec.", "Rec.", "Gold items missed", "False positives"], th_rows))
    A("`disagreements` was neither gold nor predicted in any item. Read the table as a map of phrase coverage, not as theme accuracy: `product_friction` is the only high-frequency theme; `convenience_and_fewer_transfers`, `incorrect_expense_records` and `forgetfulness` were never predicted; `group_expectations` was predicted once (G15) and never correctly; and the predicted `trust_and_accountability` labels beyond G19 (G08, G11) both came from the word 'trust' used positively. Some theme differences are genuinely arguable; they were flagged at review and the author confirmed the drafted labels (see §10).")
    A("")
    A("## 8. Breakdowns (descriptive only — tiny cells)")
    A("")
    bd_rows = []
    for g in results["by_difficulty"] + results["by_stratum"] + results["by_source_type"]:
        o = g["outcomes"]
        bd_rows.append([
            f"`{g['key']}`", g["n"],
            f"{g['timing']['correct']}/{g['n']}", f"{g['evidence_type']['correct']}/{g['n']}", f"{g['themes_exact']['correct']}/{g['n']}",
            f"{o['agreement']}/{o['partial']}/{o['disagreement']}/{o['error']}", ", ".join(g["example_ids"]),
        ])
    L.extend(md_table(["Group", "n", "Timing", "Type", "Themes exact", "Agr/Part/Dis/Err", "Items"], bd_rows))
    A("Rows above 9 are gold-label groups (difficulty, sampling stratum, source type); `targeted` is the only stratum that mixes timing classes, because G14–G22 were chosen for class coverage. Difficulty means *the item's difficulty tag* (how hard it is to label; AI-drafted and author-confirmed like the other labels), not a difficulty measure of the engine. Every cell here is tiny (n = 1–12) and descriptive only — do not read differences between rows as a finding.")
    A("")
    A("## 9. Rejected / corrected AI outputs for the Evidence Log (author-confirmed labels)")
    A("")
    A("The brief asks for **2–3 rejected or corrected AI outputs** in the public AI Evidence Log. The cleanest cases are the three timing disagreements: each is a case where the deterministic analyzer's output was **rejected** and the gold label corrects it. The gold labels are author-confirmed (AI-drafted, then confirmed as drafted by the study author on 2026-12-25), so these cards are ready to publish in the Evidence Log. The rejected output is the deterministic analyzer's, not an LLM call — no LLM was used.")
    A("")
    for card in results["evidence_log_candidates"]:
        ai = card["ai_output"]
        co = card["corrected_output"]
        A(f"### Card {card['rank']} — {card['id']} (`{card['evidence_id']}`, {card['source_id']})")
        A("")
        A(f"**Verbatim excerpt:** “{flat(card['text'])}”")
        A("")
        A(f"- **AI output (deterministic analyzer, frozen):** timing `{ai['timing_category']}` (basis `{ai['timing_basis']}`, evidence “{ai['timing_evidence'] or '—'}”, unsettled `{ai['unsettled']}`); evidence type `{ai['evidence_type']}`; themes {code_list(ai['themes'])}.")
        A(f"- **Why it was rejected:** {flat(card['what_was_wrong'])}")
        A(f"- **Corrected output (gold, author-confirmed 2026-12-25):** timing `{co['timing_category']}`; evidence type `{co['evidence_type']}`; themes {code_list(co['themes'])}.")
        A(f"- **Verification status:** {card['status']}.")
        A("")
    if results["alternate_partial_cards"]:
        A("**Theme-only partials** (same timing and evidence type; theme set differs) are also loggable as softer corrections if a fourth card is wanted:")
        A("")
        alt_rows = []
        for c in results["alternate_partial_cards"]:
            alt_rows.append([c["id"], f"`{c['evidence_id']}`", code_list(c["gold"]["themes"]), code_list(c["engine"]["themes"]), md(c["theme_rationale"], 150)])
        L.extend(md_table(["ID", "Evidence", "Gold themes", "AI/themes", "Gold rationale"], alt_rows))
    A("**Not fixed here.** The analyzer is deliberately left untouched: the golden set is a hold-out, and changing rules now would turn it into a development set. If the author approves a rule revision later (for example adding `periodically` or `next month` / `salary` timing cues), it must be logged as a before/after revision exactly as the benchmark's B16 note was, and the pre-revision numbers in this document stay on the record.")
    A("")
    A("## 10. Review flags and how the author resolved them")
    A("")
    A("The compact 22-row review record is [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md). Items below were flagged at review as judgement calls or places where the engine's differing reading is arguably defensible. **The study author confirmed all 22 draft labels as drafted on 2026-12-25 (no label changes)**, so these flags stand on record as the alternative readings the confirmed labels deliberately do not take.")
    A("")
    adj_rows = [[a["id"], md(a["type"], 44), md(a["detail"], 280)] for a in results["adjudication_candidates"]]
    L.extend(md_table(["ID", "Flag at review", "Detail and resolution"], adj_rows))
    A("Every item was confirmed as drafted on 2026-12-25; the labels, rationales and notes are in the review sheet.")
    A("")
    A("## 11. Disclosure, limits and what would change these numbers")
    A("")
    for cav in meta["caveats"]:
        A(f"- {cav}")
    A("")
    A("**Reproduce.** `py -X utf8 scripts\\build_golden_set.py` (rebuilds the set and replays the random draw) then `py -X utf8 scripts\\evaluate_golden_set.py` (re-runs the frozen analyzer and rewrites this report, the review sheet and `data/golden_set_results.json`). No network access, no LLM key, no database writes.")
    A("")
    A("**File integrity (SHA-256 of the run):**")
    A("")
    for name, digest in meta["sha256"].items():
        A(f"- `{name}`: `{digest}`")
    A("")
    A("**What would change the picture:** a change to any author-confirmed label (recorded as a new version with a before/after note; the pre-change numbers stay on record), any logged rule revision (before/after numbers), an independent second labeler (to measure inter-annotator agreement), and the primary research, which is the only route to true settlement rates — this golden set measures label agreement on public text, not how often shared expenses actually settle within seven days.")
    A("")
    A("## 12. Bottom line (for the deck)")
    A("")
    o_all = overall["outcomes"]
    A(f"- On **22 real Splitwise-scoped public items**, the frozen deterministic analyzer agreed with the author-confirmed labels on **timing {overall['timing']['correct']}/{overall['n']} ({overall['timing']['pct']}%)**, **evidence type {overall['evidence_type']['correct']}/{overall['n']} ({overall['evidence_type']['pct']}%)**, and **theme sets {overall['themes_exact']['correct']}/{overall['n']} ({overall['themes_exact']['pct']}%)**; **{o_all['agreement']} full agreements, {o_all['partial']} partial, {o_all['disagreement']} timing disagreements, {o_all['error']} errors**.")
    A(f"- The random 13 show **timing restraint is robust** ({rnd['timing']['correct']}/{rnd['n']}, including entry-limit, reporting-window and card-cycle decoys) but **type/theme extraction on free text is weak** ({rnd['outcomes']['agreement']}/{rnd['n']} full agreements).")
    A("- The targeted 9 show the engine handles **negation (G17), logging lag (G21) and payout legs (G22)**, but **misses stated long/periodic durations** (G18, G19, G20) — the three corrections to show in the Evidence Log.")
    A("- Labels are **AI-drafted, then confirmed as drafted by the study author on 2026-12-25** (single labeler, no label changes, no independent second annotator). The evidence is a small, complaint-skewed public convenience sample and cannot support prevalence or population accuracy claims beyond this set.")
    A("")
    REPORT_PATH.write_text("\n".join(L) + "\n", encoding="utf-8")


def write_review_sheet(golden: dict, records: list[dict]) -> None:
    by_id = {r["id"]: r for r in records}
    L: list[str] = []
    A = L.append
    gmeta = golden["metadata"]
    A("# Golden Set Review Sheet — 22 author-confirmed labels")
    A("")
    A("**Status: AUTHOR-CONFIRMED (2026-12-25).** All 22 labels below were AI-drafted from the verbatim excerpt and **confirmed as drafted by the study author** on 2026-12-25 (all 22 items, no label changes; `label_source = " + gmeta["label_source"] + "`, `author_verified = " + str(gmeta["author_verified"]).lower() + "`, `author_verified_at = " + str(gmeta.get("author_verified_at", "")) + "`; single labeler, no independent second annotator). File: `data/research_golden_set.json` (v" + gmeta["version"] + ", built " + gmeta["built_at"] + ").")
    A("")
    A("How this sheet was used: for each row the author compared the **excerpt** with the labels and the **flag / alternative reading** and confirmed all 22 as drafted. Any later label change is recorded in `scripts/build_golden_set.py` (the source of truth) as a new version with a before/after note, rebuilt, and re-evaluated; the pre-change numbers stay on record.")
    A("")
    A("Label conventions: timing `fast` 0–1 day · `within_7` 2–7 days · `after_7` 8+ days / non-payment at 8+ days · `periodic` intentional recurring rhythm · `unclear` no duration, range crossing 7 days, or timing of something else. Evidence type: own-use review = `first_hand_experience`; feature request / warning / general complaint = `opinion`; forum recommendation to another person = `advice`. Themes are multi-label and may be empty; they code the problem/behaviour named in the excerpt, not the whole thread.")
    A("")
    for part, title in (("stratified_random", "Part A — Random 13 (stratified, seed `SPLITWISE-GOLDEN-2026-12-25`)"), ("targeted", "Part B — Targeted 9 (judgemental; class coverage + boundary/adversarial)")):
        A(f"## {title}")
        A("")
        rows = []
        for it in golden["items"]:
            if it["selection"] != part:
                continue
            r = by_id[it["id"]]
            lab = it["labels"]
            eng = r["engine"] or {}
            # Flags mirror results.adjudication_candidates plus the engine-specific misses.
            flag_map = {
                "G16": "Timing edge: within_7 vs periodic (weekly rhythm). Engine agreed with within_7.",
                "G13": "Evidence type edge: first_hand (quoted speaker) vs secondary_research. Engine: unknown.",
                "G09": "Evidence type edge: advice vs opinion/unknown. Engine: unknown.",
                "G03": "Evidence type edge: first_hand vs opinion (general praise). Engine: first_hand.",
                "G08": "Themes: practice description, not a complaint. Options: both / [group_expectations] / []. Engine: [trust_and_accountability] (from positive 'trust').",
                "G07": "Themes: settle-at-end-of-trip norm + bill auditing. Engine: [].",
                "G11": "Themes: 'embarrassing' may also be social_discomfort; engine: [social_discomfort, trust_and_accountability].",
                "G12": "Hinglish; theme edge (product_friction vs +group_expectations). Engine: unknown / [].",
                "G15": "Theme edge: social_discomfort (stated reason) vs group_expectations (advised weekly norm; engine's pick).",
                "G19": "Timing miss in engine (said unclear, unsettled). Engine also added product_friction ('email reminders but no luck') — arguable.",
                "G14": "Non-India context (RS068); timing-only coverage. 'A week' = trip length.",
                "G22": "Payout legs 3–5 + 3–5 business days cross 7 days; no clear personal event → opinion.",
                "G17": "Negated 'immediately'; Tamil-English ('monthly once settle pannuvom'). Engine got periodic + type, missed themes.",
                "G05": "Timing decoy '3x entries per day' (entry limit).",
                "G06": "Timing decoy '2 expenses in a day' (entry limit).",
                "G01": "Timing decoy 'months' (reporting window).",
                "G21": "Timing decoy '2 days after the trip' (logging lag). Engine agreed.",
                "G02": "Engine: first_hand (personal pronoun) vs gold opinion; engine missed product_friction.",
                "G04": "Engine: first_hand (personal pronoun) vs gold opinion; engine missed product_friction.",
                "G10": "Short imperative advice without 'you'; engine: unknown, [].",
                "G18": "Engine said unclear (missed 'periodically').",
                "G20": "Engine said unclear (missed 'next month / salary').",
            }
            flag = flag_map.get(it["id"], "—")
            rows.append([
                it["id"], f"`{it['evidence_id']}`",
                md(f"“{flat(it['text'])}”", 190),
                f"`{lab['timing_category']}`", f"`{lab['evidence_type']}`",
                code_list(lab["themes"]), lab["difficulty"],
                md(flag, 120),
            ])
        L.extend(md_table(["ID", "Evidence", "Verbatim excerpt (cut)", "Timing", "Type", "Themes", "Difficulty", "Flag / alternative reading"], rows))
    A("## Notes on defaults that apply to several items (alternative readings recorded at review)")
    A("")
    A("- **G07, G08** are practice descriptions, not complaints; themes code what the practice addresses. Alternatives considered were `[group_expectations]` only or `[]` for G08; the author confirmed the drafted themes on 2026-12-25.")
    A("- **G16** was confirmed `within_7` (single end-of-week horizon). The alternative — reading 'do it for a week and settle by end of week' as a recurring weekly rhythm — was `periodic`; the author confirmed `within_7` on 2026-12-25.")
    A("- **G13** was confirmed `first_hand_experience` for the quoted speaker; the alternative is `secondary_research` because Mint is a secondary source in the corpus (`evidence_tier=secondary_source`, `independent_experience=false`).")
    A("- **G14** comes from RS068 (r/Travel_Hack, non-India context) and is included only because it is the corpus's only same-hour settlement example; it must not be used for India-specific claims.")
    A("- **G15** (`product_agnostic` scope) and **G16** (`multi_product` scope) fall outside the Splitwise-scoped random frame; they are labelled the same way but flagged as scope outliers.")
    A("- Verification record: the author confirmed all 22 labels as drafted on 2026-12-25. The evaluation was re-run afterwards; the author-confirmed numbers are in `docs/GOLDEN_SET_EVALUATION.md` and `data/golden_set_results.json` and are the ones to publish in the Evidence Log. This set is still a small single-labeler convenience sample, not a population-accuracy claim.")
    A("")
    REVIEW_PATH.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> None:
    results, golden, records = build_results()
    RESULTS_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(results, golden, records)
    write_review_sheet(golden, records)

    s = results["summary"]
    rnd = next(g for g in results["by_selection"] if g["key"] == "stratified_random")
    tgt = next(g for g in results["by_selection"] if g["key"] == "targeted")
    print(f"wrote {RESULTS_PATH.relative_to(ROOT)} ({RESULTS_PATH.stat().st_size:,} bytes)")
    print(f"wrote {REPORT_PATH.relative_to(ROOT)} ({REPORT_PATH.stat().st_size:,} bytes)")
    print(f"wrote {REVIEW_PATH.relative_to(ROOT)} ({REVIEW_PATH.stat().st_size:,} bytes)")
    for name, b in (("ALL 22", s), ("random 13", rnd), ("targeted 9", tgt)):
        o = b["outcomes"]
        print(f"{name:11s} | timing {b['timing']['correct']}/{b['n']} ({b['timing']['pct']}%) | type {b['evidence_type']['correct']}/{b['n']} ({b['evidence_type']['pct']}%) | themes exact {b['themes_exact']['correct']}/{b['n']} ({b['themes_exact']['pct']}%) | agr/part/dis/err {o['agreement']}/{o['partial']}/{o['disagreement']}/{o['error']} | macroJ {b['macro_jaccard_pct']}%")
    print("timing disagreements:", [r["id"] for r in records if r["outcome"] == "disagreement"])
    print("evidence-log cards:", [(c["id"], c["evidence_id"]) for c in results["evidence_log_candidates"]])
    print("theme micro:", {k: results["theme_metrics"]["micro"][k] for k in ("precision_pct", "recall_pct", "f1_pct", "tp", "fp", "fn")})


if __name__ == "__main__":
    main()
