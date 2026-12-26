"""Build the public, self-contained AI Evidence Log page.

Inputs (read-only, no network):
  * data/research_corpus.json      - 73 public sources, 2,229 evidence items
  * data/golden_set_results.json   - frozen deterministic analyzer scored on the
                                     22-item author-confirmed golden set
  * data/research_golden_set.json  - only for cross-checking the item count

Output:
  * site/evidence-log.html         - single self-contained file (inline CSS, no JS,
                                     no external assets); host anywhere as static HTML.

Run:  py -X utf8 scripts\\build_evidence_log.py
"""

from __future__ import annotations

import hashlib
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS_PATH = ROOT / "data" / "research_corpus.json"
GOLDEN_PATH = ROOT / "data" / "research_golden_set.json"
RESULTS_PATH = ROOT / "data" / "golden_set_results.json"
OUT_PATH = ROOT / "site" / "evidence-log.html"

THEME_LABELS = {
    "social_discomfort": "Social discomfort",
    "cash_flow_constraints": "Cash-flow constraints",
    "forgetfulness": "Forgetfulness",
    "disagreements": "Disagreements",
    "incorrect_expense_records": "Incorrect expense records",
    "group_expectations": "Group expectations",
    "trust_and_accountability": "Trust and accountability",
    "convenience_and_fewer_transfers": "Convenience and fewer transfers",
    "product_friction": "Product friction",
}
TIMING_FALLBACK = {
    "fast": "Fast (0-1 day)",
    "within_7": "Within 7 days (2-7 days)",
    "after_7": "After 7 days (8+ days)",
    "periodic": "Periodic by design",
    "unclear": "Unclear",
}
OUTCOME_LABELS = {
    "agreement": ("Agreement", "ok", "\u2713"),
    "partial": ("Partial", "warn", "\u25d0"),
    "disagreement": ("Disagreement", "bad", "\u2715"),
    "error": ("Error", "err", "!"),
}
SOURCE_TYPES = {
    "app_store_review": "App-store review",
    "forum_thread": "Forum thread / post",
    "forum_comment": "Forum comment",
    "youtube_comment": "YouTube comment",
    "news_article": "News article",
    "product_blog": "Blog article",
}
FAMILY_ORDER = ["App reviews (India)", "Reddit", "YouTube", "Articles / blogs"]


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def n(value) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return esc(value)


def pct(value) -> str:
    try:
        return f"{float(value):.1f}%"
    except (TypeError, ValueError):
        return "\u2014"


def theme_name(key: str) -> str:
    return THEME_LABELS.get(key, key.replace("_", " ").capitalize())


def themes_html(keys) -> str:
    keys = list(keys or [])
    if not keys:
        return '<span class="muted">None</span>'
    return " ".join(
        f'<span class="chip chip-theme" title="{esc(k)}">{esc(theme_name(k))}</span>' for k in keys
    )


def timing_name(key: str, names: dict) -> str:
    return names.get(key) or TIMING_FALLBACK.get(key, key or "\u2014")


def outcome_badge(outcome: str) -> str:
    label, cls, glyph = OUTCOME_LABELS.get(outcome, (outcome, "warn", "\u2022"))
    return f'<span class="badge badge-{cls}"><span aria-hidden="true">{esc(glyph)}</span> {esc(label)}</span>'


def md_key(key: str) -> str:
    return key.replace("_", " ").capitalize()


def family_of(source_type: str) -> str:
    if source_type == "app_store_review":
        return "App reviews (India)"
    if source_type in ("forum_thread", "forum_comment"):
        return "Reddit"
    if source_type in ("youtube_comment", "youtube_video_comments"):
        return "YouTube"
    return "Articles / blogs"


