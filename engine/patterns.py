"""Pattern discovery (Mode 3): theme patterns and settlement-timing outcomes.

All counts are descriptive properties of the loaded corpus. Nothing in this
module extrapolates to a market or claims a causal relationship.
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .config import (
    EVIDENCE_TYPES,
    METHOD_GROUPS,
    METHODS,
    ROLES,
    SEGMENTS,
    SEVEN_DAY_LIMIT,
    THEMES,
    THEME_ORDER,
    THEME_PATTERN_STORIES,
    TIMING_CATEGORIES,
    TIMING_ORDER,
)
from .utils import pct, truncate, unique_in_order, utc_now

SUPPORT_METHOD = {
    "summary": (
        "Support counts distinct discussions by default. Inside one discussion, comments count "
        "individually only when independent_experience is confirmed (distinct first-hand experiences); "
        "otherwise the discussion contributes at most one unit. Multiple comments in one thread are "
        "never treated as independent users by default."
    ),
    "default_unit": "one distinct discussion",
    "confirmed_unit": "each item marked independent_experience=true counts as one unit within its discussion",
    "never_counts_as_independent": "unconfirmed or duplicate comments in the same discussion",
}

POSITIVE_OR_QUALIFYING = re.compile(
    r"\b(?:without any problem|no problem|nothing was left unpaid|works?\s+(?:great|well|fine)|"
    r"worked\s+(?:great|well|fine|surprisingly well)|rarely\s+have\s+to\s+actually\s+settle\s+up|"
    r"no\s+need\s+for\s+(?:a|any)\s+transaction|it\s+evens\s+out|worst\s+case|not\s+always\s+intentional|"
    r"doesn'?t\s+mean\s+it\s+is\s+always\s+a\s+bad\s+idea|even\s+when\s+they\s+have\s+the\s+money|"
    r"the\s+monthly\s+settle\s+day\s+is\s+80%\s+of\s+it)\b",
    re.I,
)

TIMING_BASIS_LABELS = {
    "no_timing_signal": "No settlement timing stated",
    "unsettled_without_duration": "Open / unsettled balance, but no duration stated",
    "vague_delay_without_duration": "Vague delay ('took a long time'), but no duration stated",
    "product_documentation_not_user_timing": "Product documentation (not a user's settlement timing)",
    "range_spans_7_day_threshold": "Stated range crosses the seven-day boundary",
    "open_ended_duration": "Open-ended duration that cannot be placed on one side of seven days",
    "upper_bound_over_7_days": "Only an upper bound above seven days is stated",
}

TIMING_STORY = {
    "fast": {
        "name": "Fast settlement (0–1 day)",
        "interpretation": "Repayment observed the same day or the next day. This is the most direct positive outcome for the seven-day objective.",
    },
    "within_7": {
        "name": "Settlement inside seven days",
        "interpretation": "Repayment observed within 2–7 days. Counts toward the seven-day objective.",
    },
    "after_7": {
        "name": "Settlement beyond seven days",
        "interpretation": "Repayment reported at eight days or later. Reasons are not assumed: the text may point to records, forgetfulness, cash flow, product friction or intentional batching.",
    },
    "periodic": {
        "name": "Periodic settlement by design",
        "interpretation": "A recurring settlement rhythm (for example monthly) is described as intentional. Periodic settlement is not necessarily a failure of intent, but by design it leaves many expenses open beyond seven days.",
    },
    "unclear": {
        "name": "Settlement timing not established",
        "interpretation": "No usable settlement duration is stated, or the timing refers to something else (recording expenses, reminders, product cadence). These items are kept in the corpus for theme analysis and are never forced into a timing category.",
    },
}


# ---------------------------------------------------------------------------
# Counting helpers
# ---------------------------------------------------------------------------

def _discussion_key(item: dict[str, Any]) -> str:
    return item.get("discussion_id") or f"evidence-{item['id']}"


def support_units(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return one representative evidence row per support unit (see SUPPORT_METHOD)."""
    by_disc: dict[str, list[dict[str, Any]]] = {}
    for item in sorted(items, key=lambda x: x["id"]):
        by_disc.setdefault(_discussion_key(item), []).append(item)
    reps: list[dict[str, Any]] = []
    for group in by_disc.values():
        independent = [g for g in group if g.get("independent_experience")]
        reps.extend(independent if independent else [group[0]])
    return reps


