"""Mode 7 — research reporting.

Builds an eight-section research report (plus a source-ledger appendix) as structured
JSON blocks and as shareable Markdown. Every finding carries a content-type label and
traceable evidence IDs, source IDs and URLs:

* ``direct_evidence``          — counts or verbatim quotes traceable to evidence rows;
* ``ai_interpretation``        — rule-based synthesis of that evidence;
* ``unvalidated_hypothesis``   — opportunity statements, analyst judgements, open hypotheses;
* ``method``                   — definitions, scope and method notes.

The report never presents corpus shares as market rates and never claims causation.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from . import db
from .config import (
    APP_NAME,
    APP_TAGLINE,
    EVIDENCE_TYPES,
    METHOD_GROUPS,
    METHODS,
    OBJECTIVE,
    OPPORTUNITY_WEIGHT_LABELS,
    SEGMENTS,
    SOURCE_TYPES,
    THEME_ORDER,
    THEMES,
    TIMING_CATEGORIES,
    TIMING_ORDER,
)
from .evaluation import evaluate_benchmark, latest_benchmark_evaluation
from .llm import provider_status
from .opportunities import build_opportunities
from .patterns import build_patterns, support_units
from .utils import pct, truncate, utc_now

CT_LABELS = {
    "direct_evidence": "Direct evidence",
    "ai_interpretation": "AI interpretation",
    "unvalidated_hypothesis": "Unvalidated hypothesis",
    "method": "Method / definition",
}
CT_LEGEND = [
    {
        "key": "direct_evidence",
        "label": "Direct evidence",
        "description": "Verbatim quotes or counts that can be traced to evidence IDs and public source URLs. Quotes are never edited; counts describe the loaded corpus only.",
    },
    {
        "key": "ai_interpretation",
        "label": "AI interpretation",
        "description": "Rule-based synthesis produced by the engine (theme patterns, timing interpretations, landscape summary). Plausible, inspectable, and not a validated causal claim.",
    },
    {
        "key": "unvalidated_hypothesis",
        "label": "Unvalidated hypothesis",
        "description": "Opportunity statements, analyst-assigned scores, assumptions and proposed experiments. These must be tested with users before being treated as true.",
    },
    {
        "key": "method",
        "label": "Method / definition",
        "description": "How the study and engine operate: scope, category definitions, counting rules, constraints and limitations.",
    },
]

PRE_POST_LOG = [
    {
        "stage": "Initial deterministic rules (before error review; original benchmark labels)",
        "timing": "16/22 (72.7%)",
        "evidence_type": "18/22 (81.8%)",
        "themes_exact": "7/22 (31.8%)",
        "outcomes": "5 agreement / 11 partial / 6 disagreement / 0 errors",
    },
    {
        "stage": "Revised deterministic rules (current; corrected labels, B16 changed advice → opinion)",
        "timing": "22/22 (100.0%)",
        "evidence_type": "22/22 (100.0%)",
        "themes_exact": "22/22 (100.0%)",
        "outcomes": "22 agreement / 0 partial / 0 disagreement / 0 errors",
    },
]


# ---------------------------------------------------------------------------
# Block helpers
# ---------------------------------------------------------------------------

def _para(text: str, ctype: str | None = None) -> dict[str, Any]:
    return {"type": "paragraph", "text": text, "content_type": ctype}


def _bullets(items: list[Any], ctype: str | None = None) -> dict[str, Any]:
    return {"type": "bullets", "items": [i if isinstance(i, dict) else {"text": str(i)} for i in items], "content_type": ctype}


def _table(title: str, columns: list[str], rows: list[list[Any]], note: str = "", ctype: str | None = None) -> dict[str, Any]:
    return {"type": "table", "title": title, "columns": columns, "rows": rows, "note": note, "content_type": ctype}


def _callout(title: str, text: str, tone: str = "info", ctype: str | None = None) -> dict[str, Any]:
    return {"type": "callout", "title": title, "text": text, "tone": tone, "content_type": ctype}


def _cards(cards: list[dict[str, Any]]) -> dict[str, Any]:
    return {"type": "cards", "cards": cards}


def _md_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _join_ids(ids: list[str], limit: int = 8) -> str:
    if not ids:
        return "—"
    if len(ids) <= limit:
        return ", ".join(ids)
    return ", ".join(ids[:limit]) + f" … (+{len(ids) - limit})"


def _source_line(sources: list[dict[str, Any]]) -> str:
    return "; ".join(f"{s['id']} ({s['url']})" for s in sources) if sources else "no source"


def _render_block_md(block: dict[str, Any]) -> str:
    btype = block.get("type")
    out: list[str] = []
    if btype == "paragraph":
        ct = block.get("content_type")
        prefix = f"**[{CT_LABELS.get(ct, ct)}]** " if ct else ""
        out.append(prefix + block.get("text", "") + "\n")
    elif btype == "bullets":
        ct = block.get("content_type")
        if ct:
            out.append(f"*[{CT_LABELS.get(ct, ct)}]*\n")
        for item in block.get("items", []):
            out.append(f"- {item.get('text', '')}")
        out.append("")
    elif btype == "findings":
        for item in block.get("items", []):
            line = f"- **[{item.get('content_type_label', '')}]** {item.get('text', '')}"
            if item.get("evidence_ids") or item.get("sources"):
                refs = []
                if item.get("evidence_ids"):
                    refs.append("evidence: " + ", ".join(item["evidence_ids"]))
                if item.get("sources"):
                    refs.append("sources: " + _source_line(item["sources"]))
                line += " _(" + " | ".join(refs) + ")_"
            out.append(line)
        out.append("")
    elif btype == "table":
        if block.get("title"):
            out.append(f"**{block['title']}**\n")
        cols = block.get("columns", [])
        out.append("| " + " | ".join(_md_cell(c) for c in cols) + " |")
        out.append("| " + " | ".join("---" for _ in cols) + " |")
        for row in block.get("rows", []):
            out.append("| " + " | ".join(_md_cell(c) for c in row) + " |")
        out.append("")
        if block.get("note"):
            out.append(f"_{block['note']}_\n")
    elif btype == "callout":
        out.append(f"> **{block.get('title', '')}**")
        for line in str(block.get("text", "")).split("\n"):
            out.append(f"> {line}")
        out.append("")
    elif btype == "cards":
        for card in block.get("cards", []):
            out.append(f"#### {card.get('title', '')}")
            if card.get("subtitle"):
                out.append(f"*{card['subtitle']}*\n")
            out.append(card.get("text", "") + "\n")
            if card.get("meta"):
                meta = card["meta"]
                if isinstance(meta, list):
                    out.extend(f"- {m}" for m in meta)
                    out.append("")
                else:
                    out.append(f"{meta}\n")
    return "\n".join(out).rstrip() + "\n"


def render_report_markdown(report: dict[str, Any]) -> str:
    """Render the structured report payload as shareable Markdown."""
    lines: list[str] = []
    meta = report.get("meta", {})
    lines.append(f"# {meta.get('title', 'Research report')}")
    lines.append("")
    lines.append(f"*{meta.get('subtitle', '')}*")
    lines.append("")
    lines.append(f"- **Research objective:** {meta.get('objective', OBJECTIVE)}")
    lines.append(f"- **Generated:** {meta.get('generated_at', '')}")
    corpus = meta.get("corpus", {})
    lines.append(
        f"- **Evidence base at generation:** {corpus.get('evidence_total', 0)} evidence items · "
        f"{corpus.get('source_total', 0)} public sources · {corpus.get('discussion_total', 0)} discussions · "
        f"{corpus.get('support_units_total', 0)} support units · {corpus.get('human_validated', 0)} human-validated items"
    )
    lines.append(f"- **Engine mode:** {meta.get('engine', {}).get('mode_label', '')}")
    lines.append("")
    lines.append("**Content-type legend**")
    lines.append("")
    for item in report.get("content_type_legend", []):
        lines.append(f"- **{item['label']}** — {item['description']}")
    lines.append("")
    lines.append("---")
    lines.append("")
    for section in report.get("sections", []):
        lines.append(f"## {section['number']}. {section['title']}")
        lines.append("")
        for block in section.get("blocks", []):
            lines.append(_render_block_md(block))
    for appendix in report.get("appendices", []):
        lines.append("---")
        lines.append("")
        lines.append(f"## Appendix {appendix['letter']}. {appendix['title']}")
        lines.append("")
        if appendix.get("intro"):
            lines.append(appendix["intro"] + "\n")
        for block in appendix.get("blocks", []):
            lines.append(_render_block_md(block))
    lines.append("---")
    lines.append("")
    lines.append(f"*Generated by {APP_NAME} — {APP_TAGLINE}. Public convenience sample only; not a market study.*")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Report builder
# ---------------------------------------------------------------------------

def build_report(conn, evaluation: dict[str, Any] | None = None) -> dict[str, Any]:
    """Assemble the full research report payload from the current corpus state."""
    evidence = db.list_evidence(conn)
    sources = db.list_sources(conn)
    patterns = build_patterns(conn)
    opps_payload = build_opportunities(conn)
    generated_at = utc_now()

    ev_by_id = {e["id"]: e for e in evidence}
    src_by_id = {s["id"]: s for s in sources}

    if evaluation is None:
        # Section 8 reports the bundled benchmark. Custom labelled sets run from
        # the Mode 6 screen are shown there but never replace this score.
        evaluation = latest_benchmark_evaluation(conn)
        if evaluation is None:
            try:
                evaluation = evaluate_benchmark(conn, persist=False)
            except Exception:
                evaluation = None

    def finding(text: str, ctype: str, evidence_ids: list[str] | None = None, source_ids: list[str] | None = None) -> dict[str, Any]:
        eids = sorted({e for e in (evidence_ids or []) if e})
        sids = set(source_ids or [])
        for eid in eids:
            ev = ev_by_id.get(eid)
            if ev:
                sids.add(ev["source_id"])
        srcs = []
        for sid in sorted(sids):
            src = src_by_id.get(sid)
            if src:
                srcs.append({"id": sid, "url": src.get("url", ""), "platform": src.get("platform", ""), "title": src.get("title", "")})
        return {
            "text": text,
            "content_type": ctype,
            "content_type_label": CT_LABELS[ctype],
            "evidence_ids": eids,
            "source_ids": [s["id"] for s in srcs],
            "sources": srcs,
        }

    def source_refs_for(eids: list[str]) -> list[dict[str, Any]]:
        sids = sorted({ev_by_id[e]["source_id"] for e in eids if e in ev_by_id})
        return [{"id": sid, "url": src_by_id[sid]["url"]} for sid in sids if sid in src_by_id]

    corpus = patterns["corpus"]
    tdist = patterns["timing_distribution"]
    theme_patterns = patterns["theme_patterns"]
    outcomes = patterns["outcome_patterns"]
    landscape = patterns["landscape"]
    contradictions = patterns["contradictions_and_nuance"]
    opportunities = opps_payload["opportunities"]
    provider = provider_status()
    total_ev = len(evidence)
    total_units = corpus["support_units_total"]
    timing_by_key = {t["key"]: t for t in tdist["by_evidence"]}
    units_by_key = {t["key"]: t for t in tdist["by_support_units"]}

    # ---------------------------------------------------------------- Section 1
    s1_blocks: list[dict[str, Any]] = []
    s1_blocks.append(_para(
        f"This report answers one business question: **{OBJECTIVE}** It summarises what a public, "
        "traceable evidence base says about how shared expenses are split, tracked, chased and settled across apps, "
        "payment rails, informal coordination channels and manual workarounds — and it separates what the evidence "
        "shows from what the engine infers and what remains an untested hypothesis.",
        "method",
    ))
    flagged_independent = sum(1 for e in evidence if e.get("independent_experience"))
    first_hand_units = sum(1 for u in support_units(evidence) if u.get("evidence_type") == "first_hand_experience")
    s1_blocks.append(_callout(
        "Evidence base at a glance",
        f"{corpus['evidence_total']} evidence items from {corpus['source_total']} public sources and "
        f"{corpus['discussion_total']} distinct discussions reduce to {corpus['support_units_total']} support units "
        f"({flagged_independent} evidence items are flagged as confirmed independent experiences; "
        f"{first_hand_units} support units are first-hand). "
        f"{corpus['human_validated']} items have been human-validated in Mode 5. "
        f"Timing is classifiable for {tdist['timing_clarity']['evidence_pct']}% of evidence items "
        f"({tdist['timing_clarity']['support_units_pct']}% of support units); the rest stays honestly unclear.",
        "info",
        "direct_evidence",
    ))

    s1_findings: list[dict[str, Any]] = []
    if theme_patterns:
        top = theme_patterns[:3]
        desc = "; ".join(
            f"{t['label']} ({t['support']['support_units']} support units from {len(t['source_ids'])} sources, strength: {t['evidence_strength']['label'].lower()})"
            for t in top
        )
        s1_findings.append(finding(
            "The best-supported problem themes in the loaded corpus are: " + desc + ". "
            "Theme support counts distinct discussions, so one long thread does not inflate the ranking.",
            "ai_interpretation",
            [eid for t in top for eid in t["evidence_ids"][:6]],
        ))
    timing_bits = ", ".join(
        f"{TIMING_CATEGORIES[k]['short'].lower()}: {timing_by_key[k]['count']}" for k in TIMING_ORDER if timing_by_key[k]["count"]
    )
    s1_findings.append(finding(
        f"Only {total_ev - timing_by_key['unclear']['count']} of {total_ev} evidence items "
        f"({tdist['timing_clarity']['evidence_pct']}%) state a usable settlement timing "
        f"({timing_bits or 'no timing evidence at all'}). "
        f"{units_by_key['after_7']['count']} support unit(s) describe settlement after seven days and "
        f"{units_by_key['fast']['count']} describe 0–1 day settlement. This is a description of what people chose "
        "to write about, not a settlement rate for any market.",
        "direct_evidence",
        [e["id"] for e in evidence if e["timing_category"] != "unclear"][:8],
    ))
    if timing_by_key["fast"]["count"] == 0:
        s1_findings.append(finding(
            "No evidence item in the loaded corpus states a 0–1 day settlement. This is an evidence gap: whether fast "
            "settlement is rare or simply rarely written about is unknown from public feedback.",
            "ai_interpretation",
        ))
    if opportunities:
        top_opps = opportunities[:3]
        s1_findings.append(finding(
            "The three highest-priority opportunity hypotheses are: "
            + "; ".join(f"{o['title']} (index {o['weighted_index']}, confidence {o['confidence']}/5)" for o in top_opps)
            + ". These are unvalidated hypotheses scored with analyst-assigned weights, not feature recommendations.",
            "unvalidated_hypothesis",
            [eid for o in top_opps for eid in o["evidence_ids"][:4]],
        ))
    if evaluation:
        m = evaluation["metrics"]
        s1_findings.append(finding(
            f"On the {m['n_examples']}-example human-labelled benchmark the deterministic engine agrees with timing labels on "
            f"{m['timing_accuracy']['correct']}/{m['n_examples']} items ({m['timing_accuracy']['pct']}%), evidence type on "
            f"{m['evidence_type_accuracy']['correct']}/{m['n_examples']} and theme sets on {m['themes_exact_set_accuracy']['correct']}/{m['n_examples']}. "
            "The benchmark is small, single-labelled and was inspected while rules were revised, so this is a development-set result (an upper bound), not unbiased generalisation.",
            "direct_evidence",
        ))
    s1_blocks.append({"type": "findings", "items": s1_findings})
    s1_blocks.append(_callout(
        "What this report does not claim",
        "It does not claim that public feedback represents the whole market, that late repayment means unwillingness to pay, "
        "that the themes caused delays, or that any opportunity has been proven to work. It does not recommend automated debtor "
        "reminders or nudges, monetary incentives or gamification, changes to UPI or payment mechanisms, or exposure of personal "
        "financial information.",
        "warn",
        "method",
    ))

    # ---------------------------------------------------------------- Section 2
    s2_blocks: list[dict[str, Any]] = []
    s2_blocks.append(_para(
        f"**Objective.** {OBJECTIVE} The engine is a discovery aid: it converts heterogeneous public feedback into inspectable "
        "evidence records, finds associations, and formulates testable opportunities. It does not measure the market directly.",
        None,
    ))
    s2_blocks.append(_bullets([
        "How, and how quickly, do shared expenses actually get fully settled across apps, payment rails, informal channels and manual tracking?",
        "Which frictions, norms and behaviours accompany settlement inside seven days versus beyond seven days?",
        "Which parts of the ecosystem (apps, UPI/bank rails, WhatsApp, cash, spreadsheets, manual norms) and which relationship segments appear in public evidence, and which are missing?",
        "Which product-controllable opportunities are worth testing first under the fixed constraints?",
        "How reliably does the AI engine classify settlement timing, evidence type and behavioural themes — and where does it fail?",
    ], "method"))
    s2_blocks.append(_table(
        "Scope",
        ["In scope", "Out of scope"],
        [[
            "Apps (Splitwise, Tricount, Settle Up, Venmo, Cash App and others as mentioned); payment rails and instruments (UPI, bank transfer, cash, card, cheque); coordination channels (WhatsApp, email, group chat, calls); manual tracking (spreadsheets, paper, turn-taking); relationship segments (friends, roommates, couples, families, colleagues, travel groups)",
            "Private or logged-in sources; personal financial information; automated debtor reminders or nudges; monetary incentives, rewards or gamification; changes to UPI or payment mechanisms; debtor-shaming features",
        ]],
        note="Only public, non-authenticated sources are ingested. Author handles are irreversibly hashed; raw handles are never stored.",
        ctype="method",
    ))
    s2_blocks.append(_table(
        "The seven modes and where they live in the engine",
        ["Mode", "What it does", "Module / surface"],
        [
            ["1. Evidence ingestion", "Single public comment or review with a required traceability URL; deduplication; handles hashed. The engine API also supports batch, spreadsheet and guarded public-URL ingestion.", "engine/ingestion.py · Mode 1 screen (#/ingest)"],
            ["2. Classification", "Deterministic rule-based extraction of timing, evidence type, themes, role, segment, reasons, workarounds and methods; optional validated LLM refinement. The Mode 2 screen lists every item with filters and the quoted basis for each label.", "engine/analyzer.py, engine/llm.py · Mode 2 screen (#/classify)"],
            ["3. Pattern discovery", "Theme patterns, outcome patterns, contradictions, ecosystem landscape and segment coverage; support units counted per discussion.", "engine/patterns.py · Mode 3 screen (#/patterns)"],
            ["4. Opportunity analysis", "Nine hypothesis statements scored on support, impact, relevance, evidence quality and influenceability, with constraint checks and experiments.", "engine/opportunities.py · Mode 4 screen (#/opportunities)"],
            ["5. Evidence validation", "Human review edits final labels while preserving the automatic analysis in auto_json; reset restores auto labels.", "engine/db.py · Mode 5 screen (#/validate)"],
            ["6. AI quality evaluation", "The Mode 6 screen shows the frozen deterministic analyzer scored against the author-confirmed 22-item golden set (agreement, partial, disagreement, corrected outputs). The engine API separately runs the bundled benchmark and custom labelled sets in an isolated in-memory database.", "engine/evaluation.py · Mode 6 screen (#/quality)"],
            ["7. Research reporting", "Eight-section report plus source and evidence appendices with content-type labels and traceable URLs; JSON and shareable Markdown.", "engine/report.py · Mode 7 screen (#/report)"],
        ],
        ctype="method",
    ))
    s2_blocks.append(_table(
        "Settlement-timing operationalisation (defined before labelling)",
        ["Category", "Definition"],
        [[TIMING_CATEGORIES[k]["short"], TIMING_CATEGORIES[k]["definition"]] for k in TIMING_ORDER],
        note="Timing is extracted only when the stated duration refers to money moving between people or out of the product. "
             "Ranges that cross seven days, recording/entry limits, reminder or email cadence, and hypothetical open-ended ranges stay unclear. "
             "Payout, withdrawal and refund delays are classified by the stated delay itself without implying that a debtor was late.",
        ctype="method",
    ))
    s2_blocks.append(_callout(
        "Support-counting rule",
        patterns["support_method"]["summary"] + " Confirmed independent experiences: "
        + patterns["support_method"]["confirmed_unit"] + ". Never counted as independent: "
        + patterns["support_method"]["never_counts_as_independent"] + ".",
        "info",
        "method",
    ))
    s2_blocks.append(_bullets([
        "Hypotheses are never presented as facts: findings carry content-type labels, and reasons for delays are reported only as explicit, verbatim causal clauses.",
        "Multiple comments in one discussion are not counted as independent users unless a coder confirms independent first-hand experience.",
        "Public feedback is a convenience sample and is never used to estimate market settlement rates.",
        "LLM refinement (when configured) is treated as an untrusted proposal: enums are validated, timing changes require verbatim quoted evidence, and any failed check falls back to the deterministic result.",
    ], "method"))

    # ---------------------------------------------------------------- Section 3
    s3_blocks: list[dict[str, Any]] = []
    s3_blocks.append(_para(
        f"The loaded evidence base contains {corpus['evidence_total']} evidence items from {corpus['source_total']} sources and "
        f"{corpus['discussion_total']} distinct discussions. It is a curated convenience sample of public feedback, assembled to "
        "map the ecosystem and generate hypotheses — not a representative survey. Selection favoured threads and reviews that "
        "describe concrete settlement, tracking or coordination behaviour, which means complaint-heavy app-store reviews and "
        "discussion-prone forum threads are over-represented relative to quiet, uneventful settlements.",
        "method",
    ))
    platform_counts = Counter()
    for src in sources:
        platform_counts[src.get("platform") or "Unknown"] += 1
    s3_blocks.append(_table(
        "Sources and evidence by platform",
        ["Platform", "Sources", "Evidence items", "Support units", "First-hand units", "Share of evidence"],
        [
            [
                platform,
                platform_counts[platform],
                sum(1 for e in evidence if (src_by_id.get(e["source_id"], {}).get("platform") or "Unknown") == platform),
                sum(1 for u in support_units(evidence) if (src_by_id.get(u["source_id"], {}).get("platform") or "Unknown") == platform),
                sum(1 for u in support_units(evidence) if (src_by_id.get(u["source_id"], {}).get("platform") or "Unknown") == platform and u.get("evidence_type") == "first_hand_experience"),
                pct(sum(1 for e in evidence if (src_by_id.get(e["source_id"], {}).get("platform") or "Unknown") == platform), total_ev),
            ]
            for platform in sorted(platform_counts, key=lambda p: (-platform_counts[p], p))
        ],
        note="Platforms are recorded on the source. Hacker News and app-store reviews were retrieved through public APIs/RSS; Reddit items are curated public excerpts.",
        ctype="direct_evidence",
    ))
    s3_blocks.append(_table(
        "Evidence types and how each is treated",
        ["Evidence type", "Items", "Share", "How it is used"],
        [
            [
                EVIDENCE_TYPES.get(row["key"], row["key"]),
                row["count"],
                f"{row['share_pct']}%",
                {
                    "first_hand_experience": "Counts as a first-hand support unit when it represents a distinct experience.",
                    "commenter_experience": "Third-person or second-hand observation; counts as a support unit but not as first-hand evidence.",
                    "advice": "Suggestions and norms; useful for workarounds, never counted as observed settlement behaviour.",
                    "opinion": "Evaluations without a personal experience event; kept for context and critique.",
                    "product_documentation": "Product statements; context only, never a user's settlement timing.",
                    "secondary_research": "Published case study or research; context only, never counted as a user in this corpus.",
                    "unknown": "No reliable signal; should be human-reviewed before use.",
                }.get(row["key"], ""),
            ]
            for row in landscape["evidence_types"]
        ],
        ctype="direct_evidence",
    ))
    seg_rows = [[s["label"], s["count"], f"{s['share_pct']}%", _join_ids([u["id"] for u in support_units(evidence) if (u.get("segment") or "unknown") == s["key"]], 6)] for s in landscape["segments"]]
    s3_blocks.append(_table(
        "Relationship segments (support units)",
        ["Segment", "Support units", "Share", "Example evidence IDs"],
        seg_rows,
        note="Segment is assigned from explicit cues (roommate, partner, colleague, trip, etc.); many items mention more than one context or none. 'Not stated' is not a segment.",
        ctype="direct_evidence",
    ))

    gaps: list[str] = []
    missing_timing = [TIMING_CATEGORIES[k]["short"].lower() for k in TIMING_ORDER if timing_by_key[k]["count"] == 0]
    if missing_timing:
        gaps.append("No evidence in the loaded corpus falls in these timing categories: " + ", ".join(missing_timing) + ". Treat them as evidence gaps, not as proof that the outcome is rare.")
    no_theme = [THEMES[t]["label"] for t in THEME_ORDER if not any(p["theme"] == t for p in theme_patterns)]
    if no_theme:
        gaps.append("Themes with no coded evidence: " + ", ".join(no_theme) + ".")
    unknown_type = next((r["count"] for r in landscape["evidence_types"] if r["key"] == "unknown"), 0)
    if unknown_type:
        gaps.append(f"{unknown_type} evidence item(s) have no reliable evidence-type signal and should be reviewed in Mode 5.")
    gaps.append(
        "Channel and language bias: the bundled corpus is English-language and skewed towards Hacker News discussions, "
        "US/UK/India app-store reviews for expense-splitting apps, and curated Reddit excerpts. Quiet, routine, non-complaining "
        "groups and private chat coordination are structurally under-represented."
    )
    s3_blocks.append(_bullets(gaps, "ai_interpretation"))
    s3_blocks.append(_para(
        f"Full provenance for all {corpus['source_total']} sources is in Appendix A; every evidence item is listed in Appendix B. "
        "Each finding elsewhere in this report links back to those IDs and URLs.",
        "method",
    ))

    # ---------------------------------------------------------------- Section 4
    s4_blocks: list[dict[str, Any]] = []
    s4_blocks.append(_para(
        f"Methods are counted per evidence item: one item can mention several apps, rails, coordination channels or manual tools. "
        f"Across the loaded corpus there are {landscape['method_mentions_total']} method mentions from {total_ev} evidence items. "
        "This is a mention map of what public commenters talk about, not a market-share or usage estimate; absence of a method "
        "is not evidence of low use.",
        "method",
    ))
    method_rows: list[list[Any]] = []
    mentioned_keys: set[str] = set()
    for group in landscape["methods"]:
        for m in group["methods"]:
            mentioned_keys.add(m["key"])
            srcs = source_refs_for(m["evidence_ids"])
            method_rows.append([
                group["label"], m["label"], m["count"], _join_ids(m["evidence_ids"], 6),
                ", ".join(s["id"] for s in srcs) or "—",
            ])
    if method_rows:
        s4_blocks.append(_table(
            "Methods mentioned, by ecosystem group",
            ["Group", "Method / tool", "Evidence items", "Example evidence IDs", "Source IDs"],
            method_rows,
            note="Counts are evidence items mentioning the method at least once. Some methods are counted from generic words (for example 'cash', 'email', 'spreadsheet') and may include non-settlement uses.",
            ctype="direct_evidence",
        ))
    else:
        s4_blocks.append(_para("No methods were detected in the loaded corpus.", "direct_evidence"))

    def top_in_group(group_key: str) -> dict[str, Any] | None:
        group = next((g for g in landscape["methods"] if g["group"] == group_key), None)
        return group["methods"][0] if group and group["methods"] else None

    l_findings: list[dict[str, Any]] = []
    for gkey in ("app", "rail", "coordination", "manual"):
        top = top_in_group(gkey)
        if top:
            l_findings.append(finding(
                f"{METHOD_GROUPS[gkey]}: most-mentioned is {top['label']} ({top['count']} evidence item(s)).",
                "ai_interpretation",
                top["evidence_ids"][:6],
            ))
    mentioned_groups = {g["group"] for g in landscape["methods"] if g["methods"]}
    unmentioned_groups = [METHOD_GROUPS[k] for k in METHOD_GROUPS if k not in mentioned_groups]
    if unmentioned_groups:
        l_findings.append(finding(
            "No mentions at all were detected for the ecosystem group(s): " + ", ".join(unmentioned_groups) + ". This is a coverage gap in the evidence base.",
            "ai_interpretation",
        ))
    if l_findings:
        s4_blocks.append({"type": "findings", "items": l_findings})

    zero_methods = [(METHODS[k][1], METHODS[k][0]) for k in METHODS if k not in mentioned_keys]
    if zero_methods:
        by_g = {}
        for g, label in zero_methods:
            by_g.setdefault(METHOD_GROUPS.get(g, g), []).append(label)
        s4_blocks.append(_para(
            "Methods in the engine's taxonomy that the loaded corpus never mentions: "
            + "; ".join(f"{g}: {', '.join(labels)}" for g, labels in by_g.items()) + ". "
            "These are explicit research gaps — for example, an Indian UPI-first context needs primary research rather than inference "
            "from US/UK app-store complaints — not evidence that these methods are unused.",
            "ai_interpretation",
        ))
    if "fast" in missing_timing or timing_by_key["within_7"]["count"] <= 3:
        s4_blocks.append(_callout(
            "Reading the landscape correctly",
            "The corpus shows which tools and channels people complain about or recommend in public. It does not show which "
            "methods settle fastest. For instance, Venmo, Splitwise and spreadsheets appear often because they are widely discussed, "
            "not because they are faster or slower. Linking methods to settlement outcomes requires the timing-labelled subset, "
            "which is small in every public sample.",
            "info",
            "ai_interpretation",
        ))

    # ---------------------------------------------------------------- Section 5
    s5_blocks: list[dict[str, Any]] = []
    s5_blocks.append(_para(
        "Theme patterns group evidence by the problem it explicitly reports. They are sorted by support units (distinct "
        "discussions, or confirmed independent experiences within a discussion) and then by item count. The story names and "
        "interpretations are AI interpretations synthesised from coded evidence; every quote is verbatim and traceable.",
        "method",
    ))
    if theme_patterns:
        s5_blocks.append(_table(
            "Theme pattern summary",
            ["Rank", "Theme", "Pattern story", "Support units", "First-hand units", "Sources", "Evidence strength", "Timing mix (support units)"],
            [
                [
                    p["rank"], p["label"], p["story_name"], p["support"]["support_units"],
                    p["evidence_strength"]["first_hand_units"], len(p["source_ids"]),
                    p["evidence_strength"]["label"],
                    "; ".join(f"{x['label']}: {x['count']}" for x in p["timing_mix"]["by_units"]) or "—",
                ]
                for p in theme_patterns
            ],
            note="Timing mix is context only: a theme describes a reported problem, not a measured cause of delay. "
                 "Most items in every theme are timing-unclear because public feedback rarely states a duration.",
            ctype="ai_interpretation",
        ))
        cards = []
        for p in theme_patterns:
            lines = [
                f"**Interpretation (AI interpretation):** {p['interpretation']}",
                "",
                f"**Support:** {p['support']['support_units']} support unit(s) from {p['support']['evidence_items']} evidence item(s) across "
                f"{len(p['source_ids'])} source(s); {p['evidence_strength']['rationale']} Content type: {p['evidence_strength']['label']} "
                "is a descriptive rubric, not a statistical confidence level.",
            ]
            if p["theme_evidence_quotes"]:
                lines.append("")
                lines.append("**Direct quotes (verbatim):**")
                for q in p["theme_evidence_quotes"][:6]:
                    src = src_by_id.get(q["source_id"], {})
                    lines.append(f"- “{q['quote']}” — {q['evidence_id']} ({q['source_id']}, {src.get('url', '')})")
            if p["explicit_reasons"]:
                lines.append("")
                lines.append("**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**")
                for r in p["explicit_reasons"][:4]:
                    lines.append(f"- “{r['quote']}” — {r['evidence_id']} ({r['source_id']})")
            if p["workarounds"]:
                lines.append("")
                lines.append("**Workarounds mentioned (verbatim):**")
                for w in p["workarounds"][:4]:
                    lines.append(f"- “{w['quote']}” — {w['evidence_id']} ({w['source_id']})")
            if p["counter_examples_or_nuance"]:
                lines.append("")
                lines.append("**Counter-examples / nuance:**")
                for c in p["counter_examples_or_nuance"]:
                    lines.append(f"- {c['why']} — {c['evidence_id']} ({c['source_id']})")
            if p["unanswered_questions"]:
                lines.append("")
                lines.append("**Open questions (unvalidated):**")
                for q in p["unanswered_questions"]:
                    lines.append(f"- {q}")
            lines.append("")
            lines.append(
                f"**Traceability:** evidence {_join_ids(p['evidence_ids'], 12)}; sources {_join_ids(p['source_ids'], 10)}. "
                f"Methods mentioned: {', '.join(m['label'] + ' (' + str(m['count']) + ')' for m in p['methods_mentioned']) or 'none detected'}."
            )
            cards.append({
                "title": f"5.{p['rank']} {p['label']} — {p['story_name']}",
                "subtitle": f"{p['support']['support_units']} support units · {p['support']['evidence_items']} items · {len(p['source_ids'])} sources · {p['evidence_strength']['label']}",
                "text": "\n".join(lines),
                "theme": p["theme"],
                "evidence_ids": p["evidence_ids"],
                "source_ids": p["source_ids"],
                "sources": p["sources"],
            })
        s5_blocks.append(_cards(cards))
    else:
        s5_blocks.append(_para("No theme patterns could be built because the loaded corpus is empty.", "direct_evidence"))

    if contradictions:
        s5_blocks.append(_table(
            "Contradictions, counter-evidence and nuance",
            ["Point", "Detail", "Evidence IDs"],
            [[c["title"], c["detail"], _join_ids(c.get("evidence_ids") or [], 8)] for c in contradictions],
            note="These points guard against over-reading the themes and timing counts.",
            ctype="ai_interpretation",
        ))
    s5_blocks.append(_bullets(patterns["caveats"], "method"))

    # ---------------------------------------------------------------- Section 6
    s6_blocks: list[dict[str, Any]] = []
    s6_blocks.append(_para(
        "Settlement timing is the primary outcome for the business objective. Each item is placed in exactly one category only "
        "when the text supports it; otherwise it stays unclear. Periodic settlement is a separate, intentional rhythm rather than a "
        "late payment, and payout or withdrawal delays describe the product or rail rather than a debtor's behaviour.",
        "method",
    ))
    s6_blocks.append(_table(
        "Settlement timing distribution",
        ["Category", "Evidence items", "Share of evidence", "Support units", "Share of support units"],
        [
            [
                TIMING_CATEGORIES[k]["label"],
                timing_by_key[k]["count"], f"{timing_by_key[k]['share_pct']}%",
                units_by_key[k]["count"], f"{units_by_key[k]['share_pct']}%",
            ]
            for k in TIMING_ORDER
        ],
        note=tdist["note"] + " Totals: " + str(total_ev) + " evidence items, " + str(total_units) + " support units.",
        ctype="direct_evidence",
    ))
    s6_blocks.append(_callout(
        "How to read these numbers",
        f"Timing is stated for {tdist['timing_clarity']['evidence_pct']}% of evidence items "
        f"({tdist['timing_clarity']['support_units_pct']}% of support units). Unclear items are not failures to classify: they "
        "are items where public feedback talks about problems, tools or norms without saying how long settlement took. "
        "Shares describe this convenience sample only and must never be reported as market settlement rates.",
        "warn",
        "method",
    ))
    timing_findings: list[dict[str, Any]] = []
    for o in outcomes:
        if o["timing_category"] == "unclear" or o["support"]["evidence_items"] == 0:
            continue
        timing_findings.append(finding(
            f"{o['label']}: {o['support']['evidence_items']} evidence item(s), {o['support']['support_units']} support unit(s) "
            f"across {len(o['source_ids'])} source(s) ({o['evidence_strength']['rationale'].rstrip('.')}). {o['interpretation']}",
            "ai_interpretation",
            o["evidence_ids"][:8],
        ))
    unclear_o = next((o for o in outcomes if o["timing_category"] == "unclear"), None)
    if unclear_o and unclear_o["support"]["evidence_items"]:
        basis_txt = "; ".join(f"{b['label'].lower()} ({b['count']})" for b in unclear_o.get("basis_breakdown", [])[:5])
        timing_findings.append(finding(
            f"{unclear_o['support']['evidence_items']} evidence item(s) remain timing-unclear. Main reasons: {basis_txt}. "
            "These items still inform theme and landscape analysis.",
            "direct_evidence",
            unclear_o["evidence_ids"][:6],
        ))
    if timing_findings:
        s6_blocks.append({"type": "findings", "items": timing_findings})

    ex_rows: list[list[Any]] = []
    for k in TIMING_ORDER:
        o = next((x for x in outcomes if x["timing_category"] == k), None)
        if not o:
            continue
        for ex in o["examples"][:5]:
            ex_rows.append([
                TIMING_CATEGORIES[k]["short"], ex["evidence_id"], ex["source_id"],
                ex.get("timing_evidence") or "—", ex.get("timing_basis") or "—",
                truncate(ex["excerpt"], 170),
            ])
    if ex_rows:
        s6_blocks.append(_table(
            "Timing-labelled examples (verbatim excerpts; full list in Appendix B)",
            ["Timing", "Evidence", "Source", "Timing phrase", "Basis", "Excerpt"],
            ex_rows,
            note="Timing phrases are exact spans from the excerpt. 'over a week', 'a few months later' and similar spans bound the duration without proving who was late or why.",
            ctype="direct_evidence",
        ))
    if unclear_o and unclear_o.get("basis_breakdown"):
        s6_blocks.append(_table(
            "Why items are timing-unclear",
            ["Basis", "Items"],
            [[b["label"], b["count"]] for b in unclear_o["basis_breakdown"]],
            note="No timing signal includes items that mention settlement without any duration. Open-ended and threshold-spanning durations are kept unclear rather than forced into a category.",
            ctype="direct_evidence",
        ))

    # Descriptive co-occurrence of themes with after-7 and periodic items (no causation).
    co_rows = []
    for k in ("after_7", "periodic"):
        subset = [e for e in evidence if e["timing_category"] == k]
        counts = Counter(t for e in subset for t in (e.get("themes") or []))
        for theme, count in counts.most_common():
            ids = [e["id"] for e in subset if theme in (e.get("themes") or [])]
            co_rows.append([TIMING_CATEGORIES[k]["short"], THEMES[theme]["label"], count, len(subset), _join_ids(ids, 8)])
    if co_rows:
        s6_blocks.append(_table(
            "Themes co-occurring with after-seven-day or periodic timing (descriptive, not causal)",
            ["Timing category", "Theme", "Items with both", "Items in category", "Evidence IDs"],
            co_rows,
            note="Co-occurrence only. An item can carry several themes; the corpus cannot establish that a theme caused the timing, and many timing-unclear items carry the same themes.",
            ctype="ai_interpretation",
        ))
        s6_blocks.append(_para(
            "No cause is assigned to any timing category. Where a causal clause is quoted in Section 5, it is the author's own "
            "wording and may explain a product design choice, a workaround or an unrelated outcome. In particular, delayed "
            "repayment is never treated as unwillingness or irresponsibility.",
            "method",
        ))

    # ---------------------------------------------------------------- Section 7
    s7_blocks: list[dict[str, Any]] = []
    s7_blocks.append(_callout(
        "Read this section as a hypothesis register, not a roadmap",
        opps_payload["disclaimer"],
        "warn",
        "unvalidated_hypothesis",
    ))
    if opportunities:
        s7_blocks.append(_table(
            "Opportunity hypotheses ranked by weighted index",
            ["Rank", "ID", "Theme", "Hypothesis title", "Index (20–100)", "Confidence", "Support", "Impact", "Relevance", "Evidence quality", "Influenceability", "Support units", "First-hand units", "Sources"],
            [
                [
                    o["rank"], o["id"], o["theme_label"], o["title"], o["weighted_index"], f"{o['confidence']}/5",
                    o["scores"]["support"], o["scores"]["impact"], o["scores"]["relevance"],
                    o["scores"]["evidence_quality"], o["scores"]["influenceability"],
                    o["evidence_support"]["support_units"], o["evidence_support"]["first_hand_units"],
                    o["evidence_support"]["source_count"],
                ]
                for o in opportunities
            ],
            note="Index = 20 × Σ(weight × score), scores 1–5. Support and evidence quality come from the corpus; impact, relevance and "
                 "influenceability are analyst judgements under the fixed constraints and are labelled as unvalidated hypotheses.",
            ctype="unvalidated_hypothesis",
        ))
        opp_cards = []
        for o in opportunities:
            lines = [
                f"**Hypothesis (unvalidated):** {o['hypothesis']}",
                "",
                f"**Mechanism (unvalidated):** {o['mechanism']}",
                "",
                f"**Priority:** index {o['weighted_index']} of 100, confidence {o['confidence']}/5, support {o['evidence_support']['support_units']} "
                f"support unit(s) / {o['evidence_support']['evidence_items']} item(s) from {o['evidence_support']['source_count']} source(s).",
                "",
                "**Score rationale:** " + "; ".join(
                    f"{OPPORTUNITY_WEIGHT_LABELS[k]} = {o['scores'][k]}/5 ({o['score_details'][k]['source']})"
                    for k in ("support", "impact", "relevance", "evidence_quality", "influenceability")
                ) + ".",
                "",
                "**Constraint check:** " + o["constraint_check"]["note"],
                "",
                "**What would need to be true (unvalidated assumptions):**",
            ]
            lines.extend(f"- {a}" for a in o["what_would_need_to_be_true"])
            lines.append("")
            lines.append(f"**Suggested experiment:** {o['suggested_experiment']}")
            if o["evidence_ids"]:
                lines.append("")
                lines.append(
                    f"**Supporting evidence:** {_join_ids(o['evidence_ids'], 12)} · sources: {_join_ids(o['source_ids'], 10)}"
                )
            if o["evidence_support"]["counter_examples_or_nuance"]:
                lines.append("")
                lines.append("**Counter-examples / nuance:**")
                for c in o["evidence_support"]["counter_examples_or_nuance"][:3]:
                    lines.append(f"- {c['why']} — {c['evidence_id']} ({c['source_id']})")
            if o["research_questions"]:
                lines.append("")
                lines.append("**Research questions:**")
                lines.extend(f"- {q}" for q in o["research_questions"])
            opp_cards.append({
                "title": f"7.{o['rank']} {o['title']}",
                "subtitle": f"{o['id']} · {o['theme_label']} · index {o['weighted_index']} · confidence {o['confidence']}/5 · {o['evidence_support']['support_units']} support units",
                "text": "\n".join(lines),
                "theme": o["theme"],
                "evidence_ids": o["evidence_ids"],
                "source_ids": o["source_ids"],
                "sources": o["evidence_support"]["sources"],
                "weighted_index": o["weighted_index"],
            })
        s7_blocks.append(_cards(opp_cards))
    else:
        s7_blocks.append(_para("No opportunity hypotheses could be generated because no theme patterns exist in the loaded corpus.", "unvalidated_hypothesis"))
    s7_blocks.append(_table(
        "Scoring rubric",
        ["Dimension", "Weight", "How it is scored", "Origin"],
        [
            ["Support", opps_payload["weights"]["support"], opps_payload["scoring_rubric"]["support"], "Computed from corpus support units"],
            ["Impact", opps_payload["weights"]["impact"], opps_payload["scoring_rubric"]["impact"], "Analyst hypothesis (unvalidated)"],
            ["Relevance", opps_payload["weights"]["relevance"], opps_payload["scoring_rubric"]["relevance"], "Analyst hypothesis (unvalidated)"],
            ["Evidence quality", opps_payload["weights"]["evidence_quality"], opps_payload["scoring_rubric"]["evidence_quality"], "Computed from first-hand units and source diversity"],
            ["Influenceability", opps_payload["weights"]["influenceability"], opps_payload["scoring_rubric"]["influenceability"], "Analyst rubric under fixed constraints (unvalidated)"],
        ],
        note=f"Confidence: {opps_payload['scoring_rubric']['confidence']} Weighted index: {opps_payload['scoring_rubric']['weighted_index']}",
        ctype="unvalidated_hypothesis",
    ))
    s7_blocks.append(_bullets(opps_payload["constraints"], "method"))

    # ---------------------------------------------------------------- Section 8
    s8_blocks: list[dict[str, Any]] = []
    s8_blocks.append(_para(
        "Mode 6 tests whether the engine's three primary fields agree with human labels on a held-out set. The evaluator runs the "
        "real engine in an isolated in-memory database so benchmark examples never enter the main corpus. Each example is "
        "classified as **agreement** (timing, evidence type and theme set all exact), **partial** (timing exact, but evidence "
        "type or themes differ), **disagreement** (timing differs) or **error** (engine failure).",
        "method",
    ))
    if evaluation:
        m = evaluation["metrics"]
        bench = evaluation.get("benchmark", {})
        s8_blocks.append(_para(
            f"**Bundled benchmark.** {bench.get('title', '')}"
            + (f" (version {bench['version']})" if bench.get("version") else "")
            + f". {bench.get('description', '')} Labels: {evaluation.get('labeler', '')}. "
            f"Engine mode during evaluation: {evaluation.get('engine_mode', '')} (LLM predictions used: {evaluation.get('llm_predicted_items', 0)}).",
            "method",
        ))
        s8_blocks.append(_table(
            "Headline agreement (denominator = number of labelled examples)",
            ["Field", "Agreement", "Rate", "95% Wilson interval"],
            [
                ["Settlement timing (primary outcome)", f"{m['timing_accuracy']['correct']}/{m['n_examples']}", f"{m['timing_accuracy']['pct']}%",
                 f"{m['timing_accuracy']['ci95']['low_pct']}%–{m['timing_accuracy']['ci95']['high_pct']}%"],
                ["Evidence type", f"{m['evidence_type_accuracy']['correct']}/{m['n_examples']}", f"{m['evidence_type_accuracy']['pct']}%",
                 f"{m['evidence_type_accuracy']['ci95']['low_pct']}%–{m['evidence_type_accuracy']['ci95']['high_pct']}%"],
                ["Theme set (exact)", f"{m['themes_exact_set_accuracy']['correct']}/{m['n_examples']}", f"{m['themes_exact_set_accuracy']['pct']}%",
                 f"{m['themes_exact_set_accuracy']['ci95']['low_pct']}%–{m['themes_exact_set_accuracy']['ci95']['high_pct']}%"],
                ["All three fields exact (agreement)", f"{m['all_three_fields_exact']['correct']}/{m['n_examples']}", f"{m['all_three_fields_exact']['pct']}%", "—"],
            ],
            note="The Wilson interval shows how little a small sample can pin down even when observed agreement is high. It does not correct for selection bias or development-set tuning.",
            ctype="direct_evidence",
        ))
        s8_blocks.append(_table(
            "Outcome mix: agreements, partials, disagreements, errors",
            ["Outcome", "Examples", "Share", "Example IDs"],
            [
                ["Agreement (all three fields exact)", m["outcome_counts"]["agreement"], f"{m['outcome_pct']['agreement']}%", _join_ids(evaluation["agreements"], 22)],
                ["Partial (timing exact, other field differs)", m["outcome_counts"]["partial"], f"{m['outcome_pct']['partial']}%", _join_ids(evaluation["partials"], 22)],
                ["Disagreement (timing differs)", m["outcome_counts"]["disagreement"], f"{m['outcome_pct']['disagreement']}%", _join_ids(evaluation["disagreements"], 22)],
                ["Error (engine failure)", m["outcome_counts"]["error"], f"{m['outcome_pct']['error']}%", _join_ids([e["id"] for e in evaluation["errors"]], 22)],
            ],
            ctype="direct_evidence",
        ))
        cm = evaluation["timing_confusion_matrix"]
        s8_blocks.append(_table(
            "Timing confusion matrix (rows = human labels, columns = engine predictions)",
            ["Gold ↓ / Engine →"] + [cm["label_names"][p] for p in cm["labels"]] + ["Row total"],
            [
                [cm["label_names"][g]] + [cm["rows_gold"][g][p] for p in cm["labels"]] + [cm["row_totals"][g]]
                for g in cm["labels"]
            ],
            note=cm["note"],
            ctype="direct_evidence",
        ))
        s8_blocks.append(_table(
            "Agreement by difficulty tag",
            ["Difficulty", "Examples", "Timing", "Evidence type", "Themes exact", "Outcome mix", "Example IDs"],
            [
                [g["key"], g["n"], f"{g['timing']['pct']}%", f"{g['evidence_type']['pct']}%", f"{g['themes_exact']['pct']}%",
                 ", ".join(f"{k}: {v}" for k, v in g["outcomes"].items() if v), _join_ids(g["example_ids"], 22)]
                for g in evaluation["by_difficulty"]
            ],
            ctype="direct_evidence",
        ))
        s8_blocks.append(_table(
            "Agreement by gold evidence type",
            ["Evidence type", "Examples", "Timing", "Evidence type", "Themes exact", "Example IDs"],
            [
                [g["label"], g["n"], f"{g['timing']['pct']}%", f"{g['evidence_type']['pct']}%", f"{g['themes_exact']['pct']}%", _join_ids(g["example_ids"], 22)]
                for g in evaluation["by_evidence_type"]
            ],
            ctype="direct_evidence",
        ))
        tm = evaluation["theme_metrics"]
        s8_blocks.append(_para(
            f"**Theme-level metrics (micro over example–theme pairs).** Precision {tm['micro']['precision_pct']}%, recall "
            f"{tm['micro']['recall_pct']}%, F1 {tm['micro']['f1_pct']}% across {tm['micro']['n_theme_labels']} gold theme labels "
            f"(true positives {tm['micro']['tp']}, false positives {tm['micro']['fp']}, missed {tm['micro']['fn']}); exact theme-set "
            f"matches {tm['exact_set_matches']}/{m['n_examples']}; macro Jaccard {tm['macro_jaccard_pct']}%.",
            "direct_evidence",
        ))
        if tm["per_theme"]:
            s8_blocks.append(_table(
                "Theme-level agreement",
                ["Theme", "Gold", "Engine", "TP", "FP", "FN", "Precision", "Recall"],
                [
                    [r["label"], r["gold"], r["predicted"], r["tp"], r["fp"], r["fn"],
                     "—" if r["precision_pct"] is None else f"{r['precision_pct']}%",
                     "—" if r["recall_pct"] is None else f"{r['recall_pct']}%"]
                    for r in tm["per_theme"]
                ],
                ctype="direct_evidence",
            ))
        s8_blocks.append(_para(evaluation.get("corrected_examples_note", ""), "direct_evidence"))
        if evaluation["corrected_examples"]:
            corrected_cards = []
            for c in evaluation["corrected_examples"]:
                lines = [
                    f"**Excerpt:** “{c['text']}”",
                    "",
                    f"**Outcome:** {c['outcome']} · difficulty: {c['difficulty']}",
                    "",
                    f"**Human label (correction):** timing = {c['gold']['timing_category']} "
                    f"({c['gold'].get('timing_rationale', '')}); evidence type = {c['gold']['evidence_type']} "
                    f"({c['gold'].get('evidence_type_rationale', '')}); themes = {', '.join(c['gold']['themes']) or 'none'} "
                    f"({c['gold'].get('theme_rationale', '')}).",
                    "",
                    f"**Engine output:** timing = {c['engine'].get('timing_category')} (evidence: “{c['engine'].get('timing_evidence', '')}”, basis: {c['engine'].get('timing_basis', '')}); "
                    f"evidence type = {c['engine'].get('evidence_type')}; themes = {', '.join(c['engine'].get('themes') or []) or 'none'}.",
                    "",
                    f"**What went wrong:** missed themes [{', '.join(c['what_went_wrong']['missed_themes']) or 'none'}]; "
                    f"false-positive themes [{', '.join(c['what_went_wrong']['false_positive_themes']) or 'none'}]; issues: {', '.join(c['what_went_wrong']['issues'])}.",
                    "",
                    f"**Suggested instruction / rule fix:** {c['suggested_instruction']}",
                ]
                corrected_cards.append({
                    "title": f"Corrected example {c['id']} ({c['outcome']})",
                    "subtitle": f"{c['source'].get('platform', '')} · {c['source'].get('url', '')}",
                    "text": "\n".join(lines),
                })
            s8_blocks.append(_cards(corrected_cards))
        else:
            s8_blocks.append(_para(
                "No corrected examples are outstanding for the current deterministic engine. The adversarial benchmark items "
                "(for example B14 'monthly balance' email, B15 'best part of a week' to enter expenses, B16 'at least 5 days up to weeks', "
                "B18 'recurring expenses every month' feature request, B22 'wait for a week or x weeks') remain the regression set "
                "for the rules that failed before revision; they are listed in Appendix B of the benchmark file and in docs/QUALITY_EVALUATION.md.",
                "direct_evidence",
            ))
        s8_blocks.append(_table(
            "Development log: before and after rule revision (same 22 examples)",
            ["Stage", "Timing agreement", "Evidence-type agreement", "Theme sets exact", "Outcome mix"],
            [[r["stage"], r["timing"], r["evidence_type"], r["themes_exact"], r["outcomes"]] for r in PRE_POST_LOG],
            note="The benchmark was inspected between the two stages, and one gold evidence-type label (B16) was corrected from advice to "
                 "opinion under the app-store convention. The second row is therefore a development-set fit and an upper bound; only a "
                 "fresh, unseen, multi-labelled sample can estimate real accuracy.",
            ctype="direct_evidence",
        ))
        s8_blocks.append(_para(
            "**Instruction improvements carried forward.** These rules encode the failure modes found during development. They are "
            "already implemented in the deterministic analyzer; when an LLM provider is configured they are also the minimum "
            "instruction set the model's output is validated against.",
            "ai_interpretation",
        ))
        s8_blocks.append(_table(
            "Instruction / rule improvements",
            ["ID", "Instruction / rule", "Why it matters", "Benchmark examples"],
            [
                [i["id"], i["rule"], i["reason"], ", ".join(i["benchmark_examples"]) or "—"]
                for i in evaluation["instruction_improvements"]
            ],
            ctype="ai_interpretation",
        ))
    else:
        s8_blocks.append(_para(
            "No evaluation is available yet. Run the bundled benchmark from Mode 6 · AI quality evaluation (or the benchmark API endpoint) or "
            "`POST /api/evaluation/benchmark`.",
            "method",
        ))

    human_ids = [e["id"] for e in evidence if e.get("human_validated")]
    validated = [e for e in evidence if e.get("human_validated")]
    changed = [e for e in validated if (e.get("timing_category") != e.get("auto_timing_category")) or (set(e.get("themes") or []) != set(e.get("auto_themes") or [])) or (e.get("evidence_type") != e.get("auto_evidence_type"))]
    s8_blocks.append(_para(
        f"**Human validation status (Mode 5).** {len(validated)} of {total_ev} evidence items have been human-validated; "
        f"{len(changed)} changed at least one automatic label (timing, evidence type or themes). "
        + (f"Validated evidence IDs: {_join_ids(human_ids, 14)}. " if human_ids else "No human edits have been recorded yet, so all corpus labels are automatic. ")
        + "Human edits change the final labels used by patterns and opportunities; the original automatic analysis stays in auto_json and can be restored.",
        "direct_evidence",
    ))

    roles = {r["key"]: r["count"] for r in landscape["roles"]}
    unknown_roles = roles.get("unknown", 0)
    limitations: list[str] = [
        "Convenience sample, not a representative one: public threads and reviews are self-selected and skewed towards complaint and advice-giving. Shares and counts describe the loaded corpus only and are never market rates.",
        "The bundled benchmark has 22 examples labelled by a single labeler; no inter-annotator agreement was measured, and the labeler also designed the rules.",
        "The benchmark was inspected during rule development: post-revision agreement (22/22 on all three fields) is a development-set fit and an upper bound, not an unbiased estimate of accuracy on unseen text.",
        "Cue-based themes are not sentiment- or negation-aware. Patterns can pick up a word used positively, hypothetically or in a feature request; some false positives were found and fixed during development, and others are likely to remain.",
        f"Role extraction defaults to unknown for many items ({unknown_roles} of {total_units} support units are 'not stated'); role-based analysis is therefore limited.",
        "Timing is extracted only from explicit wording. Vague delays, open-ended ranges and decoy durations are left unclear by design, which understates how much timing experience is described but not measurable from text.",
        "No causal identification: theme support and co-occurrence with after-seven-day timing do not show that a theme causes delay. Explicit reasons are the author's verbatim causal clauses, not validated causes.",
        "Opportunity scores mix computed support with analyst-assigned impact, relevance and influenceability; different weights or judges would change the ranking.",
        "The corpus is English-language and dominated by Hacker News, US/UK/India app-store reviews for expense-splitting apps and curated Reddit excerpts. Informal chat, quiet routine settlement and non-English markets are under-represented.",
        "The optional LLM refinement layer is validated by code and unit tests, but "
        + ("a provider is configured in this environment; live outputs still fall back to deterministic analysis on any failed check." if provider.get("configured") else "no provider is configured in this environment, so live LLM outputs were not exercised; the bundled runs use the deterministic analyzer."),
        "Source pages can change or disappear; each source row keeps its URL and retrieval date so claims can be re-checked.",
    ]
    s8_blocks.append(_bullets(limitations, "method"))

    next_research_rows = [
        ["RQ1", "How fast do shared expenses actually settle, and what share is fully settled within seven days?", "There is no denominator in public feedback; the engine cannot compute a settlement rate.", "Structured survey plus a two-week settlement diary with timestamps recorded by consenting participants (no bank credentials or private financial data).", "Friends, roommates, couples, travel groups", "If most expenses settle within 7 days already, the size of the opportunity shrinks."],
        ["RQ2", "Which frictions convert into delays beyond seven days rather than mere complaints?", "Theme support is not causal; frustration without delay would mislead prioritisation.", "Settlement diary linked to follow-up interviews; compare episodes that closed within 7 days with those that did not.", "Roommates, travel groups, colleagues", "If record errors or awkwardness rarely delay payment, deprioritise those opportunities."],
        ["RQ3", "How do UPI-first groups in India coordinate and settle shared expenses?", "The bundled corpus is dominated by US-centric apps and rails; UPI is barely mentioned, yet it is central to the brief's ecosystem.", "Qualitative interviews and journey mapping in an Indian context (friends, roommates, travel groups), covering UPI requests, WhatsApp coordination and cash.", "Indian friends, roommates, travel groups, families", "If instant rails remove payout friction, product-friction hypotheses may not transfer; new India-specific opportunities may appear."],
        ["RQ4", "How do WhatsApp and informal groups decide who records, who asks and when settlement happens?", "Norms are the least product-controllable theme and are poorly captured in public text.", "Group interviews or scenario-based sessions with existing groups; review how a balance is raised and closed.", "Friends, families, colleagues", "If norms dominate timing independent of tools, product leverage is lower than the opportunity index suggests."],
        ["RQ5", "Does a neutral settlement-status or record-transparency view shorten time-to-settlement without reminders or incentives?", "The top opportunity hypotheses (product friction, records) are plausible but untested.", "Prototype test followed by a small pilot measuring time-to-closure and comprehension; no automated nudges, rewards or rail changes.", "All segments", "If time-to-closure does not move, the hypothesis is falsified regardless of how intuitive it seems."],
        ["RQ6", "How reliable are the labels and rules on a fresh unseen sample?", "The current benchmark is small, single-labelled and development-inspected.", "Multi-annotator labelling (at least two independent labelers plus adjudication) of a new random public sample; report Cohen's κ and fresh engine agreement; compare deterministic vs LLM-assisted outputs.", "Methods", "Fresh agreement may be much lower than 22/22; that number should replace the development result in any external claim."],
        ["RQ7", "How often do cash-flow timing mismatches delay settlement, and how do groups communicate them?", "Cash-flow constraints are almost absent from the corpus and outside product control, yet they separate timing from unwillingness.", "Survey with pay-cycle questions and interviews about how constraints are communicated in advance.", "Colleagues, friends, couples", "If timing mismatches are frequent and openly communicated, a lighter conversation aid may matter more than record features."],
    ]
    s8_blocks.append(_table(
        "Next research plan",
        ["#", "Research question", "Why it matters", "Proposed method", "Segment / channel", "What would change our mind"],
        next_research_rows,
        note="These are proposals for primary research, prioritised so that the biggest unknowns (actual settlement rates, causal links, UPI-first context, label reliability) are addressed first.",
        ctype="method",
    ))
    s8_blocks.append(_bullets([
        "Re-run and publish the benchmark on a fresh unseen sample with independent labelers before quoting any accuracy figure externally.",
        "Use Mode 5 to human-validate a stratified sample of the corpus (timing-labelled items first, then one item per theme) and record disagreements as regression tests.",
        "Ingest additional public sources for the thinnest areas (UPI/India context, cash-flow constraints, families) through Mode 1 · Evidence ingestion (or the guarded ingestion API), keeping source type and URLs traceable.",
        "Configure an LLM provider key only in the environment (never in the browser or database) to exercise the validated refinement layer, and compare its outputs against the deterministic baseline on the same labelled set.",
    ], "method"))

    # ---------------------------------------------------------------- Appendices
    source_rows = [
        [
            s["id"], s.get("platform", ""), truncate(s.get("title", ""), 90), SOURCE_TYPES.get(s.get("source_type", ""), s.get("source_type", "")),
            s.get("published_date", "") or "—", s.get("evidence_count", 0), s.get("url", ""),
            truncate(s.get("notes", ""), 160) or "—",
        ]
        for s in sources
    ]
    appendix_a = {
        "letter": "A",
        "title": "Source ledger",
        "intro": "Every public source used by the engine, with its stable ID, URL, platform, type and the number of evidence items drawn from it. "
                 "Author handles are hashed and never shown.",
        "blocks": [_table("Sources", ["ID", "Platform", "Title", "Type", "Published", "Evidence items", "URL", "Notes"], source_rows, ctype="direct_evidence")],
    }
    evidence_rows = []
    for e in evidence:
        evidence_rows.append([
            e["id"], e["source_id"], e.get("external_id", "") or "—",
            TIMING_CATEGORIES.get(e.get("timing_category", "unclear"), {}).get("short", e.get("timing_category", "")),
            EVIDENCE_TYPES.get(e.get("evidence_type", "unknown"), e.get("evidence_type", "")),
            ", ".join(e.get("theme_labels") or []) or "—",
            e.get("segment", "unknown"),
            "yes" if e.get("human_validated") else "no",
            truncate(e.get("excerpt", ""), 140),
        ])
    appendix_b = {
        "letter": "B",
        "title": "Evidence ledger",
        "intro": "Every evidence item in the loaded corpus, with its final labels (after any human validation) and a short excerpt. "
                 "Full text and automatic analysis are available in Mode 2 · Classification and Mode 5 · Evidence validation. Human validation of labels is not validation of the underlying claim.",
        "blocks": [_table("Evidence", ["ID", "Source", "External ID", "Timing", "Evidence type", "Themes", "Segment", "Human-validated", "Excerpt"], evidence_rows, ctype="direct_evidence")],
    }

    sections = [
        {"id": "executive_summary", "number": 1, "title": "Executive Summary", "blocks": s1_blocks},
        {"id": "objective_scope_method", "number": 2, "title": "Research Objective, Scope & Method", "blocks": s2_blocks},
        {"id": "evidence_base", "number": 3, "title": "Evidence Base & Source Ledger", "blocks": s3_blocks},
        {"id": "ecosystem_landscape", "number": 4, "title": "Ecosystem & Method Landscape", "blocks": s4_blocks},
        {"id": "behavioural_themes", "number": 5, "title": "Behavioural Themes & Pattern Analysis", "blocks": s5_blocks},
        {"id": "settlement_timing", "number": 6, "title": "Settlement Timing Findings", "blocks": s6_blocks},
        {"id": "opportunities", "number": 7, "title": "Opportunity Hypotheses & Prioritisation", "blocks": s7_blocks},
        {"id": "quality_limitations_next", "number": 8, "title": "AI Quality Evaluation, Limitations & Next Research", "blocks": s8_blocks},
    ]
    meta_block = {
        "title": "Shared Expenses: Evidence, Patterns and Opportunity Hypotheses",
        "subtitle": "A traceable research report on what public evidence says about settling shared expenses within seven days",
        "objective": OBJECTIVE,
        "generated_at": generated_at,
        "corpus": corpus,
        "engine": {
            "mode_label": "Deterministic rule-based analyzer (inspectable; optional validated LLM refinement "
                          + ("configured" if provider.get("configured") else "not configured") + ")",
            "llm_configured": bool(provider.get("configured")),
            "generated_at": generated_at,
        },
        "evaluation_id": evaluation.get("evaluation_id") if evaluation else None,
    }
    report = {
        "meta": meta_block,
        "content_type_legend": CT_LEGEND,
        "headline_stats": {
            "evidence_total": corpus["evidence_total"],
            "source_total": corpus["source_total"],
            "discussion_total": corpus["discussion_total"],
            "support_units_total": corpus["support_units_total"],
            "first_hand_units": first_hand_units,
            "timing_clarity_pct": tdist["timing_clarity"]["evidence_pct"],
            "timing_counts": {k: timing_by_key[k]["count"] for k in TIMING_ORDER},
            "top_theme": (theme_patterns[0]["label"] if theme_patterns else None),
            "top_opportunity": (opportunities[0]["title"] if opportunities else None),
            "top_opportunity_index": (opportunities[0]["weighted_index"] if opportunities else None),
            "benchmark_timing_pct": (evaluation["metrics"]["timing_accuracy"]["pct"] if evaluation else None),
        },
        "sections": sections,
        "appendices": [appendix_a, appendix_b],
    }
    report["markdown"] = render_report_markdown(report)
    return report