CSS = """
:root{
  --paper:#faf7f0; --panel:#ffffff; --ink:#1b2a22; --muted:#4b5a52; --line:#d8d2c4;
  --green:#14532d; --green-soft:#e3f0e6; --teal:#0f5c63; --amber:#8a4b08; --amber-soft:#fdf0d8;
  --red:#9a2a1f; --red-soft:#fbe6e1; --blue:#1e3a8a; --blue-soft:#e7ecfb; --purple:#5b2a86; --purple-soft:#f0e7fa;
  --radius:12px; --maxw:1080px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif}
a{color:var(--teal);text-underline-offset:2px}
a:hover{color:var(--green)}
:focus-visible{outline:3px solid var(--blue);outline-offset:2px;border-radius:4px}
.wrap{max-width:var(--maxw);margin:0 auto;padding:0 20px}
header.hero{background:linear-gradient(160deg,#0f3d2a 0%,#134e36 55%,#0f5c63 100%);color:#fff;padding:34px 0 26px}
header.hero .kicker{margin:0 0 8px;font-size:14px;letter-spacing:.12em;text-transform:uppercase;color:#f6c667;font-weight:700}
header.hero h1{margin:0 0 10px;font-size:clamp(1.7rem,3.6vw,2.5rem);line-height:1.15;letter-spacing:-.01em;max-width:26ch}
header.hero .lede{margin:0;max-width:78ch;color:#e9f3ec;font-size:1.05rem}
.hero-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:20px 0 0;padding:0;list-style:none}
.hero-stats li{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);border-radius:10px;padding:10px 12px}
.hero-stats b{display:block;font-size:1.45rem;line-height:1.2;color:#fff}
.hero-stats span{font-size:14px;color:#dcebe0}
.hero .meta{margin:14px 0 0;font-size:14px;color:#c9dfd0}
nav.toc{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
nav.toc ul{display:flex;flex-wrap:wrap;gap:4px 6px;margin:0 auto;padding:8px 20px;max-width:var(--maxw);list-style:none}
nav.toc a{display:inline-block;padding:6px 10px;border-radius:8px;text-decoration:none;font-size:14px;font-weight:600;color:var(--green)}
nav.toc a:hover{background:var(--green-soft)}
main{padding:10px 0 40px}
section{padding:26px 0 6px;scroll-margin-top:64px}
h2{font-size:clamp(1.35rem,2.4vw,1.8rem);line-height:1.2;margin:0 0 6px;letter-spacing:-.01em}
h3{font-size:1.15rem;margin:22px 0 8px}
h4{font-size:1rem;margin:0 0 6px}
p{margin:8px 0}
.sub{color:var(--muted);max-width:82ch}
.muted{color:var(--muted)}
.small{font-size:14px}
.mono{font-family:"Cascadia Mono",Consolas,"Courier New",monospace;font-size:.88em}
.callout{border-radius:var(--radius);padding:14px 16px;margin:14px 0;border:1px solid var(--line);background:var(--panel)}
.callout h3{margin:0 0 6px;font-size:1.02rem}
.callout.warn{background:var(--amber-soft);border-color:#e3bf7a}
.callout.info{background:var(--blue-soft);border-color:#b9c6ef}
.callout.ok{background:var(--green-soft);border-color:#a9cdb4}
.callout ul{margin:6px 0 0;padding-left:20px}
.callout li{margin:4px 0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:12px 14px}
.stat b{display:block;font-size:1.55rem;line-height:1.15;color:var(--green)}
.stat span{font-size:14px;color:var(--muted)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px;margin:12px 0}
.grid-2{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px}
.table-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:var(--radius);background:var(--panel);margin:10px 0}
table{border-collapse:collapse;width:100%;font-size:15px}
caption{caption-side:top;text-align:left;padding:10px 12px 6px;font-weight:700;color:var(--ink)}
th,td{padding:8px 11px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
thead th{background:#f1ede2;font-size:14px;letter-spacing:.01em;white-space:nowrap}
tbody tr:last-child td{border-bottom:0}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tfoot td{font-weight:700;background:#f7f4ec}
.chip{display:inline-block;padding:2px 8px;border-radius:999px;font-size:13.5px;line-height:1.45;border:1px solid transparent;white-space:nowrap;margin:1px 2px 1px 0}
.chip-theme{background:#eef2f7;border-color:#c9d4e2;color:#1f3350}
.chip-neutral{background:#f1ede2;border-color:var(--line);color:var(--ink)}
.badge{display:inline-flex;align-items:center;gap:4px;padding:2px 9px;border-radius:999px;font-size:13.5px;font-weight:700;white-space:nowrap}
.badge-ok{background:var(--green-soft);color:var(--green);border:1px solid #9cc7a9}
.badge-warn{background:var(--amber-soft);color:var(--amber);border:1px solid #dfba72}
.badge-bad{background:var(--red-soft);color:var(--red);border:1px solid #e3a79e}
.badge-err{background:var(--purple-soft);color:var(--purple);border:1px solid #c9aee6}
.metric-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:14px 0}
.metric{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:13px 14px}
.metric .k{font-size:13.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:700}
.metric .v{font-size:1.65rem;font-weight:800;line-height:1.2;color:var(--green);margin-top:2px}
.metric .d{font-size:14px;color:var(--muted)}
.bar{display:flex;height:14px;border-radius:999px;overflow:hidden;margin:8px 0 6px;border:1px solid var(--line)}
.bar span{display:block}
.seg-ok{background:#2f7d4f}.seg-warn{background:#d99a2b}.seg-bad{background:#c0453a}
.legend{display:flex;flex-wrap:wrap;gap:6px 14px;list-style:none;padding:0;margin:6px 0 0;font-size:14px}
.legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
table.matrix td{text-align:center;font-variant-numeric:tabular-nums}
table.matrix th[scope=row]{white-space:nowrap}
table.matrix td.diag{background:var(--green-soft);font-weight:700}
table.matrix td.off{background:var(--red-soft);color:var(--red);font-weight:700}
table.matrix td.zero{color:#8a938d}
table.matrix tfoot td,table.matrix tfoot th{background:#f7f4ec;font-weight:700}
details.item{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);margin:8px 0;padding:0}
details.item>summary{cursor:pointer;padding:11px 14px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 10px;list-style:none}
details.item>summary::-webkit-details-marker{display:none}
details.item>summary::before{content:"\\25B8";font-size:14px;color:var(--muted);display:inline-block;transition:transform .15s ease}
details.item[open]>summary::before{transform:rotate(90deg)}
details.item>summary .gid{font-weight:800;min-width:2.6em}
details.item>summary .sumtext{color:var(--muted);font-size:14.5px;flex:1 1 320px}
details.item .body{padding:2px 16px 14px;border-top:1px solid var(--line)}
details.ledger{background:var(--panel);border:1px solid var(--line);border-radius:var(--radius);padding:0;margin:12px 0}
details.ledger>summary{cursor:pointer;padding:11px 14px;font-weight:700;color:var(--green)}
details.ledger .pad{padding:0 14px 12px}
blockquote{margin:10px 0;padding:10px 14px;border-left:4px solid var(--teal);background:#f4f8f8;border-radius:0 8px 8px 0;overflow-wrap:anywhere}
blockquote p{margin:0}
.label-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:8px 0}
.label-grid div{background:#f7f4ec;border:1px solid var(--line);border-radius:8px;padding:7px 10px}
.label-grid dt{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700}
.label-grid dd{margin:2px 0 0;font-weight:600}
.correct-card{border:1px solid var(--line);border-radius:var(--radius);background:var(--panel);margin:16px 0;overflow:hidden}
.correct-card .head{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:13px 16px;background:#f1ede2;border-bottom:1px solid var(--line)}
.correct-card .head .rank{font-weight:800;color:var(--red)}
.correct-card .pad{padding:14px 16px}
.side-by-side{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin:10px 0}
.panel-ai,.panel-gold{border:1px solid var(--line);border-radius:10px;padding:12px 13px}
.panel-ai{background:var(--red-soft);border-color:#e3a79e}
.panel-gold{background:var(--green-soft);border-color:#9cc7a9}
.panel-ai h4,.panel-gold h4{margin:0 0 8px}
.panel-ai dl,.panel-gold dl{margin:0}
.panel-ai dt,.panel-gold dt{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:700;margin-top:8px}
.panel-ai dd,.panel-gold dd{margin:2px 0 0}
ul.clean{margin:6px 0;padding-left:20px}
ul.clean li{margin:4px 0}
.kv{display:grid;grid-template-columns:minmax(170px,230px) 1fr;gap:4px 14px;font-size:15px}
.kv dt{font-weight:700;color:var(--muted)}
.kv dd{margin:0;overflow-wrap:anywhere}
footer{border-top:1px solid var(--line);background:#f1ede2;padding:20px 0 30px;color:var(--muted);font-size:14.5px}
.totop{font-size:14px}
@media (max-width:640px){
  .wrap{padding:0 14px}
  nav.toc ul{padding:6px 14px}
  .kv{grid-template-columns:1fr}
  th,td{padding:7px 8px}
}
@media print{
  nav.toc{position:static}
  body{background:#fff}
}
"""


def load() -> tuple[dict, dict, dict]:
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    items = golden.get("items") or golden.get("examples") or []
    per_item = results.get("per_item") or []
    if len(per_item) != len(items):
        raise SystemExit(
            f"Golden set / results mismatch: {len(items)} golden items vs {len(per_item)} evaluated items"
        )
    return corpus, golden, results