def support_summary(items: list[dict[str, Any]]) -> dict[str, Any]:
    reps = support_units(items)
    discussions = {_discussion_key(e) for e in items}
    independent = [e for e in reps if e.get("independent_experience")]
    return {
        "support_units": len(reps),
        "distinct_discussions": len(discussions),
        "confirmed_independent_experiences": len(independent),
        "evidence_items": len(items),
        "first_hand_units": sum(1 for e in reps if e.get("evidence_type") == "first_hand_experience"),
        "unit_evidence_ids": [e["id"] for e in reps],
    }


def _evidence_strength(items: list[dict[str, Any]], summary: dict[str, Any], source_ids: list[str]) -> dict[str, Any]:
    first_hand_units = summary["first_hand_units"]
    sources_n = len(source_ids)
    if first_hand_units >= 6 and sources_n >= 2:
        level, label = "strong", "Strong (descriptive)"
        rationale = f"{first_hand_units} first-hand support units across {sources_n} independent sources."
    elif first_hand_units >= 3 or (first_hand_units >= 2 and sources_n >= 2):
        level, label = "moderate", "Moderate (descriptive)"
        rationale = f"{first_hand_units} first-hand support units across {sources_n} source(s)."
    else:
        level, label = "emerging", "Emerging / thin"
        rationale = f"Only {first_hand_units} first-hand support unit(s) across {sources_n} source(s); treat as a lead, not a conclusion."
    return {
        "level": level,
        "label": label,
        "first_hand_units": first_hand_units,
        "source_count": sources_n,
        "rationale": rationale,
        "note": "Strength is a descriptive rubric over this convenience sample, not a statistical confidence level.",
    }


def _timing_mix(items: list[dict[str, Any]]) -> dict[str, Any]:
    reps = support_units(items)
    unit_counts = Counter(e.get("timing_category", "unclear") for e in reps)
    item_counts = Counter(e.get("timing_category", "unclear") for e in items)
    return {
        "by_units": [
            {"key": key, "label": TIMING_CATEGORIES[key]["short"], "count": unit_counts.get(key, 0)}
            for key in TIMING_ORDER if unit_counts.get(key, 0)
        ],
        "by_evidence": [
            {"key": key, "label": TIMING_CATEGORIES[key]["short"], "count": item_counts.get(key, 0)}
            for key in TIMING_ORDER if item_counts.get(key, 0)
        ],
        "note": "Mix across support units (representatives) unless 'by_evidence' is specified. Context only; not a rate.",
    }


def _count_attr(reps: list[dict[str, Any]], attr: str, labels: dict[str, str], limit: int = 6) -> list[dict[str, Any]]:
    counts = Counter(r.get(attr) or "unknown" for r in reps)
    out = [
        {"key": key, "label": labels.get(key, key), "count": count}
        for key, count in counts.most_common()
        if key != "unknown" and count > 0
    ]
    return out[:limit]


