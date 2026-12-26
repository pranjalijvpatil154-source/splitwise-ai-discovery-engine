"""Mode 6 — AI quality evaluation against human-labelled examples.

The evaluator runs the real engine (``analyze_evidence``) on each labelled example
inside a throw-away in-memory SQLite database, so held-out examples never touch the
main corpus. It compares three fields against the human labels:

* ``timing_category`` (single label) — the primary outcome;
* ``evidence_type`` (single label);
* ``themes`` (multi-label set).

Per-example outcome:

* ``error``          — the engine raised an exception or returned an unusable prediction;
* ``disagreement``   — the timing label differs (the primary outcome);
* ``partial``        — timing agrees, but evidence type or theme set differs;
* ``agreement``      — all three fields match exactly.

Nothing here is a population estimate: the bundled benchmark is a small, single-labeler
convenience sample that was also inspected while the deterministic rules were revised.
"""

from __future__ import annotations

import copy
import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Any

from . import db, ingestion, spreadsheet
from .config import EVIDENCE_TYPES, THEMES, TIMING_CATEGORIES, TIMING_ORDER, THEME_ORDER
from .utils import clean_text, json_loads, pct, utc_now

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PATH = ROOT / "data" / "benchmark.json"
MAX_EVAL_EXAMPLES = 100
MAX_EVAL_TEXT_CHARS = 12000
DIFFICULTIES = ("clear", "ambiguous", "adversarial")
OUTCOME_ORDER = ("agreement", "partial", "disagreement", "error")


class EvaluationError(ValueError):
    """Invalid evaluation input. The message is safe to show in the UI."""


# ---------------------------------------------------------------------------
# Benchmark / custom example loading & validation
# ---------------------------------------------------------------------------

def load_benchmark(path: str | Path | None = None) -> dict[str, Any]:
    bench_path = Path(path) if path else BENCHMARK_PATH
    if not bench_path.exists():
        raise EvaluationError(
            "Held-out benchmark not found. Run: py scripts/build_benchmark.py"
        )
    raw = json.loads(bench_path.read_text(encoding="utf-8"))
    examples = validate_examples(raw.get("examples"), label_source="benchmark")
    return {"metadata": raw.get("metadata") or {}, "examples": examples}