def sources_section(corpus: dict) -> str:
    meta = corpus["metadata"]
    items = corpus["evidence"]
    sources = corpus["sources"]
    ids = [i.get("published_date") for i in items if i.get("published_date")]
    date_min, date_max = min(ids), max(ids)
    included = meta.get("included_counts", {})
    raw_total = meta.get("raw_counts", {}).get("total_fetched_items", 9080)
    contrib_by_src = Counter(i["source_id"] for i in items)
    contributing = sum(1 for s in sources if contrib_by_src.get(s["id"], 0) > 0)

    # Family table (source ledger + contributing sources + items)
    fam_sources = Counter()
    fam_contrib = Counter()
    fam_items = Counter()
    for s in sources:
        fam = family_of(s.get("source_type", ""))
        fam_sources[fam] += 1
        if contrib_by_src.get(s["id"], 0) > 0:
            fam_contrib[fam] += 1
    for i in items:
        fam_items[family_of(i.get("source_type", ""))] += 1
    covers = {
        "App reviews (India)": "Apple App Store (India storefront) and Google Play (India) public reviews for Splitwise, Google Pay and PhonePe.",
        "Reddit": "Public logged-out threads discovered via public search in Indian communities and related finance/product subreddits (posts + rendered comments).",
        "YouTube": "Public top-level comments on purposefully selected India-relevant videos about splitting expenses.",
        "Articles / blogs": "Indian news articles and commercial product/competitor blog paragraphs (secondary sources, never counted as first-hand).",
    }
    fam_rows = []
    for fam in FAMILY_ORDER:
        fam_rows.append(
            "<tr>"
            f"<td><strong>{esc(fam)}</strong></td>"
            f'<td class="num">{n(fam_sources.get(fam, 0))}</td>'
            f'<td class="num">{n(fam_contrib.get(fam, 0))}</td>'
            f'<td class="num">{n(fam_items.get(fam, 0))}</td>'
            f"<td>{esc(covers[fam])}</td>"
            "</tr>"
        )

    type_rows = []
    for stype, count in sorted(included.get("by_source_type", {}).items(), key=lambda kv: -kv[1]):
        type_rows.append(
            f"<tr><td>{esc(SOURCE_TYPES.get(stype, stype))} <span class=\"mono muted\">{esc(stype)}</span></td>"
            f'<td class="num">{n(count)}</td></tr>'
        )

    scope_rows = []
    scope_names = {
        "splitwise": "Mentions or is about Splitwise",
        "product_agnostic": "Product-agnostic (no product named)",
        "gpay": "Mentions or is about Google Pay",
        "multi_product": "Mentions more than one product",
        "phonepe": "Mentions or is about PhonePe",
    }
    for scope, count in sorted(included.get("by_product_scope", {}).items(), key=lambda kv: -kv[1]):
        scope_rows.append(
            f"<tr><td>{esc(scope_names.get(scope, scope))} <span class=\"mono muted\">{esc(scope)}</span></td>"
            f'<td class="num">{n(count)}</td></tr>'
        )

    # Full source ledger
    ledger_rows = []
    for s in sorted(sources, key=lambda x: x["id"]):
        c = contrib_by_src.get(s["id"], 0)
        ledger_rows.append(
            "<tr>"
            f'<td class="mono">{esc(s["id"])}</td>'
            f"<td>{esc(s.get('platform', ''))}</td>"
            f"<td>{esc(s.get('title', '') or '')}</td>"
            f"<td>{esc(s.get('source_type', ''))}</td>"
            f"<td>{esc(s.get('published_date', '') or '\u2014')}</td>"
            f'<td class="num">{n(c)}</td>'
            f'<td><a href="{esc(s.get("url", ""))}" target="_blank" rel="noopener noreferrer" title="{esc(s.get("url", ""))}">Open source <span aria-hidden="true">\u2197</span></a></td>'
            "</tr>"
        )

    cautions = "".join(f"<li>{esc(c)}</li>" for c in meta.get("cautions", []))
    access = "".join(f"<li>{esc(a)}</li>" for a in meta.get("access_notes", []))

    return f"""
<section id="sources" aria-labelledby="sources-h">
  <div class="wrap">
    <h2 id="sources-h">1. Sources and volume</h2>
    <p class="sub">The research corpus is a <strong>convenience / purposeful sample</strong> of public Indian shared-expense content, built on {esc(meta.get("built_at", "2026-12-24"))}. Every included item has a source ID (<span class="mono">RSxxx</span>), an evidence ID (<span class="mono">RE-xxxxxxxx</span>) and a public URL. Public text is verbatim after PII redaction; author handles are irreversibly hashed and raw handles are never stored.</p>

    <div class="stats" role="list">
      <div class="stat" role="listitem"><b>{n(raw_total)}</b><span>raw items fetched / captured</span></div>
      <div class="stat" role="listitem"><b>{n(len(items))}</b><span>included evidence items</span></div>
      <div class="stat" role="listitem"><b>{n(len(sources))}</b><span>sources in ledger ({n(contributing)} contributing)</span></div>
      <div class="stat" role="listitem"><b>{n(included.get("by_evidence_tier", {}).get("first_hand_public", 0))}</b><span>first-hand public items (vs {n(included.get("by_evidence_tier", {}).get("secondary_source", 0))} secondary)</span></div>
      <div class="stat" role="listitem"><b>{esc(date_min)} \u2192 {esc(date_max)}</b><span>published-date range of included items</span></div>
      <div class="stat" role="listitem"><b>{n(included.get("by_product_scope", {}).get("splitwise", 0))}</b><span>items mentioning / about Splitwise</span></div>
    </div>

    <h3>Where the evidence comes from</h3>
    <div class="table-wrap">
      <table>
        <caption>Source families: sources, contributing sources and included items</caption>
        <thead><tr><th scope="col">Family</th><th scope="col" class="num">Sources in ledger</th><th scope="col" class="num">Contributing \u22651 item</th><th scope="col" class="num">Included items</th><th scope="col">What it covers</th></tr></thead>
        <tbody>{''.join(fam_rows)}</tbody>
        <tfoot><tr><td>Total</td><td class="num">{n(len(sources))}</td><td class="num">{n(contributing)}</td><td class="num">{n(len(items))}</td><td>Convenience sample, not representative of any market</td></tr></tfoot>
      </table>
    </div>

    <div class="grid-2">
      <div class="table-wrap">
        <table>
          <caption>Included items by source type</caption>
          <thead><tr><th scope="col">Source type</th><th scope="col" class="num">Items</th></tr></thead>
          <tbody>{''.join(type_rows)}</tbody>
          <tfoot><tr><td>Total</td><td class="num">{n(len(items))}</td></tr></tfoot>
        </table>
      </div>
      <div class="table-wrap">
        <table>
          <caption>Included items by product scope (mention-based, not a usage measure)</caption>
          <thead><tr><th scope="col">Product scope</th><th scope="col" class="num">Items</th></tr></thead>
          <tbody>{''.join(scope_rows)}</tbody>
          <tfoot><tr><td>Total</td><td class="num">{n(len(items))}</td></tr></tfoot>
        </table>
      </div>
    </div>

    <div class="callout warn">
      <h3>Collection cautions (read before quoting any count)</h3>
      <ul>{cautions}</ul>
    </div>

    <details class="ledger">
      <summary>Full source ledger \u2014 all {n(len(sources))} sources with public URLs and included-item counts</summary>
      <div class="pad table-wrap">
        <table>
          <caption>Source ledger (sorted by source ID)</caption>
          <thead><tr><th scope="col">ID</th><th scope="col">Platform</th><th scope="col">Title</th><th scope="col">Type</th><th scope="col">Published</th><th scope="col" class="num">Items</th><th scope="col">URL</th></tr></thead>
          <tbody>{''.join(ledger_rows)}</tbody>
        </table>
      </div>
    </details>

    <details class="ledger">
      <summary>How collection and screening worked</summary>
      <div class="pad">
        <p class="small"><strong>Method.</strong> {esc(meta.get("method", ""))}</p>
        <p class="small"><strong>Access notes.</strong></p>
        <ul class="clean small">{access}</ul>
        <p class="small"><strong>Keyword screening.</strong> {esc(meta.get("screening", {}).get("warning", ""))}</p>
        <p class="small muted">The engine demo also ships a separate 66-item seed corpus from 28 public sources (Hacker News threads, Reddit excerpts, App Store review feeds, Splitwise help docs and one UX case study); it is kept apart from this research corpus.</p>
      </div>
    </details>
    <p class="totop"><a href="#top">\u2191 Back to top</a></p>
  </div>
</section>
"""