def _method_mentions(items: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    ids: dict[str, list[str]] = {}
    for item in items:
        for method in item.get("methods") or []:
            key = method.get("key")
            if not key:
                continue
            counts[key] += 1
            ids.setdefault(key, []).append(item["id"])
    out = []
    for key, count in counts.most_common(limit):
        label, group, _ = METHODS.get(key, (key, "other", ""))
        out.append({
            "key": key,
            "label": label,
            "group": group,
            "group_label": METHOD_GROUPS.get(group, group),
            "count": count,
            "evidence_ids": ids.get(key, []),
        })
    return out


def _counter_examples(items: list[dict[str, Any]], limit: int = 4) -> list[dict[str, Any]]:
    out = []
    for item in sorted(items, key=lambda x: x["id"]):
        timing = item.get("timing_category")
        why = ""
        if timing in ("fast", "within_7"):
            why = f"Settlement timing is {TIMING_CATEGORIES[timing]['short'].lower()} for this item despite the theme."
        else:
            m = POSITIVE_OR_QUALIFYING.search(item.get("excerpt") or "")
            if m:
                why = f"Qualifying or positive language: “{m.group(0)}”."
        if why:
            out.append({
                "evidence_id": item["id"],
                "source_id": item["source_id"],
                "why": why,
                "excerpt": truncate(item.get("excerpt", ""), 220),
                "timing_category": timing,
            })
        if len(out) >= limit:
            break
    return out


def _quote_list(items: list[dict[str, Any]], limit: int = 8) -> list[dict[str, Any]]:
    out = []
    seen = set()
    for item in sorted(items, key=lambda x: x["id"]):
        for theme in item.get("themes") or []:
            for quote in (item.get("theme_evidence") or {}).get(theme, []) or []:
                key = (theme, quote.lower())
                if key in seen:
                    continue
                seen.add(key)
                out.append({
                    "evidence_id": item["id"],
                    "source_id": item["source_id"],
                    "theme": theme,
                    "quote": quote,
                })
                if len(out) >= limit:
                    return out
    return out


def _source_refs(source_ids: list[str], source_map: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    refs = []
    for sid in source_ids:
        src = source_map.get(sid)
        if src:
            refs.append({"id": sid, "title": src.get("title", ""), "url": src.get("url", ""), "platform": src.get("platform", ""), "source_type": src.get("source_type", "")})
    return refs


# ---------------------------------------------------------------------------
# Pattern builders
# ---------------------------------------------------------------------------

def theme_patterns(evidence: list[dict[str, Any]], source_map: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    patterns: list[dict[str, Any]] = []
    for theme in THEME_ORDER:
        items = [e for e in evidence if theme in (e.get("themes") or [])]
        if not items:
            continue
        summary = support_summary(items)
        reps = support_units(items)
        source_ids = sorted({e["source_id"] for e in items})
        story = THEME_PATTERN_STORIES.get(theme, {})
        methods = _method_mentions(items, limit=6)
        reasons = []
        for item in sorted(items, key=lambda x: x["id"]):
            reason = (item.get("explicit_reason") or "").strip()
            if reason and reason != "Not stated":
                reasons.append({
                    "evidence_id": item["id"],
                    "source_id": item["source_id"],
                    "quote": truncate(reason, 220),
                    "timing_category": item.get("timing_category"),
                    "note": "Verbatim causal clause. It may explain a workaround, a product design choice or an outcome, not necessarily the cause of a delay.",
                })
                if len(reasons) >= 5:
                    break
        patterns.append({
            "id": f"TP-{theme}",
            "theme": theme,
            "label": THEMES[theme]["label"],
            "problem": THEMES[theme]["problem"],
            "story_name": story.get("name", THEMES[theme]["label"]),
            "interpretation": story.get("description", THEMES[theme]["description"]),
            "content_type": "ai_interpretation",
            "content_type_label": "AI interpretation (rule-based synthesis; not a quote or validated causal claim)",
            "support": summary,
            "evidence_strength": _evidence_strength(items, summary, source_ids),
            "timing_mix": _timing_mix(items),
            "top_segments": _count_attr(reps, "segment", SEGMENTS, limit=6),
            "top_roles": _count_attr(reps, "role", ROLES, limit=4),
            "methods_mentioned": methods,
            "theme_evidence_quotes": _quote_list(items, limit=8),
            "explicit_reasons": reasons,
            "workarounds": [
                {
                    "evidence_id": item["id"],
                    "source_id": item["source_id"],
                    "quote": truncate(item.get("workaround", ""), 220),
                }
                for item in sorted(items, key=lambda x: x["id"])
                if (item.get("workaround") or "").strip() not in ("", "Not stated")
            ][:6],
            "counter_examples_or_nuance": _counter_examples(items),
            "unsettled_items": sum(1 for e in items if e.get("unsettled")),
            "vague_delay_items": sum(1 for e in items if e.get("vague_delay")),
            "unanswered_questions": story.get("questions", []),
            "evidence_ids": [e["id"] for e in sorted(items, key=lambda x: x["id"])],
            "source_ids": source_ids,
            "sources": _source_refs(source_ids, source_map),
            "caveats": [
                "Patterns are associations in a self-selected public convenience sample, not population estimates.",
                "A theme describes a reported problem; it does not prove that the theme caused a delayed settlement.",
            ],
        })
    patterns.sort(key=lambda p: (-p["support"]["support_units"], -p["support"]["evidence_items"], THEME_ORDER.index(p["theme"])))
    for idx, pattern in enumerate(patterns, 1):
        pattern["rank"] = idx
    return patterns


def outcome_patterns(evidence: list[dict[str, Any]], source_map: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for key in TIMING_ORDER:
        items = [e for e in evidence if e.get("timing_category") == key]
        summary = support_summary(items)
        reps = support_units(items)
        source_ids = sorted({e["source_id"] for e in items})
        story = TIMING_STORY[key]
        entry: dict[str, Any] = {
            "id": f"OP-{key}",
            "timing_category": key,
            "label": TIMING_CATEGORIES[key]["label"],
            "short": TIMING_CATEGORIES[key]["short"],
            "tone": TIMING_CATEGORIES[key]["tone"],
            "story_name": story["name"],
            "interpretation": story["interpretation"],
            "content_type": "ai_interpretation",
            "content_type_label": "AI interpretation of direct evidence counts",
            "support": summary,
            "share_of_evidence_pct": pct(len(items), len(evidence)),
            "share_of_support_units_pct": pct(summary["support_units"], len(support_units(evidence))),
            "evidence_strength": _evidence_strength(items, summary, source_ids),
            "top_segments": _count_attr(reps, "segment", SEGMENTS, limit=6),
            "methods_mentioned": _method_mentions(items, limit=6),
            "evidence_ids": [e["id"] for e in sorted(items, key=lambda x: x["id"])],
            "source_ids": source_ids,
            "sources": _source_refs(source_ids, source_map),
            "examples": [
                {
                    "evidence_id": e["id"],
                    "source_id": e["source_id"],
                    "excerpt": truncate(e.get("excerpt", ""), 220),
                    "timing_evidence": e.get("timing_evidence", ""),
                    "timing_basis": e.get("timing_basis", ""),
                    "timing_days_min": e.get("timing_days_min"),
                    "timing_days_max": e.get("timing_days_max"),
                    "unsettled": bool(e.get("unsettled")),
                    "evidence_type": e.get("evidence_type"),
                }
                for e in sorted(items, key=lambda x: x["id"])
            ][:6],
        }
        if key == "unclear":
            basis_counts = Counter(e.get("timing_basis") or "no_timing_signal" for e in items)
            entry["basis_breakdown"] = [
                {
                    "basis": basis,
                    "label": TIMING_BASIS_LABELS.get(basis, basis.replace("_", " ")),
                    "count": count,
                }
                for basis, count in basis_counts.most_common()
            ]
        if key == "periodic":
            hint_counts = Counter((e.get("cycle_hint") or e.get("timing_evidence") or "").lower() for e in items)
            entry["cadence_examples"] = [
                {"phrase": phrase, "count": count} for phrase, count in hint_counts.most_common(8) if phrase
            ]
        if key in ("fast", "within_7", "after_7"):
            unsettled = [e for e in items if e.get("unsettled")]
            entry["unsettled_items_within_category"] = len(unsettled)
        if not items:
            entry["empty_note"] = (
                "No evidence in the loaded corpus is classified in this category. This is an evidence gap, "
                "not evidence that the outcome does not occur."
            )
        out.append(entry)
    return out


def timing_distribution(evidence: list[dict[str, Any]]) -> dict[str, Any]:
    reps = support_units(evidence)
    item_counts = Counter(e.get("timing_category", "unclear") for e in evidence)
    unit_counts = Counter(e.get("timing_category", "unclear") for e in reps)
    total_items = len(evidence)
    total_units = len(reps)
    non_unclear_items = total_items - item_counts.get("unclear", 0)
    non_unclear_units = total_units - unit_counts.get("unclear", 0)
    return {
        "total_evidence": total_items,
        "total_support_units": total_units,
        "by_evidence": [
            {
                "key": key,
                "label": TIMING_CATEGORIES[key]["label"],
                "short": TIMING_CATEGORIES[key]["short"],
                "tone": TIMING_CATEGORIES[key]["tone"],
                "count": item_counts.get(key, 0),
                "share_pct": pct(item_counts.get(key, 0), total_items),
            }
            for key in TIMING_ORDER
        ],
        "by_support_units": [
            {
                "key": key,
                "label": TIMING_CATEGORIES[key]["short"],
                "tone": TIMING_CATEGORIES[key]["tone"],
                "count": unit_counts.get(key, 0),
                "share_pct": pct(unit_counts.get(key, 0), total_units),
            }
            for key in TIMING_ORDER
        ],
        "timing_clarity": {
            "evidence_pct": pct(non_unclear_items, total_items),
            "support_units_pct": pct(non_unclear_units, total_units),
            "note": "Share of loaded evidence with any timing category other than 'unclear'. It measures evidence coverage, not market settlement speed.",
        },
        "unsettled_evidence": sum(1 for e in evidence if e.get("unsettled")),
        "vague_delay_evidence": sum(1 for e in evidence if e.get("vague_delay")),
        "note": "Counts describe this convenience sample only and cannot be used as market settlement rates.",
    }


def landscape(evidence: list[dict[str, Any]]) -> dict[str, Any]:
    reps = support_units(evidence)
    methods_flat = _method_mentions(evidence, limit=100)
    by_group: dict[str, list[dict[str, Any]]] = {}
    for m in methods_flat:
        by_group.setdefault(m["group"], []).append(m)
    groups = []
    for key, label in METHOD_GROUPS.items():
        items = sorted(by_group.get(key, []), key=lambda x: (-x["count"], x["label"]))
        groups.append({
            "group": key,
            "label": label,
            "method_count": len(items),
            "mention_count": sum(m["count"] for m in items),
            "methods": items,
        })
    seg_counts = Counter(r.get("segment") or "unknown" for r in reps)
    segments = [
        {"key": key, "label": SEGMENTS.get(key, key), "count": count, "share_pct": pct(count, len(reps))}
        for key, count in seg_counts.most_common()
    ]
    etype_counts = Counter(e.get("evidence_type") or "unknown" for e in evidence)
    evidence_types = [
        {"key": key, "label": EVIDENCE_TYPES.get(key, key), "count": count, "share_pct": pct(count, len(evidence))}
        for key, count in etype_counts.most_common()
    ]
    role_counts = Counter(r.get("role") or "unknown" for r in reps)
    roles = [
        {"key": key, "label": ROLES.get(key, key), "count": count}
        for key, count in role_counts.most_common()
    ]
    return {
        "methods": groups,
        "method_mentions_total": sum(g["mention_count"] for g in groups),
        "segments": segments,
        "evidence_types": evidence_types,
        "roles": roles,
        "note": "Mentions are counted per evidence item; one item can mention several methods. Absence of a method is not evidence of low market use.",
    }


def contradictions_and_nuance(evidence: list[dict[str, Any]], outcomes: list[dict[str, Any]], themes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    periodic = next((o for o in outcomes if o["timing_category"] == "periodic"), None)
    if periodic and periodic["support"]["evidence_items"]:
        out.append({
            "title": "Periodic settlement is often intentional, not a failure",
            "detail": (
                "Some experiences describe a deliberate recurring rhythm (for example a fixed monthly settle day). "
                "That can be a legitimate routine while still leaving expenses open beyond seven days, so it should not be "
                "framed as unwillingness or irresponsibility."
            ),
            "evidence_ids": periodic["evidence_ids"][:6],
        })
    unclear = next((o for o in outcomes if o["timing_category"] == "unclear"), None)
    if unclear and unclear["support"]["evidence_items"]:
        out.append({
            "title": "Most public feedback does not state settlement timing",
            "detail": (
                f"{unclear['support']['evidence_items']} of {len(evidence)} evidence items are classified as timing-unclear. "
                "They are still useful for understanding problems, but they cannot be counted as fast, late or periodic settlements."
            ),
            "evidence_ids": [],
        })
    fast = next((o for o in outcomes if o["timing_category"] == "fast"), None)
    if fast and not fast["support"]["evidence_items"]:
        out.append({
            "title": "No direct 0–1 day settlement examples in the seed corpus",
            "detail": "Fast settlement (same day or next day) is not directly evidenced in the current corpus. Whether it is rare or simply rarely written about is unknown.",
            "evidence_ids": [],
        })
    conv = next((t for t in themes if t["theme"] == "convenience_and_fewer_transfers"), None)
    if conv and conv["support"]["evidence_items"]:
        out.append({
            "title": "The same habit can speed closure or postpone it",
            "detail": (
                "Netting, batching and taking turns reduce transfer effort, and some people describe them as helpful. "
                "They can also be deliberate reasons to settle only monthly or 'when the balance gets big', pushing individual "
                "expenses beyond seven days."
            ),
            "evidence_ids": conv["evidence_ids"][:6],
        })
    if any("product_documentation" in (e.get("evidence_type") or "") for e in evidence):
        out.append({
            "title": "Product documentation and secondary research are kept separate",
            "detail": (
                "Documentation and a secondary UX case study are included for context only. They are never counted as first-hand "
                "user experiences, and product statements about reminders or cadence are not treated as user settlement timing."
            ),
            "evidence_ids": [e["id"] for e in evidence if e.get("evidence_type") in ("product_documentation", "secondary_research")][:8],
        })
    return out


def corpus_overview(evidence: list[dict[str, Any]], sources: list[dict[str, Any]]) -> dict[str, Any]:
    reps = support_units(evidence)
    independent = [e for e in evidence if e.get("independent_experience")]
    return {
        "evidence_total": len(evidence),
        "source_total": len(sources),
        "discussion_total": len({_discussion_key(e) for e in evidence}),
        "support_units_total": len(reps),
        "confirmed_independent_experiences": len(independent),
        "human_validated": sum(1 for e in evidence if e.get("human_validated")),
        "engine_modes": dict(Counter(e.get("engine_mode") or "heuristic" for e in evidence)),
        "unsettled": sum(1 for e in evidence if e.get("unsettled")),
        "vague_delay": sum(1 for e in evidence if e.get("vague_delay")),
    }


def build_patterns(conn) -> dict[str, Any]:
    from . import db

    evidence = db.list_evidence(conn)
    sources = db.list_sources(conn)
    source_map = {s["id"]: s for s in sources}
    themes = theme_patterns(evidence, source_map)
    outcomes = outcome_patterns(evidence, source_map)
    return {
        "generated_at": utc_now(),
        "corpus": corpus_overview(evidence, sources),
        "support_method": SUPPORT_METHOD,
        "theme_patterns": themes,
        "outcome_patterns": outcomes,
        "timing_distribution": timing_distribution(evidence),
        "contradictions_and_nuance": contradictions_and_nuance(evidence, outcomes, themes),
        "landscape": landscape(evidence),
        "caveats": [
            "Every count describes the loaded corpus (a self-selected public convenience sample), not a market or population.",
            "Patterns are associations. Theme support does not prove that a theme caused a delay or that fixing it would accelerate settlement.",
            "Coded themes, roles and segments come from a deterministic cue-based analyzer (or validated LLM refinement); miscoding is possible. Use Mode 5 to inspect and correct.",
            "Timing categories describe what the text states. Most public feedback does not state a settlement duration and is left as unclear.",
            "Reasons are never assumed: a late or missing payment is not treated as unwillingness to pay.",
        ],
    }