def _clean_themes(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        value = [v.strip() for v in value.split(",") if v.strip()]
    if not isinstance(value, (list, tuple)):
        raise EvaluationError("themes must be a list of theme keys.")
    out: list[str] = []
    for item in value:
        key = str(item).strip()
        if not key:
            continue
        if key in THEMES and key not in out:
            out.append(key)
        elif key.lower() in THEMES and key.lower() not in out:
            out.append(key.lower())
        else:
            raise EvaluationError(f"Unknown theme '{key}'. Allowed: {', '.join(THEME_ORDER)}.")
    return [t for t in THEME_ORDER if t in out]


def validate_examples(examples: Any, *, label_source: str = "custom") -> list[dict[str, Any]]:
    """Validate and normalise human-labelled examples. Raises EvaluationError."""
    if not isinstance(examples, list) or not examples:
        raise EvaluationError("Provide a non-empty JSON array of human-labelled examples.")
    if len(examples) > MAX_EVAL_EXAMPLES:
        raise EvaluationError(f"At most {MAX_EVAL_EXAMPLES} examples can be evaluated per run.")
    out: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for idx, raw in enumerate(examples, 1):
        label = f"example #{idx}"
        if not isinstance(raw, dict):
            raise EvaluationError(f"{label} must be an object.")
        ex_id = str(raw.get("id") or f"X{idx:02d}").strip()[:40]
        if ex_id in seen_ids:
            raise EvaluationError(f"Duplicate example id '{ex_id}'.")
        seen_ids.add(ex_id)
        text = clean_text(str(raw.get("text") or ""))
        if len(text) < 8:
            raise EvaluationError(f"{ex_id}: text is too short (minimum 8 characters).")
        if len(text) > MAX_EVAL_TEXT_CHARS:
            raise EvaluationError(f"{ex_id}: text is too long (limit {MAX_EVAL_TEXT_CHARS} characters).")
        gold = raw.get("human_labels") if isinstance(raw.get("human_labels"), dict) else raw.get("gold")
        if not isinstance(gold, dict):
            raise EvaluationError(f"{ex_id}: human_labels object is required (timing_category, evidence_type, themes).")
        timing = str(gold.get("timing_category") or "").strip()
        if timing not in TIMING_CATEGORIES:
            raise EvaluationError(f"{ex_id}: timing_category must be one of {', '.join(TIMING_ORDER)}.")
        etype = str(gold.get("evidence_type") or "").strip()
        if etype not in EVIDENCE_TYPES:
            raise EvaluationError(f"{ex_id}: evidence_type must be one of {', '.join(EVIDENCE_TYPES)}.")
        themes = _clean_themes(gold.get("themes"))
        difficulty = str(gold.get("difficulty") or raw.get("difficulty") or "clear").strip().lower()
        if difficulty not in DIFFICULTIES:
            difficulty = "clear"
        source = raw.get("source") if isinstance(raw.get("source"), dict) else {}
        out.append({
            "id": ex_id,
            "text": text,
            "source": {
                "source_key": str(source.get("source_key") or raw.get("source_key") or "")[:40],
                "url": str(source.get("url") or raw.get("url") or "")[:2048],
                "platform": str(source.get("platform") or raw.get("platform") or "")[:120],
                "title": str(source.get("title") or raw.get("title") or "")[:200],
                "source_type": str(source.get("source_type") or raw.get("source_type") or "")[:60],
                "published_date": str(source.get("published_date") or "")[:40],
            },
            "external_id": str(raw.get("external_id") or "")[:120],
            "human_labels": {
                "timing_category": timing,
                "timing_rationale": str(gold.get("timing_rationale") or "")[:600],
                "evidence_type": etype,
                "evidence_type_rationale": str(gold.get("evidence_type_rationale") or "")[:600],
                "themes": themes,
                "theme_rationale": str(gold.get("theme_rationale") or "")[:600],
                "difficulty": difficulty,
                "notes": str(gold.get("notes") or "")[:600],
            },
        })
    return out


# ---------------------------------------------------------------------------
# Engine run in an isolated in-memory database
# ---------------------------------------------------------------------------

def run_engine_isolated(examples: list[dict[str, Any]], *, use_llm: bool = False) -> dict[str, dict[str, Any]]:
    """Run the engine on each example inside an isolated in-memory SQLite database."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    db.init_db(conn)
    results: dict[str, dict[str, Any]] = {}
    try:
        for ex in examples:
            src_meta = ex.get("source") or {}
            url = src_meta.get("url") or f"https://benchmark.invalid/{ex['id']}"
            try:
                source = db.upsert_source(conn, {
                    "url": url,
                    "platform": src_meta.get("platform") or "",
                    "title": src_meta.get("title") or "",
                    "published_date": src_meta.get("published_date") or "",
                    "source_type": src_meta.get("source_type") or "manual",
                    "notes": "Held-out evaluation example (isolated in-memory database; never added to the main corpus).",
                    "public_source": True,
                })
                context = {
                    "source_type": source.get("source_type", ""),
                    "platform": source.get("platform", ""),
                    "evidence_type_hint": None,
                }
                analysis = ingestion.analyze_evidence(ex["text"], context, use_llm=use_llm)
                analysis["_excerpt"] = clean_text(ex["text"])
                item = ingestion.build_evidence_item(
                    analysis,
                    source_id=source["id"],
                    url=url,
                    external_id=ex.get("external_id") or ex["id"],
                    discussion_id=f"eval-{ex['id']}",
                    author_key_value="",
                    independent_experience=True,
                )
                row, _ = db.insert_evidence(conn, item, dedupe=False)
                results[ex["id"]] = {
                    "ok": True,
                    "prediction": {
                        "timing_category": row["timing_category"],
                        "timing_evidence": row["timing_evidence"],
                        "timing_days_min": row["timing_days_min"],
                        "timing_days_max": row["timing_days_max"],
                        "timing_basis": row["timing_basis"],
                        "timing_confidence": row["timing_confidence"],
                        "unsettled": bool(row["unsettled"]),
                        "evidence_type": row["evidence_type"],
                        "evidence_type_basis": row["evidence_type_basis"],
                        "themes": list(row["themes"]),
                        "theme_evidence": dict(row["theme_evidence"]),
                        "role": row["role"],
                        "segment": row["segment"],
                        "explicit_reason": row["explicit_reason"],
                        "workaround": row["workaround"],
                        "actual_behaviour": row["actual_behaviour"],
                        "confidence": row["confidence"],
                        "engine_mode": row["engine_mode"],
                        "llm_meta": analysis.get("llm_meta"),
                        "ai_summary": row["ai_summary"],
                    },
                }
            except Exception as exc:  # engine error: recorded as an error, never hidden
                results[ex["id"]] = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
    finally:
        conn.close()
    return results


# ---------------------------------------------------------------------------
# Comparison & metrics
# ---------------------------------------------------------------------------

def compare_prediction(gold: dict[str, Any], pred: dict[str, Any] | None, error: str = "") -> dict[str, Any]:
    """Compare one prediction with the human labels. Pure function (easy to test)."""
    if pred is None:
        return {
            "outcome": "error",
            "error": error or "engine error",
            "timing_match": False,
            "evidence_type_match": False,
            "themes_match": False,
            "theme_overlap": "none",
            "theme_jaccard": 0.0,
            "false_positive_themes": [],
            "missed_themes": [],
            "issues": ["error"],
        }
    gold_themes = set(gold.get("themes") or [])
    pred_themes = set(pred.get("themes") or [])
    timing_match = gold.get("timing_category") == pred.get("timing_category")
    evidence_match = gold.get("evidence_type") == pred.get("evidence_type")
    if gold_themes == pred_themes:
        overlap = "exact"
    elif gold_themes & pred_themes:
        overlap = "partial"
    elif not gold_themes and not pred_themes:
        overlap = "exact"
    else:
        overlap = "disjoint"
    union = gold_themes | pred_themes
    jaccard = 1.0 if not union else round(len(gold_themes & pred_themes) / len(union), 4)
    false_positives = sorted(pred_themes - gold_themes, key=THEME_ORDER.index)
    missed = sorted(gold_themes - pred_themes, key=THEME_ORDER.index)
    themes_match = overlap == "exact"
    issues: list[str] = []
    if not timing_match:
        issues.append("timing_category")
    if not evidence_match:
        issues.append("evidence_type")
    if not themes_match:
        issues.append("themes")
    if not timing_match:
        outcome = "disagreement"
    elif issues:
        outcome = "partial"
    else:
        outcome = "agreement"
    return {
        "outcome": outcome,
        "error": "",
        "timing_match": timing_match,
        "evidence_type_match": evidence_match,
        "themes_match": themes_match,
        "theme_overlap": overlap,
        "theme_jaccard": jaccard,
        "false_positive_themes": false_positives,
        "missed_themes": missed,
        "issues": issues,
    }


def wilson_interval(correct: int, total: int, z: float = 1.96) -> dict[str, Any]:
    """Wilson score 95% interval for a proportion (reported to show small-n uncertainty)."""
    if total <= 0:
        return {"low_pct": None, "high_pct": None, "note": "No examples."}
    p = correct / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    margin = (z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total)) / denom
    return {
        "low_pct": round(max(0.0, centre - margin) * 100, 1),
        "high_pct": round(min(1.0, centre + margin) * 100, 1),
        "note": "Wilson 95% interval; with a small convenience sample it is wide and does not remove sampling bias.",
    }


def _metric(correct: int, total: int, *, ci: bool = False) -> dict[str, Any]:
    out: dict[str, Any] = {"correct": correct, "n": total, "pct": pct(correct, total)}
    if ci:
        out["ci95"] = wilson_interval(correct, total)
    return out


def _breakdown(records: list[dict[str, Any]], key_fn) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = {}
    for rec in records:
        groups.setdefault(key_fn(rec), []).append(rec)
    out = []
    for key, items in groups.items():
        n = len(items)
        out.append({
            "key": key,
            "label": items[0].get("_group_label", key),
            "n": n,
            "timing": _metric(sum(1 for r in items if r["timing_match"]), n),
            "evidence_type": _metric(sum(1 for r in items if r["evidence_type_match"]), n),
            "themes_exact": _metric(sum(1 for r in items if r["themes_match"]), n),
            "outcomes": {o: sum(1 for r in items if r["outcome"] == o) for o in OUTCOME_ORDER},
            "example_ids": [r["id"] for r in items],
        })
    return out


def _confusion_matrix(records: list[dict[str, Any]]) -> dict[str, Any]:
    matrix = {g: {p: 0 for p in TIMING_ORDER} for g in TIMING_ORDER}
    for rec in records:
        g = rec["gold"]["timing_category"]
        p = rec["engine"].get("timing_category") if rec["engine"] else "__error__"
        if g in matrix and p in matrix[g]:
            matrix[g][p] += 1
    row_totals = {g: sum(matrix[g].values()) for g in TIMING_ORDER}
    col_totals = {p: sum(matrix[g][p] for g in TIMING_ORDER) for p in TIMING_ORDER}
    return {
        "labels": list(TIMING_ORDER),
        "label_names": {k: TIMING_CATEGORIES[k]["short"] for k in TIMING_ORDER},
        "rows_gold": matrix,
        "row_totals": row_totals,
        "col_totals": col_totals,
        "correct": sum(matrix[k][k] for k in TIMING_ORDER),
        "note": "Rows are human labels; columns are engine predictions. Off-diagonal cells are the errors listed in the examples table.",
    }


def _theme_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    per_theme: dict[str, dict[str, int]] = {
        t: {"gold": 0, "predicted": 0, "tp": 0, "fp": 0, "fn": 0} for t in THEME_ORDER
    }
    for rec in records:
        gold = set(rec["gold"]["themes"])
        pred = set((rec["engine"] or {}).get("themes") or [])
        for t in gold:
            per_theme[t]["gold"] += 1
        for t in pred:
            per_theme[t]["predicted"] += 1
        for t in gold & pred:
            per_theme[t]["tp"] += 1
        for t in pred - gold:
            per_theme[t]["fp"] += 1
        for t in gold - pred:
            per_theme[t]["fn"] += 1
    tp = sum(v["tp"] for v in per_theme.values())
    fp = sum(v["fp"] for v in per_theme.values())
    fn = sum(v["fn"] for v in per_theme.values())
    precision = tp / (tp + fp) if (tp + fp) else None
    recall = tp / (tp + fn) if (tp + fn) else None
    f1 = (2 * precision * recall / (precision + recall)) if precision and recall else None
    rows = []
    for t in THEME_ORDER:
        v = per_theme[t]
        if not (v["gold"] or v["predicted"]):
            continue
        rows.append({
            "theme": t,
            "label": THEMES[t]["label"],
            **v,
            "precision_pct": None if (v["tp"] + v["fp"]) == 0 else pct(v["tp"], v["tp"] + v["fp"]),
            "recall_pct": None if (v["tp"] + v["fn"]) == 0 else pct(v["tp"], v["tp"] + v["fn"]),
        })
    return {
        "micro": {
            "tp": tp, "fp": fp, "fn": fn,
            "precision_pct": None if precision is None else round(precision * 100, 1),
            "recall_pct": None if recall is None else round(recall * 100, 1),
            "f1_pct": None if f1 is None else round(f1 * 100, 1),
            "n_theme_labels": tp + fn,
            "note": "Micro-averaged over (example, theme) pairs. Empty theme sets count as correct when the engine also predicts none.",
        },
        "per_theme": rows,
        "exact_set_matches": sum(1 for r in records if r["themes_match"]),
        "macro_jaccard_pct": round(
            100 * sum(r["theme_jaccard"] for r in records) / len(records), 1
        ) if records else 0.0,
    }


# ---------------------------------------------------------------------------
# Corrected examples & instruction improvements
# ---------------------------------------------------------------------------

INSTRUCTION_LIBRARY: list[dict[str, Any]] = [
    {
        "id": "II-01",
        "rule": "Only assign settlement timing when the duration refers to money moving between people or out of the product. Entry limits, recording time, reminder/email cadence, subscription allowances, splitting frequency and feature-request cadences ('recurring rent every month') are decoys and must stay unclear.",
        "reason": "Adversarial reviews and comments often contain a duration next to words like 'settlements', 'monthly' or 'a week' that describe something other than settlement.",
        "benchmark_examples": ["B14", "B15", "B17", "B18", "B19", "B20"],
    },
    {
        "id": "II-02",
        "rule": "If a duration range crosses the seven-day boundary, or an open-ended lower bound is seven days or less, label timing unclear. Never pick the nearer end of a range.",
        "reason": "'at least 5 days up to weeks' and 'wait for a week or x weeks' cannot be placed on one side of seven days.",
        "benchmark_examples": ["B16", "B22"],
    },
    {
        "id": "II-03",
        "rule": "Classify payout, withdrawal, refund and frozen-account delays by the stated delay itself, and describe them as payout or product delays. Never phrase them as a debtor paying late.",
        "reason": "Several after-seven-day examples are delays in getting one's own money out of an app, not late repayment by a friend.",
        "benchmark_examples": ["B03", "B04", "B05", "B06", "B08"],
    },
    {
        "id": "II-04",
        "rule": "Treat elapsed-time and expected-duration phrasing as durations: 'it's been a week', 'it'll take me three weeks', 'frozen for over a week'. Quote the verbatim span as timing evidence.",
        "reason": "These phrasings state a real duration even though they lack 'within' or 'after'.",
        "benchmark_examples": ["B04", "B06", "B08"],
    },
    {
        "id": "II-05",
        "rule": "A reconciliation verb (tally, compare, Venmo, settle, square up) tied to 'at the end of the month' or 'monthly' is periodic timing, not unclear. 'Every week/every month' alone is only periodic when it describes a settlement rhythm.",
        "reason": "Monthly netting is a deliberate rhythm; the same words in a feature request or an unrelated activity are not.",
        "benchmark_examples": ["B10", "B11", "B12", "B13", "B18"],
    },
    {
        "id": "II-06",
        "rule": "Evidence type depends on the channel and the speaker's stance: a first-person experience event is first_hand_experience; forum suggestions with no personal event are advice; app-store reviews with no experience event (complaints, feature requests, warnings) are opinion; third-person observations are commenter_experience.",
        "reason": "App-store reviews and forum comments use different conventions; mixing them makes the evidence type inconsistent.",
        "benchmark_examples": ["B01", "B13", "B16", "B18", "B19", "B22"],
    },
    {
        "id": "II-07",
        "rule": "Only assign a behavioural theme when the text explicitly reports that problem. Short tactics or neutral descriptions with no complaint get no theme; do not infer a problem from a payment method or a frequency.",
        "reason": "Theme precision matters more than coverage: false positives inflate support counts for opportunities.",
        "benchmark_examples": ["B01", "B02", "B15", "B19"],
    },
    {
        "id": "II-08",
        "rule": "Do not infer unwillingness, irresponsibility or dishonesty from a delayed or missing payment. Cash-flow statements are timing mismatches; 'freeload' or 'scam' language is the author's trust framing, quoted as such.",
        "reason": "The brief forbids treating delayed repayment as unwillingness to pay.",
        "benchmark_examples": ["B07", "B20", "B22"],
    },
    {
        "id": "II-09",
        "rule": "Every timing phrase, theme cue and behaviour quote must be verbatim text from the submitted excerpt. Never rewrite, paraphrase or supply a quote that is not present.",
        "reason": "Validation rejects non-verbatim evidence; silent paraphrasing breaks traceability.",
        "benchmark_examples": [],
    },
    {
        "id": "II-10",
        "rule": "When settlement context is ambiguous or absent, leave timing unclear and record the basis ('no timing signal', 'open / unsettled without duration', 'vague delay without duration') instead of guessing.",
        "reason": "Unclear is an honest label and keeps timing counts from being inflated.",
        "benchmark_examples": ["B21", "B22"],
    },
]


def _suggested_fix(rec: dict[str, Any]) -> str:
    issues = rec.get("issues") or []
    bits = []
    if "timing_category" in issues:
        bits.append(
            "Timing: gold is "
            f"'{rec['gold']['timing_category']}' but the engine said '{rec['engine'].get('timing_category')}' "
            f"(engine basis: {rec['engine'].get('timing_basis') or 'n/a'}). "
            + (rec["gold"].get("timing_rationale") or "")
        )
    if "evidence_type" in issues:
        bits.append(
            "Evidence type: gold is "
            f"'{rec['gold']['evidence_type']}' but the engine said '{rec['engine'].get('evidence_type')}' "
            f"(engine basis: {rec['engine'].get('evidence_type_basis') or 'n/a'}). "
            + (rec["gold"].get("evidence_type_rationale") or "")
        )
    if "themes" in issues:
        fp = ", ".join(rec.get("false_positive_themes") or []) or "none"
        miss = ", ".join(rec.get("missed_themes") or []) or "none"
        bits.append(
            f"Themes: missed [{miss}], falsely added [{fp}]. " + (rec["gold"].get("theme_rationale") or "")
        )
    return " ".join(b.strip() for b in bits if b.strip())


def build_corrected_examples(records: list[dict[str, Any]], limit: int = 5) -> list[dict[str, Any]]:
    """Turn the most instructive mismatches (or errors) into correction cards."""
    order = {"error": 0, "disagreement": 1, "partial": 2}
    candidates = [r for r in records if r["outcome"] != "agreement"]
    candidates.sort(key=lambda r: (order.get(r["outcome"], 3), r["id"]))
    out = []
    for rec in candidates[:limit]:
        eng = rec["engine"] or {}
        out.append({
            "id": rec["id"],
            "outcome": rec["outcome"],
            "difficulty": rec["difficulty"],
            "text": rec["text"],
            "source": rec["source"],
            "gold": {
                "timing_category": rec["gold"]["timing_category"],
                "evidence_type": rec["gold"]["evidence_type"],
                "themes": list(rec["gold"]["themes"]),
                "timing_rationale": rec["gold"].get("timing_rationale", ""),
                "evidence_type_rationale": rec["gold"].get("evidence_type_rationale", ""),
                "theme_rationale": rec["gold"].get("theme_rationale", ""),
            },
            "engine": {
                "timing_category": eng.get("timing_category"),
                "timing_evidence": eng.get("timing_evidence", ""),
                "timing_basis": eng.get("timing_basis", ""),
                "evidence_type": eng.get("evidence_type"),
                "evidence_type_basis": eng.get("evidence_type_basis", ""),
                "themes": list(eng.get("themes") or []),
                "theme_evidence": eng.get("theme_evidence") or {},
                "error": rec.get("error", ""),
            },
            "what_went_wrong": {
                "issues": rec["issues"],
                "false_positive_themes": rec["false_positive_themes"],
                "missed_themes": rec["missed_themes"],
            },
            "correction": {
                "timing_category": rec["gold"]["timing_category"],
                "evidence_type": rec["gold"]["evidence_type"],
                "themes": list(rec["gold"]["themes"]),
                "note": "Human label is final. The engine output is kept for comparison only; in the app, Mode 5 edits the final label and preserves the automatic analysis in auto_json.",
            },
            "suggested_instruction": _suggested_fix(rec),
        })
    return out


# ---------------------------------------------------------------------------
# Main evaluation entry point
# ---------------------------------------------------------------------------

def build_evaluation(
    conn,
    examples: list[dict[str, Any]] | None = None,
    *,
    benchmark: dict[str, Any] | None = None,
    use_llm: bool = False,
    persist: bool = True,
    label_source: str | None = None,
    labeler: str | None = None,
) -> dict[str, Any]:
    """Evaluate the engine on a labelled set and (by default) persist the run."""
    meta: dict[str, Any] = {}
    if benchmark is not None:
        examples = benchmark.get("examples")
        meta = dict(benchmark.get("metadata") or {})
        default_source = "benchmark"
    else:
        default_source = "custom"
    exs = validate_examples(examples, label_source=label_source or default_source)
    source_label = label_source or meta.get("label_source") or default_source

    runs = run_engine_isolated(exs, use_llm=use_llm)
    records: list[dict[str, Any]] = []
    for ex in exs:
        res = runs[ex["id"]]
        pred = res["prediction"] if res.get("ok") else None
        cmp = compare_prediction(ex["human_labels"], pred, res.get("error", ""))
        eng = None
        if pred is not None:
            eng = {
                "timing_category": pred["timing_category"],
                "timing_evidence": pred["timing_evidence"],
                "timing_days_min": pred["timing_days_min"],
                "timing_days_max": pred["timing_days_max"],
                "timing_basis": pred["timing_basis"],
                "timing_confidence": pred["timing_confidence"],
                "unsettled": pred["unsettled"],
                "evidence_type": pred["evidence_type"],
                "evidence_type_basis": pred["evidence_type_basis"],
                "themes": pred["themes"],
                "theme_evidence": pred["theme_evidence"],
                "role": pred["role"],
                "segment": pred["segment"],
                "explicit_reason": pred["explicit_reason"],
                "workaround": pred["workaround"],
                "actual_behaviour": pred["actual_behaviour"],
                "confidence": pred["confidence"],
                "engine_mode": pred["engine_mode"],
                "ai_summary": pred["ai_summary"],
            }
        records.append({
            "id": ex["id"],
            "text": ex["text"],
            "source": ex["source"],
            "difficulty": ex["human_labels"]["difficulty"],
            "gold": {
                "timing_category": ex["human_labels"]["timing_category"],
                "evidence_type": ex["human_labels"]["evidence_type"],
                "themes": list(ex["human_labels"]["themes"]),
                "timing_rationale": ex["human_labels"]["timing_rationale"],
                "evidence_type_rationale": ex["human_labels"]["evidence_type_rationale"],
                "theme_rationale": ex["human_labels"]["theme_rationale"],
                "notes": ex["human_labels"]["notes"],
            },
            "engine": eng,
            "error": res.get("error", ""),
            **cmp,
        })

    n = len(records)
    timing_correct = sum(1 for r in records if r["timing_match"])
    evidence_correct = sum(1 for r in records if r["evidence_type_match"])
    themes_correct = sum(1 for r in records if r["themes_match"])
    outcome_counts = {o: sum(1 for r in records if r["outcome"] == o) for o in OUTCOME_ORDER}
    llm_used = sum(1 for r in records if (r["engine"] or {}).get("engine_mode") == "llm")

    metrics = {
        "n_examples": n,
        "timing_accuracy": _metric(timing_correct, n, ci=True),
        "evidence_type_accuracy": _metric(evidence_correct, n, ci=True),
        "themes_exact_set_accuracy": _metric(themes_correct, n, ci=True),
        "all_three_fields_exact": _metric(outcome_counts["agreement"], n),
        "timing_macro_miss": n - timing_correct,
        "theme_overlap_counts": {
            k: sum(1 for r in records if r["theme_overlap"] == k)
            for k in ("exact", "partial", "disjoint", "none")
        },
        "outcome_counts": outcome_counts,
        "outcome_pct": {k: pct(v, n) for k, v in outcome_counts.items()},
        "wrong_but_quote_is_in_text": {
            "note": "Timing disagreements whose engine timing_evidence still appears verbatim in the excerpt "
                    "(the span is real, but it is not a settlement duration or was interpreted incorrectly).",
            "count": sum(
                1 for r in records
                if not r["timing_match"] and r["engine"] and r["engine"].get("timing_evidence")
                and r["engine"]["timing_evidence"].lower() in r["text"].lower()
            ),
        },
    }

    by_difficulty = _breakdown(records, lambda r: r["difficulty"])
    order_d = {d: i for i, d in enumerate(DIFFICULTIES)}
    by_difficulty.sort(key=lambda g: order_d.get(g["key"], 9))
    by_evidence = _breakdown(
        records,
        lambda r: r["gold"]["evidence_type"],
    )
    for group in by_evidence:
        group["label"] = EVIDENCE_TYPES.get(group["key"], group["key"])

    corrected = build_corrected_examples(records, limit=5)
    triggered = {
        "timing_category": sum(1 for r in records if "timing_category" in r["issues"]),
        "evidence_type": sum(1 for r in records if "evidence_type" in r["issues"]),
        "themes": sum(1 for r in records if "themes" in r["issues"]),
        "engine_errors": outcome_counts["error"],
    }

    errors = [
        {
            "id": r["id"],
            "error": r["error"],
            "text": r["text"][:300],
        }
        for r in records if r["outcome"] == "error"
    ]

    payload: dict[str, Any] = {
        "evaluated_at": utc_now(),
        "engine_mode": "heuristic+llm_optional" if use_llm else "deterministic_heuristic",
        "use_llm": bool(use_llm),
        "llm_predicted_items": llm_used,
        "label_source": source_label,
        "labeler": labeler or meta.get("labeler") or "Study author (single labeler)",
        "benchmark": {
            "title": meta.get("title") or "User-supplied labelled examples",
            "version": meta.get("version") or "",
            "description": meta.get("description") or "",
            "timing_definition": meta.get("timing_definition") or "",
            "label_notes": meta.get("label_notes") or [],
            "counts": meta.get("counts") or {},
            "is_bundled_benchmark": benchmark is not None,
        },
        "metrics": metrics,
        "timing_confusion_matrix": _confusion_matrix(records),
        "theme_metrics": _theme_metrics(records),
        "by_difficulty": by_difficulty,
        "by_evidence_type": by_evidence,
        "agreements": [r["id"] for r in records if r["outcome"] == "agreement"],
        "partials": [r["id"] for r in records if r["outcome"] == "partial"],
        "disagreements": [r["id"] for r in records if r["outcome"] == "disagreement"],
        "errors": errors,
        "corrected_examples": corrected,
        "corrected_examples_note": (
            "Each card shows where the engine differed from the human label and what the corrected label is. "
            "The benchmark is small and was inspected during rule development, so use these as regression "
            "examples and prompt guidance rather than as proof of general accuracy."
            if corrected else
            "The deterministic engine currently matches every bundled label on all three fields. "
            "No corrections are outstanding; the adversarial examples below remain the regression set for "
            "the rules that were hardest to get right, and a fresh unseen sample is needed for an unbiased score."
        ),
        "instruction_improvements": [
            {
                **item,
                "triggered": bool(
                    (item["id"] == "II-01" and triggered["timing_category"] > 0)
                    or (item["id"] == "II-04" and triggered["timing_category"] > 0)
                    or (item["id"] == "II-05" and triggered["timing_category"] > 0)
                    or (item["id"] == "II-06" and triggered["evidence_type"] > 0)
                    or (item["id"] == "II-07" and triggered["themes"] > 0)
                    or (item["id"] == "II-10" and triggered["timing_category"] > 0)
                ),
                "status": "keep as instruction (guardrail for LLM prompts and future rule revisions)",
            }
            for item in INSTRUCTION_LIBRARY
        ],
        "instruction_trigger_counts": triggered,
        "caveats": [
            "The bundled benchmark has 22 examples labelled by a single labeler; no inter-annotator agreement was measured.",
            "Examples are a self-selected public convenience sample (Hacker News, app-store reviews), not a representative sample of users or expenses.",
            "The benchmark was inspected during deterministic-rule development. Post-revision agreement is a development result (an upper bound), not a pristine test score.",
            "Accuracy here measures agreement with stated labels for what the text says; it does not validate that settlement timing causes any outcome.",
            "Labels describe the excerpt only; missing context from the original thread or review is not available.",
        ],
        "records": records,
    }

    if persist and conn is not None:
        eval_id = db.save_evaluation(conn, payload, payload["engine_mode"], source_label)
        payload["evaluation_id"] = eval_id
    return payload


def evaluate_benchmark(conn, *, use_llm: bool = False, persist: bool = True, path: str | Path | None = None) -> dict[str, Any]:
    """Run the bundled held-out benchmark and persist the run (unless persist=False)."""
    bench = load_benchmark(path)
    return build_evaluation(conn, benchmark=bench, use_llm=use_llm, persist=persist)


def evaluate_custom(conn, examples: Any, *, use_llm: bool = False, persist: bool = True,
                    label_source: str = "custom", labeler: str = "") -> dict[str, Any]:
    """Validate and evaluate user-supplied labelled examples."""
    exs = validate_examples(examples, label_source=label_source or "custom")
    return build_evaluation(
        conn, examples=exs, use_llm=use_llm, persist=persist,
        label_source=label_source or "custom", labeler=labeler or None,
    )


def _split_themes_cell(value: str) -> list[str]:
    """Split a themes cell on commas, semicolons or line breaks."""
    if not value:
        return []
    return [part.strip() for part in re.split(r"[,;\n]+", value) if part.strip()]


def examples_from_spreadsheet(filename: str, data: bytes) -> dict[str, Any]:
    """Map an uploaded .xlsx/.csv file onto labelled evaluation examples.

    Required columns: ``text``, ``timing_category``, ``evidence_type``. Optional:
    ``id``, ``themes`` (comma/semicolon separated), rationales, ``difficulty``,
    ``notes``, ``url``/``source_url``, ``platform``, ``title``, ``source_type``,
    ``source_key``, ``published_date`` and ``external_id``. Invalid rows are
    collected in ``row_errors`` instead of failing the whole file.
    """
    parsed = spreadsheet.parse_upload(filename, data)
    table = spreadsheet.table_records(parsed["rows"], spreadsheet.EVALUATION_ALIASES)
    fields = set(table["fields"])
    required = ("text", "timing_category", "evidence_type")
    missing = [name for name in required if name not in fields]
    if missing:
        raise EvaluationError(
            "The spreadsheet is missing required column(s): " + ", ".join(missing) + ". "
            "Download the template to see the expected headers."
        )
    records = table["records"]
    if not records:
        raise EvaluationError("The spreadsheet has a header row but no data rows.")
    if len(records) > MAX_EVAL_EXAMPLES:
        raise EvaluationError(
            f"The spreadsheet has {len(records)} data rows; at most {MAX_EVAL_EXAMPLES} examples can be evaluated per run. Split it into smaller files."
        )

    examples: list[dict[str, Any]] = []
    row_by_id: dict[str, int] = {}
    row_errors: list[dict[str, Any]] = []
    explicit_ids = {
        str(rec["data"].get("id") or "").strip()[:40]
        for rec in records if str(rec["data"].get("id") or "").strip()
    }
    seen_ids: set[str] = set()
    blank_counter = 0
    for record in records:
        row_num = record["row"]
        cells = record["data"]
        raw_id = str(cells.get("id") or "").strip()[:40]
        if raw_id:
            if raw_id in seen_ids:
                row_errors.append({"row": row_num, "error": f"Duplicate example id '{raw_id}'."})
                continue
            ex_id = raw_id
        else:
            while True:
                blank_counter += 1
                candidate = f"X{blank_counter:02d}"
                if candidate not in explicit_ids and candidate not in seen_ids:
                    ex_id = candidate
                    break
        seen_ids.add(ex_id)
        themes = _split_themes_cell(cells.get("themes", ""))
        raw_example = {
            "id": ex_id,
            "text": cells.get("text", ""),
            "external_id": cells.get("external_id", ""),
            "source": {
                "url": cells.get("url", ""),
                "platform": cells.get("platform", ""),
                "title": cells.get("title", ""),
                "source_type": cells.get("source_type", ""),
                "source_key": cells.get("source_key", ""),
                "published_date": cells.get("published_date", ""),
            },
            "gold": {
                "timing_category": cells.get("timing_category", ""),
                "evidence_type": cells.get("evidence_type", ""),
                "themes": themes,
                "timing_rationale": cells.get("timing_rationale", ""),
                "evidence_type_rationale": cells.get("evidence_type_rationale", ""),
                "theme_rationale": cells.get("theme_rationale", ""),
                "difficulty": cells.get("difficulty", ""),
                "notes": cells.get("notes", ""),
            },
        }
        try:
            valid = validate_examples([raw_example], label_source="custom")
        except EvaluationError as exc:
            row_errors.append({"row": row_num, "error": str(exc)})
            continue
        examples.append(valid[0])
        row_by_id[ex_id] = row_num

    row_errors.sort(key=lambda item: item["row"])
    metadata = {
        "filename": parsed["filename"],
        "format": parsed["format"],
        "sheet": parsed["sheet"],
        "total_rows": len(records),
        "valid_rows": len(examples),
        "invalid_rows": len(row_errors),
        "row_errors": row_errors,
        "columns": {"recognized": table["fields"], "ignored": table["ignored_columns"]},
        "blank_rows_skipped": table["blank_rows"],
    }
    return {"examples": examples, "row_by_id": row_by_id, "row_errors": row_errors, "metadata": metadata}


def evaluate_custom_spreadsheet(conn, filename: str, data: bytes, *, use_llm: bool = False,
                                persist: bool = True, label_source: str = "custom",
                                labeler: str = "") -> dict[str, Any]:
    """Evaluate the valid rows of an uploaded .xlsx/.csv labelled-example file."""
    prepared = examples_from_spreadsheet(filename, data)
    examples = prepared["examples"]
    if not examples:
        details = "; ".join(
            f"Row {item['row']}: {item['error']}" for item in prepared["row_errors"][:3]
        )
        raise EvaluationError(
            "No valid labelled rows were found in the spreadsheet." + (f" {details}" if details else "")
        )
    result = evaluate_custom(
        conn, examples, use_llm=use_llm, persist=persist,
        label_source=label_source or "custom", labeler=labeler or "",
    )
    meta = dict(prepared["metadata"])
    # Map each evaluated example id back to its spreadsheet row for display.
    meta["row_by_id"] = dict(prepared["row_by_id"])
    result["upload"] = meta
    return result


def _hydrate_evaluation_row(row) -> dict[str, Any]:
    if not isinstance(row, dict):
        row = {key: row[key] for key in row.keys()}
    payload = row.get("payload") or {}
    if isinstance(payload, str):
        payload = json_loads(payload, {})
    payload = copy.deepcopy(payload)
    payload["evaluation_id"] = row.get("id")
    payload["saved_at"] = row.get("created_at")
    return payload


def latest_evaluation(conn) -> dict[str, Any] | None:
    """Most recent saved evaluation of any kind (bundled benchmark or custom set)."""
    row = db.get_latest_evaluation(conn)
    if not row:
        return None
    return _hydrate_evaluation_row(row)


def latest_benchmark_evaluation(conn) -> dict[str, Any] | None:
    """Most recent saved run of the bundled benchmark (custom runs are skipped)."""
    rows = conn.execute("SELECT * FROM evaluations ORDER BY id DESC").fetchall()
    for row in rows:
        try:
            payload = _hydrate_evaluation_row(row)
        except Exception:
            continue
        if (payload.get("benchmark") or {}).get("is_bundled_benchmark"):
            return payload
    return None


def summarize_evaluation(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    """Small summary of an evaluation payload, safe to embed in dashboards and lists."""
    if not payload:
        return None
    metrics = payload.get("metrics") or {}
    bench = payload.get("benchmark") or {}
    return {
        "evaluation_id": payload.get("evaluation_id"),
        "evaluated_at": payload.get("evaluated_at", ""),
        "saved_at": payload.get("saved_at", ""),
        "engine_mode": payload.get("engine_mode", ""),
        "use_llm": bool(payload.get("use_llm")),
        "llm_predicted_items": payload.get("llm_predicted_items", 0),
        "label_source": payload.get("label_source", ""),
        "labeler": payload.get("labeler", ""),
        "is_bundled_benchmark": bool(bench.get("is_bundled_benchmark")),
        "benchmark_title": bench.get("title", ""),
        "benchmark_version": bench.get("version", ""),
        "n_examples": metrics.get("n_examples", 0),
        "timing_accuracy": metrics.get("timing_accuracy"),
        "evidence_type_accuracy": metrics.get("evidence_type_accuracy"),
        "themes_exact_set_accuracy": metrics.get("themes_exact_set_accuracy"),
        "all_three_fields_exact": metrics.get("all_three_fields_exact"),
        "outcome_counts": metrics.get("outcome_counts"),
        "outcome_pct": metrics.get("outcome_pct"),
        "corrected_examples": len(payload.get("corrected_examples") or []),
        "errors": len(payload.get("errors") or []),
    }


def list_evaluation_runs(conn, limit: int = 30) -> list[dict[str, Any]]:
    """Recent saved evaluation runs, newest first, as compact summaries."""
    rows = conn.execute("SELECT * FROM evaluations ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
    out: list[dict[str, Any]] = []
    for row in rows:
        try:
            out.append(summarize_evaluation(_hydrate_evaluation_row(row)) or {})
        except Exception:
            continue
    return out