def golden_section(results: dict) -> str:
    meta = results["metadata"]
    summary = results["summary"]
    per_item = results["per_item"]
    matrix = results["timing_confusion_matrix"]
    names = matrix.get("label_names") or {}
    labels = matrix.get("labels") or []
    rows_gold = matrix.get("rows_gold") or {}
    row_totals = matrix.get("row_totals") or {}
    col_totals = matrix.get("col_totals") or {}
    theme_metrics = results["theme_metrics"]
    micro = theme_metrics["micro"]
    per_theme = theme_metrics["per_theme"]
    capture = results.get("theme_capture") or {}
    outcomes = summary["outcomes"]
    opct = summary["outcome_pct"]
    total = summary["n"]

    # Metric cards
    cards = f"""
    <div class="metric-grid">
      <div class="metric"><div class="k">Timing agreement</div><div class="v">{summary['timing']['correct']}/{summary['timing']['n']} \u00b7 {pct(summary['timing']['pct'])}</div><div class="d">Wilson 95% CI {pct(summary['timing']['ci95']['low_pct'])}\u2013{pct(summary['timing']['ci95']['high_pct'])}</div></div>
      <div class="metric"><div class="k">Evidence-type agreement</div><div class="v">{summary['evidence_type']['correct']}/{summary['evidence_type']['n']} \u00b7 {pct(summary['evidence_type']['pct'])}</div><div class="d">Wilson 95% CI {pct(summary['evidence_type']['ci95']['low_pct'])}\u2013{pct(summary['evidence_type']['ci95']['high_pct'])}</div></div>
      <div class="metric"><div class="k">Theme set exact match</div><div class="v">{summary['themes_exact']['correct']}/{summary['themes_exact']['n']} \u00b7 {pct(summary['themes_exact']['pct'])}</div><div class="d">Wilson 95% CI {pct(summary['themes_exact']['ci95']['low_pct'])}\u2013{pct(summary['themes_exact']['ci95']['high_pct'])}</div></div>
      <div class="metric"><div class="k">Theme capture (micro)</div><div class="v">F1 {pct(micro['f1_pct'])}</div><div class="d">P {pct(micro['precision_pct'])} \u00b7 R {pct(micro['recall_pct'])}<br>tp {micro['tp']} \u00b7 fp {micro['fp']} \u00b7 fn {micro['fn']} \u00b7 {micro['n_theme_labels']} gold labels</div></div>
      <div class="metric"><div class="k">Macro theme Jaccard</div><div class="v">{pct(summary['macro_jaccard_pct'])}</div><div class="d">Overlap: {summary['theme_overlap']['exact']} exact \u00b7 {summary['theme_overlap']['partial']} partial \u00b7 {summary['theme_overlap']['disjoint']} disjoint</div></div>
      <div class="metric"><div class="k">Outcome</div><div class="v">{outcomes['agreement']} / {outcomes['partial']} / {outcomes['disagreement']} / {outcomes['error']}</div><div class="d">Agreement / partial / disagreement / error</div></div>
    </div>
    """

    # Stacked outcome bar
    def seg(count, cls):
        w = (100.0 * count / total) if total else 0
        return f'<span class="{cls}" style="width:{w:.2f}%"></span>'

    outcome_bar = (
        '<div class="bar" role="img" aria-label="Outcome split: '
        f"{outcomes['agreement']} agreement, {outcomes['partial']} partial, {outcomes['disagreement']} disagreement, {outcomes['error']} error\">"
        + seg(outcomes["agreement"], "seg-ok")
        + seg(outcomes["partial"], "seg-warn")
        + seg(outcomes["disagreement"], "seg-bad")
        + seg(outcomes["error"], "seg-err")
        + "</div>"
        + '<ul class="legend">'
        + f'<li><i class="seg-ok" style="background:#2f7d4f"></i>Agreement {outcomes["agreement"]} ({pct(opct["agreement"])})</li>'
        + f'<li><i style="background:#d99a2b"></i>Partial {outcomes["partial"]} ({pct(opct["partial"])})</li>'
        + f'<li><i style="background:#c0453a"></i>Disagreement {outcomes["disagreement"]} ({pct(opct["disagreement"])})</li>'
        + f'<li><i style="background:#7c4db0"></i>Error {outcomes["error"]} ({pct(opct["error"])})</li>'
        + "</ul>"
    )

    # By-selection table
    sel_rows = []
    for b in results.get("by_selection", []):
        o = b["outcomes"]
        sel_rows.append(
            "<tr>"
            f"<th scope=\"row\">{esc(b['label'])}</th>"
            f'<td class="num">{b["n"]}</td>'
            f'<td class="num">{b["timing"]["correct"]}/{b["timing"]["n"]} ({pct(b["timing"]["pct"])})</td>'
            f'<td class="num">{b["evidence_type"]["correct"]}/{b["evidence_type"]["n"]} ({pct(b["evidence_type"]["pct"])})</td>'
            f'<td class="num">{b["themes_exact"]["correct"]}/{b["themes_exact"]["n"]} ({pct(b["themes_exact"]["pct"])})</td>'
            f'<td class="num">{o["agreement"]} / {o["partial"]} / {o["disagreement"]} / {o["error"]}</td>'
            f'<td class="num">{pct(b.get("macro_jaccard_pct"))}</td>'
            "</tr>"
        )
    # All 22 row
    sel_rows.append(
        "<tr>"
        '<th scope="row">All 22</th>'
        f'<td class="num">{total}</td>'
        f'<td class="num">{summary["timing"]["correct"]}/{total} ({pct(summary["timing"]["pct"])})</td>'
        f'<td class="num">{summary["evidence_type"]["correct"]}/{total} ({pct(summary["evidence_type"]["pct"])})</td>'
        f'<td class="num">{summary["themes_exact"]["correct"]}/{total} ({pct(summary["themes_exact"]["pct"])})</td>'
        f'<td class="num">{outcomes["agreement"]} / {outcomes["partial"]} / {outcomes["disagreement"]} / {outcomes["error"]}</td>'
        f'<td class="num">{pct(summary["macro_jaccard_pct"])}</td>'
        "</tr>"
    )

    # Confusion matrix
    head_cells = "".join(f'<th scope="col" class="num">{esc(timing_name(l, names))}</th>' for l in labels)
    body_rows = []
    for g in labels:
        cells = []
        for p in labels:
            v = rows_gold.get(g, {}).get(p, 0)
            cls = "diag" if g == p else ("off" if v else "zero")
            mark = " \u2713" if (g == p and v) else (" \u2717" if (g != p and v) else "")
            cells.append(f'<td class="{cls}">{v}{mark}</td>')
        body_rows.append(
            f'<tr><th scope="row">{esc(timing_name(g, names))}</th>{"".join(cells)}'
            f'<td class="num"><strong>{row_totals.get(g, sum(rows_gold.get(g, {}).values()))}</strong></td></tr>'
        )
    foot_cells = "".join(f"<td class=\"num\">{col_totals.get(p, 0)}</td>" for p in labels)
    matrix_html = f"""
    <div class="table-wrap">
      <table class="matrix">
        <caption>Timing confusion matrix \u2014 rows are author-confirmed gold labels, columns are engine predictions \u2713 correct, \u2717 misclassified</caption>
        <thead><tr><th scope="col">Gold \u2193 / Engine \u2192</th>{head_cells}<th scope="col" class="num">Gold total</th></tr></thead>
        <tbody>{''.join(body_rows)}</tbody>
        <tfoot><tr><th scope="row">Engine total</th>{foot_cells}<td class="num">{matrix.get("correct", summary["timing"]["correct"])} correct</td></tr></tfoot>
      </table>
    </div>
    """

    # Theme capture table
    theme_rows = []
    for t in per_theme:
        key = t["theme"]
        cap = capture.get(key, {})
        def ids(lst):
            return ", ".join(lst) if lst else "\u2014"
        theme_rows.append(
            "<tr>"
            f"<th scope=\"row\">{esc(t.get('label') or theme_name(key))} <span class=\"mono muted\">{esc(key)}</span></th>"
            f'<td class="num">{t["gold"]}</td><td class="num">{t["predicted"]}</td>'
            f'<td class="num">{t["tp"]}</td><td class="num">{t["fp"]}</td><td class="num">{t["fn"]}</td>'
            f'<td class="num">{pct(t["precision_pct"])}</td><td class="num">{pct(t["recall_pct"])}</td>'
            f"<td class=\"small\">Gold: {esc(ids(cap.get('gold_ids', [])))}<br>Missed: {esc(ids(cap.get('missed_ids', [])))}<br>False positives: {esc(ids(cap.get('false_positive_ids', [])))}</td>"
            "</tr>"
        )

    # Per-item compact table (in file order: random then targeted)
    compact_rows = []
    for it in per_item:
        compact_rows.append(
            "<tr>"
            f'<td class="mono"><a href="#item-{esc(it["id"])}"><strong>{esc(it["id"])}</strong></a></td>'
            f"<td>{'Random' if it['selection'] == 'stratified_random' else 'Targeted'}</td>"
            f"<td>{esc(it.get('difficulty', ''))}</td>"
            f"<td>{esc(timing_name(it['gold']['timing_category'], names))}</td>"
            f"<td>{esc(timing_name(it['engine']['timing_category'], names))}</td>"
            f"<td>{esc(it['gold']['evidence_type'])} \u2192 {esc(it['engine']['evidence_type'])}</td>"
            f"<td>{'Exact' if it.get('themes_match') else 'Differs'}</td>"
            f"<td>{outcome_badge(it['outcome'])}</td>"
            "</tr>"
        )

    # Per-item detail cards
    item_cards = []
    for it in per_item:
        gold = it["gold"]
        engine = it["engine"]
        issues = it.get("issues") or []
        diff_bits = []
        if not it.get("timing_match"):
            diff_bits.append(
                f"timing: gold <strong>{esc(gold['timing_category'])}</strong> vs engine <strong>{esc(engine['timing_category'])}</strong>"
            )
        if not it.get("evidence_type_match"):
            diff_bits.append(f"evidence type: gold {esc(gold['evidence_type'])} vs engine {esc(engine['evidence_type'])}")
        if not it.get("themes_match"):
            diff_bits.append("theme set differs")
        sumtext = " \u00b7 ".join(diff_bits) if diff_bits else "All fields match"
        # gold rationale
        gr = []
        for key, lab in (
            ("timing_rationale", "Timing rationale"),
            ("evidence_type_rationale", "Evidence-type rationale"),
            ("theme_rationale", "Theme rationale"),
            ("notes", "Review note"),
        ):
            if gold.get(key):
                gr.append(f"<li><strong>{lab}:</strong> {esc(gold[key])}</li>")
        # engine details
        eng_extra = []
        if engine.get("timing_evidence"):
            eng_extra.append(f"<li><strong>Timing quote:</strong> \u201c{esc(engine['timing_evidence'])}\u201d</li>")
        if engine.get("timing_basis"):
            eng_extra.append(f"<li><strong>Timing basis:</strong> <span class=\"mono\">{esc(engine['timing_basis'])}</span></li>")
        if engine.get("evidence_type_basis"):
            eng_extra.append(f"<li><strong>Evidence-type basis:</strong> <span class=\"mono\">{esc(engine['evidence_type_basis'])}</span></li>")
        if engine.get("theme_evidence"):
            bits = []
            for k, v in engine["theme_evidence"].items():
                vv = ", ".join(f"\u201c{x}\u201d" for x in (v if isinstance(v, list) else [v]))
                bits.append(f"{esc(theme_name(k))}: {esc(vv)}")
            eng_extra.append(f"<li><strong>Theme cues:</strong> {'; '.join(bits)}</li>")
        if engine.get("unsettled"):
            eng_extra.append("<li><strong>Unsettled flag:</strong> yes</li>")
        if engine.get("confidence") is not None:
            eng_extra.append(f"<li><strong>Confidence:</strong> {esc(engine['confidence'])}</li>")
        if issues:
            eng_extra.append(f"<li><strong>Mismatch fields:</strong> <span class=\"mono\">{esc(', '.join(issues))}</span></li>")
        item_cards.append(
            f"""
<details class="item" id="item-{esc(it['id'])}">
  <summary>
    <span class="gid mono">{esc(it['id'])}</span>
    {outcome_badge(it['outcome'])}
    <span class="chip chip-neutral">{'Random draw' if it['selection'] == 'stratified_random' else 'Targeted'} \u00b7 {esc(it.get('difficulty', ''))}</span>
    <span class="chip chip-neutral">Timing: gold {esc(gold['timing_category'])} \u2192 engine {esc(engine['timing_category'])}</span>
    <span class="sumtext">{esc(sumtext)}</span>
  </summary>
  <div class="body">
    <blockquote><p>{esc(it['text'])}</p></blockquote>
    <p class="small muted">Evidence <span class="mono">{esc(it['evidence_id'])}</span> \u00b7 Source <span class="mono">{esc(it['source_id'])}</span> \u00b7 {esc(SOURCE_TYPES.get(it.get('source_type', ''), it.get('source_type', '')))} \u00b7 published {esc(it.get('published_date') or 'unknown')} \u00b7 <a href="{esc(it['url'])}" target="_blank" rel="noopener noreferrer">Open public source <span aria-hidden="true">\u2197</span></a></p>
    <div class="grid-2">
      <div>
        <h4>Author-confirmed gold label <span class="muted small">(AI-drafted, confirmed as drafted)</span></h4>
        <dl class="label-grid">
          <div><dt>Timing</dt><dd>{esc(timing_name(gold['timing_category'], names))} <span class="mono muted">{esc(gold['timing_category'])}</span></dd></div>
          <div><dt>Evidence type</dt><dd>{esc(gold['evidence_type'])}</dd></div>
          <div><dt>Themes</dt><dd>{themes_html(gold.get('themes'))}</dd></div>
        </dl>
        <ul class="clean small">{''.join(gr)}</ul>
      </div>
      <div>
        <h4>Engine output <span class="muted small">(frozen deterministic analyzer)</span></h4>
        <dl class="label-grid">
          <div><dt>Timing</dt><dd>{esc(timing_name(engine['timing_category'], names))} <span class="mono muted">{esc(engine['timing_category'])}</span></dd></div>
          <div><dt>Evidence type</dt><dd>{esc(engine['evidence_type'])}</dd></div>
          <div><dt>Themes</dt><dd>{themes_html(engine.get('themes'))}</dd></div>
        </dl>
        <ul class="clean small">{''.join(eng_extra)}</ul>
      </div>
    </div>
  </div>
</details>"""
        )

    return f"""
<section id="golden" aria-labelledby="golden-h">
  <div class="wrap">
    <h2 id="golden-h">2. Golden set evaluation \u2014 22 author-confirmed items</h2>
    <p class="sub">The golden set is the hold-out quality check on real Splitwise-scoped public evidence, separate from the engine's bundled benchmark. It has <strong>22 items: 13 stratified-random + 9 targeted</strong> (targeted items add timing classes the random draw did not contain, plus decoys). The engine was frozen before the set was drawn and was not tuned on it.</p>

    <div class="callout warn">
      <h3>Label disclosure \u2014 state this whenever the numbers are quoted</h3>
      <p class="small" style="margin-top:0">{esc(meta.get('status', ''))}</p>
      <ul class="small">
        <li><strong>Label source:</strong> <span class="mono">{esc(meta.get('label_source', 'author_confirmed_ai_drafts'))}</span> \u00b7 author confirmed {esc(meta.get('author_verified_at', ''))}.</li>
        <li><strong>Single labeler:</strong> no independent second annotator and no inter-annotator agreement; the confirmation is not blind hand-labelling from scratch.</li>
        <li><strong>Small, non-probability sample:</strong> descriptive only. 15 of 22 gold timing labels are <span class="mono">unclear</span> and all 13 random items are <span class="mono">unclear</span>, so the overall timing figure is dominated by correct restraint on absent timing. The 9 targeted items are not random.</li>
        <li><strong>Engine:</strong> <span class="mono">{esc(meta.get('engine_mode', 'deterministic_heuristic'))}</span>, <span class="mono">use_llm={str(meta.get('use_llm', False)).lower()}</span>, LLM calls {esc(meta.get('llm_calls', 0))}; results not persisted to the engine database. No LLM was used for this evaluation.</li>
      </ul>
    </div>

    <h3>Headline results</h3>
    {cards}
    {outcome_bar}

    <h3>Results by selection (always reported separately)</h3>
    <div class="table-wrap">
      <table>
        <caption>Random 13, targeted 9 and all 22</caption>
        <thead><tr><th scope="col">Set</th><th scope="col" class="num">n</th><th scope="col" class="num">Timing match</th><th scope="col" class="num">Evidence-type match</th><th scope="col" class="num">Themes exact set</th><th scope="col" class="num">Agree / partial / disagree / error</th><th scope="col" class="num">Macro theme Jaccard</th></tr></thead>
        <tbody>{''.join(sel_rows)}</tbody>
      </table>
    </div>
    <p class="small muted">Wilson 95% intervals and the full per-class breakdown are in the evaluation report. With n = 22 these intervals are wide and do not remove sampling bias.</p>

    <h3>Timing confusion matrix</h3>
    {matrix_html}

    <h3>Theme capture by theme</h3>
    <div class="table-wrap">
      <table>
        <caption>Theme-level counts (tiny per-theme n: read as descriptive only)</caption>
        <thead><tr><th scope="col">Theme</th><th scope="col" class="num">Gold n</th><th scope="col" class="num">Predicted n</th><th scope="col" class="num">TP</th><th scope="col" class="num">FP</th><th scope="col" class="num">FN</th><th scope="col" class="num">Precision</th><th scope="col" class="num">Recall</th><th scope="col">Item IDs</th></tr></thead>
        <tbody>{''.join(theme_rows)}</tbody>
        <tfoot><tr><td colspan="8">Micro-averaged over (example, theme) pairs (empty theme sets count as correct when the engine also predicts none)</td><td class="num">F1 {pct(micro['f1_pct'])}</td></tr></tfoot>
      </table>
    </div>

    <h3>All 22 items at a glance</h3>
    <div class="table-wrap">
      <table>
        <caption>Per-item outcome (click an ID to open the item card below)</caption>
        <thead><tr><th scope="col">ID</th><th scope="col">Selection</th><th scope="col">Difficulty</th><th scope="col">Gold timing</th><th scope="col">Engine timing</th><th scope="col">Evidence type gold \u2192 engine</th><th scope="col">Themes</th><th scope="col">Outcome</th></tr></thead>
        <tbody>{''.join(compact_rows)}</tbody>
      </table>
    </div>

    <h3>Item-by-item evidence</h3>
    <p class="small muted">Each card shows the verbatim public excerpt, its public source link, the author-confirmed label (with rationales), the frozen engine output (with the quote or cue behind it) and the outcome. Outcome precedence: error &gt; disagreement (timing differs) &gt; partial (timing agrees, evidence type and/or themes differ) &gt; agreement.</p>
    {''.join(item_cards)}
    <p class="totop"><a href="#top">\u2191 Back to top</a></p>
  </div>
</section>
"""


def corrected_section(results: dict) -> str:
    cards = results.get("evidence_log_candidates") or []
    names = (results.get("timing_confusion_matrix") or {}).get("label_names") or {}
    out = []
    for card in cards:
        ai = card.get("ai_output") or {}
        corrected = card.get("corrected_output") or {}
        rationale = card.get("rationale") or {}
        rat_items = "".join(f"<li><strong>{esc(md_key(k))}:</strong> {esc(v)}</li>" for k, v in rationale.items())
        same_type = ai.get("evidence_type") == corrected.get("evidence_type")
        same_themes = sorted(ai.get("themes") or []) == sorted(corrected.get("themes") or [])
        type_note = " <span class=\"small muted\">(unchanged)</span>" if same_type else ""
        theme_note = " <span class=\"small muted\">(unchanged)</span>" if same_themes else ""
        out.append(
            f"""
<article class="correct-card" id="card-{esc(card['id'])}" aria-labelledby="card-h-{esc(card['id'])}">
  <div class="head">
    <span class="rank">Corrected output #{esc(card['rank'])}</span>
    <span class="badge badge-bad"><span aria-hidden="true">\u2715</span> Timing disagreement</span>
    <span class="mono"><strong>{esc(card['id'])}</strong></span>
    <span class="mono muted">{esc(card['evidence_id'])} \u00b7 {esc(card['source_id'])}</span>
    <span class="muted small">published {esc(card.get('published_date') or 'unknown')}</span>
  </div>
  <div class="pad">
    <blockquote><p>{esc(card.get('text', ''))}</p></blockquote>
    <p class="small muted"><a href="{esc(card.get('url', ''))}" target="_blank" rel="noopener noreferrer">Open public source <span aria-hidden="true">\u2197</span></a> \u00b7 kind: <span class="mono">{esc(card.get('kind', ''))}</span></p>
    <div class="side-by-side">
      <div class="panel-ai">
        <h4><span aria-hidden="true">\u2715</span> AI output \u2014 rejected</h4>
        <dl>
          <dt>Engine</dt><dd>{esc(ai.get('engine', 'deterministic analyzer (frozen; no LLM)'))}</dd>
          <dt>Timing (predicted)</dt><dd><strong>{esc(timing_name(ai.get('timing_category', ''), names))}</strong> <span class="mono muted">{esc(ai.get('timing_category', ''))}</span></dd>
          <dt>Timing basis</dt><dd><span class="mono">{esc(ai.get('timing_basis', ''))}</span>{' \u2014 quote: \u201c' + esc(ai.get('timing_evidence', '')) + '\u201d' if ai.get('timing_evidence') else ''}</dd>
          <dt>Evidence type</dt><dd>{esc(ai.get('evidence_type', ''))}{type_note}</dd>
          <dt>Themes</dt><dd>{themes_html(ai.get('themes'))}{theme_note}</dd>
        </dl>
      </div>
      <div class="panel-gold">
        <h4><span aria-hidden="true">\u2713</span> Corrected output \u2014 author-confirmed</h4>
        <dl>
          <dt>Timing (gold)</dt><dd><strong>{esc(timing_name(corrected.get('timing_category', ''), names))}</strong> <span class="mono muted">{esc(corrected.get('timing_category', ''))}</span></dd>
          <dt>Evidence type</dt><dd>{esc(corrected.get('evidence_type', ''))}{type_note}</dd>
          <dt>Themes</dt><dd>{themes_html(corrected.get('themes'))}{theme_note}</dd>
        </dl>
      </div>
    </div>
    <h4>What was wrong</h4>
    <p>{esc(card.get('what_was_wrong', ''))}</p>
    <h4>Why the corrected label is right</h4>
    <ul class="clean small">{rat_items}</ul>
    <p class="small muted" style="margin-bottom:0"><strong>Status:</strong> {esc(card.get('status', ''))}{' \u00b7 ' + esc(card.get('note', '')) if card.get('note') else ''}</p>
  </div>
</article>"""
        )

    # Other signals flagged at review (not used as the corrected-output cards)
    alt = results.get("alternate_partial_cards") or []
    alt_rows = []
    for c in alt:
        g = c.get("gold", {})
        e = c.get("engine", {})
        cid = str(c["id"])
        cid_html = (
            f'<a href="#item-{esc(cid)}">{esc(cid)}</a>'
            if cid.startswith("G") and cid[1:].isdigit()
            else esc(cid)
        )
        alt_rows.append(
            "<tr>"
            f'<td class="mono">{cid_html}</td>'
            f"<td>{esc(', '.join(c.get('issues', [])))}</td>"
            f"<td>{esc(g.get('timing_category', ''))} \u00b7 {esc(g.get('evidence_type', ''))} \u00b7 {themes_html(g.get('themes'))}</td>"
            f"<td>{esc(e.get('timing_category', ''))} \u00b7 {esc(e.get('evidence_type', ''))} \u00b7 {themes_html(e.get('themes'))}</td>"
            f"<td class=\"small\">{esc(c.get('theme_rationale', ''))}</td>"
            "</tr>"
        )
    adjud = results.get("adjudication_candidates") or []
    adjud_bits = []
    for a in adjud:
        aid = str(a.get("id", ""))
        aid_html = (
            f'<a href="#item-{esc(aid)}" class="mono">{esc(aid)}</a>'
            if aid.startswith("G") and aid[1:].isdigit()
            else f'<span class="mono">{esc(aid)}</span>'
        )
        adjud_bits.append(
            f'<li>{aid_html} \u2014 <strong>{esc(a.get("type", ""))}:</strong> {esc(a.get("detail", ""))}</li>'
        )
    adjud_items = "".join(adjud_bits)

    return f"""
<section id="corrected" aria-labelledby="corrected-h">
  <div class="wrap">
    <h2 id="corrected-h">3. Rejected and corrected AI outputs</h2>
    <p class="sub">Three timing disagreements from the golden set are the rejected / corrected output cards. For each, the rejected output is what the frozen <strong>deterministic analyzer</strong> predicted; the corrected output is the author-confirmed label. <strong>No LLM was used</strong> for this evaluation \u2014 these are genuine analyzer errors, shown with the verbatim excerpt and the rule of the taxonomy they violated.</p>
    <div class="callout info">
      <h3>Why these three?</h3>
      <p class="small" style="margin-top:0">All three are timing disagreements on targeted items where a duration or rhythm <em>is</em> stated in the text. In each case the deterministic cue list missed the phrasing and fell back to <span class="mono">unclear</span> \u2014 the safe default, but wrong against the confirmed label. They were flagged during golden-set review and the author confirmed the drafted gold labels on 2026-12-25. They are retained here as errors; the analyzer was not tuned on them.</p>
    </div>
    {''.join(out)}

    <details class="ledger">
      <summary>Other mismatches and review flags from the golden-set review (not used as corrected-output cards)</summary>
      <div class="pad">
        <h4>Partial mismatches (timing agrees; themes or evidence type differ)</h4>
        <div class="table-wrap">
          <table>
            <caption>Partial-card candidates</caption>
            <thead><tr><th scope="col">ID</th><th scope="col">Mismatch fields</th><th scope="col">Gold</th><th scope="col">Engine</th><th scope="col">Review note</th></tr></thead>
            <tbody>{''.join(alt_rows)}</tbody>
          </table>
        </div>
        <h4>Adjudication candidates flagged during review</h4>
        <ul class="clean small">{adjud_items}</ul>
      </div>
    </details>
    <p class="totop"><a href="#top">\u2191 Back to top</a></p>
  </div>
</section>
"""


def limits_section(corpus: dict, results: dict) -> str:
    meta = results["metadata"]
    caveat_items = "".join(f"<li>{esc(c)}</li>" for c in meta.get("caveats", []))
    sha = meta.get("sha256") or {}
    sha_rows = "".join(
        f'<tr><td class="mono">{esc(k)}</td><td class="mono small" style="overflow-wrap:anywhere">{esc(v)}</td></tr>'
        for k, v in sha.items()
    )
    audit = {
        "Evaluation timestamp": meta.get("evaluated_at", ""),
        "Golden set version": meta.get("golden_set_version", ""),
        "Golden set built": meta.get("golden_set_built_at", ""),
        "Label source": meta.get("label_source", ""),
        "Author confirmed at": meta.get("author_verified_at", ""),
        "Engine mode": meta.get("engine_mode", ""),
        "LLM used": f"{meta.get('use_llm', False)} ({meta.get('llm_calls', 0)} calls)",
        "Tuned on golden set": meta.get("tuned_on_golden_set", False),
        "Persisted in engine database": meta.get("persisted_in_db", False),
    }
    audit_rows = "".join(
        f'<dt>{esc(k)}</dt><dd>{esc(v) if not isinstance(v, bool) else esc(str(v).lower())}</dd>' for k, v in audit.items()
    )
    return f"""
<section id="limits" aria-labelledby="limits-h">
  <div class="wrap">
    <h2 id="limits-h">4. Limits and audit trail</h2>
    <div class="callout">
      <h3>Golden-set caveats (from the evaluation record)</h3>
      <ul class="small">{caveat_items}</ul>
    </div>
    <h3>What this log does not claim</h3>
    <ul class="clean">
      <li><strong>No settlement rate.</strong> The public corpus has no denominator; nothing here estimates what share of shared expenses are settled within 7 days, or ever.</li>
      <li><strong>No population accuracy.</strong> n = 22, non-probability, single labeler (AI-drafted labels confirmed by the author), 13 of 22 from one random draw of a complaint-skewed corpus.</li>
      <li><strong>No causal or product-ranking claim.</strong> Product-scope counts are mention-based concentrations of our collection, not usage shares; articles and blogs are secondary, commercially interested sources.</li>
      <li><strong>No claim that delayed payment means unwillingness.</strong> Stated reasons are what people say, not validated causes.</li>
    </ul>
    <details class="ledger">
      <summary>Evaluation audit record and input hashes (SHA-256)</summary>
      <div class="pad">
        <dl class="kv">{audit_rows}</dl>
        <h4>Input hashes recorded with the evaluation</h4>
        <div class="table-wrap">
          <table>
            <caption>SHA-256 of the engine, script and golden-set files used for this evaluation</caption>
            <thead><tr><th scope="col">File</th><th scope="col">SHA-256</th></tr></thead>
            <tbody>{sha_rows}</tbody>
          </table>
        </div>
        <p class="small muted">Rebuild this page with <span class="mono">py -X utf8 scripts\\build_evidence_log.py</span>; it only reads the JSON files in <span class="mono">data/</span> and writes <span class="mono">site/evidence-log.html</span>.</p>
      </div>
    </details>
    <p class="totop"><a href="#top">\u2191 Back to top</a></p>
  </div>
</section>
"""


def build() -> str:
    corpus, golden, results = load()
    meta = results["metadata"]
    built = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    summary = results["summary"]
    included = corpus["metadata"].get("included_counts", {})
    contributing = corpus["metadata"].get("included_counts", {}).get("contributing_sources", 59)

    page = f"""<!doctype html>
<html lang="en" id="top">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="AI Evidence Log for the Splitwise shared-expense study: public sources and volume, 22-item author-confirmed golden-set evaluation, and rejected/corrected AI outputs.">
<meta name="color-scheme" content="light">
<title>AI Evidence Log \u00b7 Splitwise shared-expense study</title>
<style>{CSS}</style>
</head>
<body>
<a class="visually-hidden" href="#main" style="position:absolute;left:-9999px;top:auto" onfocus="this.style.left='12px';this.style.top='12px';this.style.background='#fff';this.style.padding='8px';this.style.zIndex='99'" onblur="this.style.left='-9999px'">Skip to main content</a>
<header class="hero">
  <div class="wrap">
    <p class="kicker">PM case \u00b7 Splitwise \u00b7 AI Evidence Log</p>
    <h1>AI Evidence Log: what was collected, how it was labelled, where the AI was wrong</h1>
    <p class="lede">A public record for a study of why shared expenses do \u2014 or do not \u2014 get fully settled within seven days. Every finding traces to a public source; AI-drafted labels are disclosed as such; rejected AI outputs are kept in view.</p>
    <ul class="hero-stats" aria-label="Key figures">
      <li><b>{n(len(corpus['evidence']))}</b><span>public evidence items</span></li>
      <li><b>{n(len(corpus['sources']))} <span aria-hidden="true">\u00b7</span> {n(contributing)}</b><span>sources in ledger \u00b7 contributing</span></li>
      <li><b>22</b><span>golden-set items (13 random + 9 targeted)</span></li>
      <li><b>{summary['timing']['correct']}/{summary['timing']['n']}</b><span>timing agreement ({pct(summary['timing']['pct'])})</span></li>
      <li><b>{summary['outcomes']['agreement']} / {summary['outcomes']['partial']} / {summary['outcomes']['disagreement']}</b><span>agreement / partial / disagreement</span></li>
    </ul>
    <p class="meta">Golden set v{esc(meta.get('golden_set_version', '1.0'))} \u00b7 labels AI-drafted then author-confirmed as drafted on {esc(str(meta.get('author_verified_at', ''))[:10])} \u00b7 frozen deterministic analyzer, no LLM \u00b7 page built {esc(built)} from the study data files</p>
  </div>
</header>
<nav class="toc" aria-label="On this page">
  <ul>
    <li><a href="#disclosure">How to read this log</a></li>
    <li><a href="#sources">1. Sources &amp; volume</a></li>
    <li><a href="#golden">2. Golden-set evaluation</a></li>
    <li><a href="#corrected">3. Corrected AI outputs</a></li>
    <li><a href="#limits">4. Limits &amp; audit trail</a></li>
  </ul>
</nav>
<main id="main">
<section id="disclosure" aria-labelledby="disclosure-h">
  <div class="wrap">
    <h2 id="disclosure-h">How to read this log</h2>
    <div class="grid-2">
      <div class="callout ok">
        <h3><span aria-hidden="true">\u2713</span> What is labelled, and how</h3>
        <ul class="small">
          <li><strong>Research corpus labels</strong> in the engine (timing, evidence type, themes) come from a transparent rule-based analyzer with a verbatim quote or stated basis for each label; <span class="mono">unclear</span> is returned when no duration is stated.</li>
          <li><strong>Golden-set gold labels</strong> were drafted by the AI assistant from the verbatim excerpts using the engine taxonomy, then reviewed and <strong>confirmed as drafted by the study author on 2026-12-25</strong> (all 22, no changes). Single labeler; no independent second annotator; no inter-annotator agreement.</li>
          <li><strong>Frozen before the draw:</strong> the analyzer was not tuned on the golden set; evaluation used no LLM and was not written to the engine database.</li>
        </ul>
      </div>
      <div class="callout info">
        <h3><span aria-hidden="true">\u24d8</span> Three kinds of claim in the wider study</h3>
        <ul class="small">
          <li><strong>Direct evidence</strong> \u2014 what a named public source actually says, with its <span class="mono">RE-</span> evidence ID and public URL (verbatim excerpts, PII redacted).</li>
          <li><strong>AI interpretation</strong> \u2014 synthesis written by the analyst; labelled as interpretation wherever it appears.</li>
          <li><strong>Unvalidated hypothesis</strong> \u2014 testable propositions for primary research and the MVP test; never presented as findings.</li>
        </ul>
      </div>
    </div>
    <p class="small muted">Public online voices are self-selected and complaint-skewed. Nothing in this log is a prevalence estimate, a settlement rate, a product ranking, or a claim that delayed payment means unwillingness to pay.</p>
  </div>
</section>
{sources_section(corpus)}
{golden_section(results)}
{corrected_section(results)}
{limits_section(corpus, results)}
</main>
<footer>
  <div class="wrap">
    <p><strong>AI Evidence Log \u00b7 Splitwise shared-expense study.</strong> Built {esc(built)} from the research corpus, the author-confirmed golden set and the frozen-analyzer evaluation. Self-contained page: no external fonts, scripts, trackers or cookies.</p>
    <p class="small">Source URLs open on their original public platforms. Excerpts are verbatim after PII redaction; author handles are irreversibly hashed and never shown.</p>
  </div>
</footer>
</body>
</html>
"""
    return page


def main() -> None:
    page = build()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(page, encoding="utf-8", newline="\n")
    # Same single-file page as the site root, so any static host serves it at "/".
    index_path = OUT_PATH.parent / "index.html"
    index_path.write_text(page, encoding="utf-8", newline="\n")
    digest = hashlib.sha256(page.encode("utf-8")).hexdigest()
    print(f"Wrote {OUT_PATH.relative_to(ROOT)} and {index_path.relative_to(ROOT)} ({len(page.encode('utf-8')):,} bytes)")
    print(f"sha256 {digest}")


if __name__ == "__main__":
    main()
