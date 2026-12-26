/* ==========================================================================
   Shared Expense AI Discovery Engine — seven-mode front end
   No dependencies, no external assets. All dynamic text is escaped before it
   is inserted into the DOM. Hash routes (one per mode):
   #/ingest, #/classify, #/patterns, #/opportunities, #/validate, #/quality,
   #/report.
   ========================================================================== */
'use strict';

/* --------------------------------------------------------------------------
   1. Small helpers
   -------------------------------------------------------------------------- */
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

const ESC_MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ESC_MAP[ch]);
}
function num(value, fallback = 0) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}
function pct1(value) {
  return `${num(value).toFixed(1)}%`;
}
function truncate(text, max = 160) {
  const s = String(text ?? '').replace(/\s+/g, ' ').trim();
  if (s.length <= max) return s;
  return `${s.slice(0, Math.max(0, max - 1)).trimEnd()}…`;
}
function fmtDate(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
}
function safeUrl(value) {
  const raw = String(value ?? '').trim();
  if (!raw) return '';
  try {
    const u = new URL(raw, window.location.origin);
    if (u.protocol === 'http:' || u.protocol === 'https:') return u.href;
  } catch (err) { /* not a URL */ }
  return '';
}
function extLink(url, label) {
  const href = safeUrl(url);
  const text = label == null ? truncate(url, 60) : label;
  if (!href) return `<span class="muted">${esc(text)}</span>`;
  return `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>`;
}
function debounce(fn, wait = 240) {
  let timer = null;
  const wrapped = (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => { timer = null; fn(...args); }, wait);
  };
  wrapped.cancel = () => { window.clearTimeout(timer); timer = null; };
  return wrapped;
}
function basisLabel(value) {
  const s = String(value ?? '').trim();
  return s ? s.replace(/_/g, ' ') : 'not stated';
}
function daysText(item) {
  const a = item.timing_days_min;
  const b = item.timing_days_max;
  if (a == null && b == null) return '';
  const lo = a == null ? b : a;
  const hi = b == null ? a : b;
  if (Number(lo) === Number(hi)) return `${lo} day${Number(lo) === 1 ? '' : 's'}`;
  return `${lo}–${hi} days`;
}

/* --------------------------------------------------------------------------
   2. Icons, navigation model, tones and labels
   -------------------------------------------------------------------------- */
const SVG_OPEN = '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
const ICONS = {
  ingest: `${SVG_OPEN}<circle cx="10" cy="10" r="7"/><path d="M10 6.5v7M6.5 10h7"/></svg>`,
  classify: `${SVG_OPEN}<path d="M4 5.5h12M4 10h12M4 14.5h8"/><circle cx="15.5" cy="14.5" r="2.2"/></svg>`,
  patterns: `${SVG_OPEN}<path d="M10 3 3.5 6.5 10 10l6.5-3.5L10 3Z"/><path d="m3.5 10.5 6.5 3.5 6.5-3.5"/><path d="m3.5 14 6.5 3.5L16.5 14"/></svg>`,
  opportunities: `${SVG_OPEN}<circle cx="10" cy="10" r="7"/><circle cx="10" cy="10" r="3.4"/><circle cx="10" cy="10" r="0.8" fill="currentColor"/></svg>`,
  validate: `${SVG_OPEN}<rect x="4" y="3.5" width="12" height="13" rx="2"/><path d="m7.2 10.2 1.9 1.9 3.7-4.1"/></svg>`,
  quality: `${SVG_OPEN}<path d="M10 2.8 4 5.2v4.3c0 3.7 2.5 6.5 6 7.7 3.5-1.2 6-4 6-7.7V5.2L10 2.8Z"/><path d="m7.3 10 2 2 3.5-3.8"/></svg>`,
  report: `${SVG_OPEN}<path d="M6 2.8h6l3.5 3.6v10.8H6V2.8Z"/><path d="M12 2.8v3.6h3.5M8.5 10h5M8.5 13h5"/></svg>`,
};

/* The problem statement names exactly seven modes; the app exposes exactly these. */
const NAV = [
  { id: 'ingest', num: 1, icon: 'ingest', label: 'Evidence ingestion' },
  { id: 'classify', num: 2, icon: 'classify', label: 'Classification' },
  { id: 'patterns', num: 3, icon: 'patterns', label: 'Pattern discovery' },
  { id: 'opportunities', num: 4, icon: 'opportunities', label: 'Opportunity analysis' },
  { id: 'validate', num: 5, icon: 'validate', label: 'Evidence validation' },
  { id: 'quality', num: 6, icon: 'quality', label: 'AI quality evaluation' },
  { id: 'report', num: 7, icon: 'report', label: 'Research reporting' },
];
const TABS = NAV.map((n) => n.id);

const TIMING_TONE = { fast: 'green', within_7: 'teal', after_7: 'amber', periodic: 'violet', unclear: 'slate' };
const STRENGTH_TONE = { strong: 'green', moderate: 'teal', emerging: 'amber', thin: 'slate', weak: 'slate' };
const OUTCOME_ORDER = ['agreement', 'partial', 'disagreement', 'error'];
const OUTCOME = {
  agreement: { label: 'Agreement', tone: 'green', desc: 'Timing, evidence type and theme set all match the author-confirmed label.' },
  partial: { label: 'Partial', tone: 'blue', desc: 'Timing matches, but evidence type or the theme set differs.' },
  disagreement: { label: 'Disagreement', tone: 'amber', desc: 'The timing category differs from the author-confirmed label.' },
  error: { label: 'Error', tone: 'red', desc: 'The analyzer raised an error on this item.' },
};
const SCORE_DIMS = ['support', 'impact', 'relevance', 'evidence_quality', 'influenceability'];

/* --------------------------------------------------------------------------
   3. App state
   -------------------------------------------------------------------------- */
const state = {
  meta: null,
  health: null,
  maps: { timing: {}, themes: {}, evidenceTypes: {}, roles: {}, segments: {} },
  tab: null,
  renderSeq: 0,
  evidence: {
    items: [], total: 0, count: 0, dirty: true, req: 0,
    filters: { q: '', timing: '', evidence_type: '', theme: '' },
    selected: null, focusId: null,
  },
  patterns: { data: null, dirty: true },
  opportunities: { data: null, dirty: true },
  quality: { data: null, dirty: true },
  report: { data: null, html: '', dirty: true },
  ingest: { result: null, busy: false },
  validate: { items: null, dirty: true, filter: 'queue', selected: null, focusId: null, saving: false },
};

function invalidate(keys) {
  for (const key of keys) {
    if (state[key]) state[key].dirty = true;
  }
}

/* --------------------------------------------------------------------------
   4. API client, toasts, sidebar status
   -------------------------------------------------------------------------- */
async function api(path, { method = 'GET', body } = {}) {
  const options = { method, headers: { Accept: 'application/json' } };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, options);
  } catch (err) {
    throw new Error('Could not reach the engine server. Is it still running?');
  }
  const text = await res.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch (err) { data = null; }
  }
  if (!res.ok) {
    const msg = (data && (data.error || data.message)) || `Request failed with status ${res.status}.`;
    throw new Error(msg);
  }
  return data;
}

let toastTimer = null;
function toast(message) {
  const root = $('#toast-root');
  if (!root) return;
  root.innerHTML = `<div class="toast">${esc(message)}</div>`;
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => { root.innerHTML = ''; }, 4500);
}

function paintSideStatus() {
  const el = $('#side-engine');
  if (!el) return;
  const meta = state.meta;
  const health = state.health;
  if (!meta || !health) { el.textContent = 'Engine offline'; return; }
  const provider = meta.provider || {};
  el.innerHTML = `<span class="status-dot" aria-hidden="true"></span><span><strong>Engine online</strong> · ${health.evidence} evidence items · ${health.sources} sources<br><span class="side-mode">${esc(provider.mode || 'deterministic only')}</span></span>`;
}

async function refreshCounts() {
  try {
    const health = await api('/api/health');
    state.health = health;
    if (state.meta) state.meta.counts = { evidence: health.evidence, sources: health.sources };
    paintSideStatus();
  } catch (err) { /* keep the previous counts */ }
}

/* --------------------------------------------------------------------------
   5. Label & chip helpers
   -------------------------------------------------------------------------- */
function chip(text, tone = 'slate') {
  return `<span class="chip tone-${tone}">${esc(text)}</span>`;
}
function themeLabel(key) {
  const t = state.maps.themes[key];
  return t ? t.label : String(key || '');
}
function evidenceTypeLabel(key) {
  const t = state.maps.evidenceTypes[key];
  return t ? t.label : String(key || 'unknown');
}
function roleLabel(key) {
  const r = state.maps.roles[key];
  return r ? r.label : String(key || 'unknown');
}
function segmentLabel(key) {
  const s = state.maps.segments[key];
  return s ? s.label : String(key || 'unknown');
}
function timingChip(key) {
  const c = state.maps.timing[key] || {};
  const tone = TIMING_TONE[key] || c.tone || 'slate';
  const text = c.short || c.label || key || '—';
  return `<span class="chip tone-${tone}" title="${esc(c.definition || c.label || '')}">${esc(text)}</span>`;
}
function themeChip(key) {
  return `<span class="chip tone-outline">${esc(themeLabel(key))}</span>`;
}
function themeChips(themes) {
  const list = themes || [];
  if (!list.length) return '<span class="chip tone-slate">No theme</span>';
  return list.map(themeChip).join('');
}
function viewHead(num, kicker, title, lede) {
  return `<header class="view-head">
    <div class="view-kicker"><span class="mode-pill">Mode ${num} of 7</span><span class="kicker-text">${esc(kicker)}</span></div>
    <h1>${esc(title)}</h1>
    <p class="lede">${esc(lede)}</p>
  </header>`;
}
function statTile(label, value, sub, tone = '') {
  return `<div class="stat-tile${tone ? ` stat-${tone}` : ''}">
    <span class="eyebrow">${esc(label)}</span>
    <span class="stat-val">${esc(value)}</span>
    <span class="stat-sub">${esc(sub)}</span>
  </div>`;
}
function emptyState(title, text) {
  return `<div class="empty-state"><p class="empty-title">${esc(title)}</p><p class="small muted">${esc(text)}</p></div>`;
}
function errorPanel(err) {
  const message = (err && err.message) ? err.message : 'Something went wrong.';
  return `<section class="callout callout-warn" role="alert"><h2 class="callout-title">The engine could not complete this request</h2><p>${esc(message)}</p><p class="small muted">Check that the local server is running, then reload the page.</p></section>`;
}

/* --------------------------------------------------------------------------
   6. Small Markdown renderer (report output only; input is escaped first)
   -------------------------------------------------------------------------- */
function inlineMd(text) {
  let s = esc(String(text ?? ''));
  const codes = [];
  s = s.replace(/`([^`]+)`/g, (match, code) => {
    codes.push(code);
    return `\u0000${codes.length - 1}\u0000`;
  });
  s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, (match, label, url) => {
    return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${label}</a>`;
  });
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, '$1<em>$2</em>');
  s = s.replace(/(^|[^A-Za-z0-9])_([^_\n]+)_(?![A-Za-z0-9])/g, '$1<em>$2</em>');
  s = s.replace(/\u0000(\d+)\u0000/g, (match, idx) => `<code>${codes[Number(idx)]}</code>`);
  return s;
}

function renderMd(md) {
  const lines = String(md || '').replace(/\r\n?/g, '\n').split('\n');
  const out = [];
  const isSep = (l) => /^\|\s*:?-{3,}/.test(l.trim());
  const splitRow = (l) => {
    let s = l.trim();
    if (s.startsWith('|')) s = s.slice(1);
    if (s.endsWith('|')) s = s.slice(0, -1);
    return s.split('|').map((c) => c.trim());
  };
  const isBlockStart = (l) => /^(#{1,6})\s/.test(l) || /^---+\s*$/.test(l.trim()) || l.trim().startsWith('|') || /^>\s?/.test(l) || /^- /.test(l);
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim()) { i += 1; continue; }
    if (/^---+\s*$/.test(line.trim())) { out.push('<hr>'); i += 1; continue; }
    const h = /^(#{1,6})\s+(.*)$/.exec(line);
    if (h) {
      const lvl = Math.min(h[1].length, 4);
      out.push(`<h${lvl}>${inlineMd(h[2])}</h${lvl}>`);
      i += 1;
      continue;
    }
    if (line.trim().startsWith('|')) {
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) { rows.push(lines[i]); i += 1; }
      const hasHead = rows.length >= 2 && isSep(rows[1]);
      if (hasHead) {
        const head = splitRow(rows[0]);
        const body = rows.slice(2).map(splitRow);
        out.push(`<div class="table-wrap"><table><thead><tr>${head.map((c) => `<th scope="col">${inlineMd(c)}</th>`).join('')}</tr></thead><tbody>${body.map((r) => `<tr>${r.map((c) => `<td>${inlineMd(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
      } else {
        out.push(`<div class="table-wrap"><table><tbody>${rows.map((r) => `<tr>${splitRow(r).map((c) => `<td>${inlineMd(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
      }
      continue;
    }
    if (/^>\s?/.test(line)) {
      const buf = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) { buf.push(lines[i].replace(/^>\s?/, '')); i += 1; }
      out.push(`<blockquote>${buf.filter((x) => x.trim()).map((x) => `<p>${inlineMd(x)}</p>`).join('')}</blockquote>`);
      continue;
    }
    if (/^- /.test(line)) {
      const items = [];
      while (i < lines.length && /^- /.test(lines[i])) { items.push(lines[i].slice(2)); i += 1; }
      out.push(`<ul>${items.map((it) => `<li>${inlineMd(it)}</li>`).join('')}</ul>`);
      continue;
    }
    const buf = [];
    while (i < lines.length && lines[i].trim() && !isBlockStart(lines[i])) { buf.push(lines[i].trim()); i += 1; }
    if (buf.length) out.push(`<p>${inlineMd(buf.join(' '))}</p>`);
    else { out.push(`<p>${inlineMd(line.trim())}</p>`); i += 1; }
  }
  return out.join('\n');
}

/* --------------------------------------------------------------------------
   7. Shell: sidebar, hash routing, boot
   -------------------------------------------------------------------------- */
function buildNav() {
  const nav = $('#nav');
  if (!nav) return;
  nav.innerHTML = NAV.map((item) => `<a class="nav-item" href="#/${item.id}" data-nav="${item.id}">
      <span class="nav-icon" aria-hidden="true">${ICONS[item.icon] || ''}</span>
      <span class="nav-text"><span class="nav-label">${esc(item.label)}</span><span class="nav-mode">Mode ${item.num} of 7</span></span>
    </a>`).join('');
}

function paintNav(tab) {
  $$('#nav .nav-item').forEach((el) => {
    const active = el.dataset.nav === tab;
    el.classList.toggle('is-active', active);
    if (active) el.setAttribute('aria-current', 'page');
    else el.removeAttribute('aria-current');
  });
}

function routeTab() {
  const raw = (window.location.hash || '').replace(/^#\/?/, '').split(/[/?]/)[0];
  return TABS.includes(raw) ? raw : 'ingest';
}

function navigate(tab) {
  if (state.tab === tab) { renderTab(); return; }
  window.location.hash = `#/${tab}`;
}

async function renderTab() {
  const tab = routeTab();
  state.tab = tab;
  if (window.location.hash !== `#/${tab}`) window.history.replaceState(null, '', `#/${tab}`);
  paintNav(tab);
  const token = ++state.renderSeq;
  const view = $('#view');
  if (!view) return;
  view.innerHTML = '<div class="boot-loading"><span class="spinner" aria-hidden="true"></span><span>Loading…</span></div>';
  try {
    if (tab === 'ingest') renderIngest(view);
    else if (tab === 'classify') await renderClassify(view, token);
    else if (tab === 'patterns') await renderPatterns(view, token);
    else if (tab === 'opportunities') await renderOpportunities(view, token);
    else if (tab === 'validate') await renderValidate(view, token);
    else if (tab === 'quality') await renderQuality(view, token);
    else if (tab === 'report') await renderReport(view, token);
  } catch (err) {
    if (token !== state.renderSeq) return;
    view.innerHTML = `<div class="stack">${errorPanel(err)}</div>`;
  }
  if (token === state.renderSeq) window.scrollTo({ top: 0 });
}

function onViewClick(e) {
  const openClassify = e.target.closest('[data-open-classify]');
  if (openClassify) { openInClassify(openClassify.dataset.openClassify); return; }
  const openValidate = e.target.closest('[data-open-validate]');
  if (openValidate) { openInValidate(openValidate.dataset.openValidate); }
}

function openInClassify(id) {
  state.evidence.filters = { q: '', timing: '', evidence_type: '', theme: '' };
  state.evidence.focusId = id;
  state.evidence.selected = null;
  navigate('classify');
}

function openInValidate(id) {
  state.validate.focusId = id;
  state.validate.selected = null;
  navigate('validate');
}

async function boot() {
  try {
    const [meta, health] = await Promise.all([api('/api/meta'), api('/api/health')]);
    state.meta = meta;
    state.health = health;
    state.maps.timing = Object.fromEntries(meta.timing_categories.map((c) => [c.key, c]));
    state.maps.themes = Object.fromEntries(meta.themes.map((t) => [t.key, t]));
    state.maps.evidenceTypes = Object.fromEntries(meta.evidence_types.map((t) => [t.key, t]));
    state.maps.roles = Object.fromEntries(meta.roles.map((r) => [r.key, r]));
    state.maps.segments = Object.fromEntries(meta.segments.map((s) => [s.key, s]));
    paintSideStatus();
    await renderTab();
  } catch (err) {
    const view = $('#view');
    if (view) view.innerHTML = `<div class="stack">${errorPanel(err)}</div>`;
    const side = $('#side-engine');
    if (side) side.textContent = 'Engine unavailable';
  }
}

/* --------------------------------------------------------------------------
   8. Mode 1 — Evidence ingestion
   -------------------------------------------------------------------------- */
function ingestResultHtml(result) {
  const ev = result.evidence || {};
  const src = result.source || {};
  const created = Boolean(result.created);
  return `<div class="result-card ${created ? 'result-ok' : 'result-dup'}" id="ingest-result" role="status" tabindex="-1">
    <div class="result-head">
      <span class="chip tone-${created ? 'green' : 'amber'}">${created ? 'Ingested' : 'Already in the evidence base'}</span>
      <span class="mono">${esc(ev.id || '')}</span><span class="muted">·</span><span class="mono">${esc(src.id || ev.source_id || '')}</span>
    </div>
    <p class="small">${esc(result.message || '')}</p>
    <blockquote class="quote-sm">${esc(truncate(ev.excerpt || '', 260))}</blockquote>
    <div class="chip-row">
      ${timingChip(ev.timing_category)}
      ${chip(ev.evidence_type_label || evidenceTypeLabel(ev.evidence_type), 'slate')}
      ${themeChips(ev.themes)}
    </div>
    <p class="small muted">Analyzer: ${esc(ev.engine_mode || result.engine_mode || 'deterministic')} · confidence ${num(ev.confidence).toFixed(2)}${ev.timing_evidence ? ` · timing quote: “${esc(ev.timing_evidence)}”` : ''}</p>
    <div class="result-actions">
      <button type="button" class="btn btn-small btn-primary" data-open-classify="${esc(ev.id || '')}">Open in Mode 2 · Classification</button>
      <button type="button" class="btn btn-small" data-open-validate="${esc(ev.id || '')}">Validate in Mode 5</button>
    </div>
  </div>`;
}

function renderIngest(view) {
  const meta = state.meta;
  const limits = meta.limits || {};
  const maxChars = num(limits.max_text_chars, 12000);
  const minChars = num(limits.min_text_chars, 8);
  const st = state.ingest;
  const sourceTypes = [...meta.source_types].sort((a, b) => (a.key === 'manual' ? -1 : b.key === 'manual' ? 1 : 0));
  const provider = meta.provider || {};
  const analyzerText = provider.configured ? `Hybrid · ${provider.label || provider.provider}` : 'Deterministic analyzer · no LLM configured';

  view.innerHTML = `
    ${viewHead(1, 'Public evidence → traceable record', 'Evidence ingestion', 'Paste one public comment or review. The engine keeps the verbatim text with its public source URL, hashes any author handle, blocks duplicates, and classifies the item the moment it is stored.')}
    <div class="grid-2">
      <section class="card" aria-labelledby="ingest-form-title">
        <h2 id="ingest-form-title" class="card-title">Add a public comment or review</h2>
        ${st.result ? ingestResultHtml(st.result) : ''}
        <form id="ingest-form" novalidate>
          <div class="field">
            <label for="f-text">Public comment or review <span class="req">required</span></label>
            <textarea id="f-text" name="text" rows="6" maxlength="${maxChars}" placeholder="Paste the exact text, verbatim…" required aria-describedby="f-text-help"></textarea>
            <div class="field-foot"><span id="f-text-help">Verbatim only. Do not paste names, phone numbers, UPI IDs or account numbers.</span><span id="f-count" class="counter">0 / ${maxChars.toLocaleString('en-GB')}</span></div>
          </div>
          <div class="field">
            <label for="f-url">Public source URL <span class="req">required</span></label>
            <input id="f-url" name="url" type="url" maxlength="2048" placeholder="https://…" required aria-describedby="f-url-help">
            <span id="f-url-help" class="help">Where the text comes from. It must be a public http(s) page — private, logged-in or local links are rejected.</span>
          </div>
          <div class="field-row">
            <div class="field">
              <label for="f-source-type">Source type</label>
              <select id="f-source-type" name="source_type">
                ${sourceTypes.map((t) => `<option value="${esc(t.key)}" ${t.key === 'manual' ? 'selected' : ''}>${esc(t.label)}</option>`).join('')}
              </select>
            </div>
            <div class="field">
              <label for="f-platform">Platform <span class="opt">optional</span></label>
              <input id="f-platform" name="platform" maxlength="80" placeholder="e.g. Reddit r/india">
            </div>
          </div>
          <div class="field-row">
            <div class="field">
              <label for="f-title">Source title <span class="opt">optional</span></label>
              <input id="f-title" name="title" maxlength="200" placeholder="Thread or article title">
            </div>
            <div class="field">
              <label for="f-date">Published date <span class="opt">optional</span></label>
              <input id="f-date" name="published_date" type="date">
            </div>
          </div>
          <label class="check" for="f-ind">
            <input type="checkbox" id="f-ind" name="independent_experience">
            <span><strong>Independent first-hand experience</strong><span class="help">Tick only when the text is the author’s own experience and a distinct person from other comments in the same thread. Support counts then treat it as its own unit.</span></span>
          </label>
          <p id="ingest-error" class="form-error" role="alert" hidden></p>
          <div class="form-actions">
            <button type="submit" class="btn btn-primary" id="ingest-submit">Ingest &amp; classify</button>
            <button type="button" class="btn btn-ghost" id="ingest-clear">Clear</button>
          </div>
        </form>
      </section>
      <aside class="stack">
        <section class="card">
          <h2 class="card-title">What the engine enforces</h2>
          <ul class="rules">
            <li><strong>Traceable.</strong> Every item needs its public source URL; the source ID, URL and date stay attached to the excerpt.</li>
            <li><strong>Duplicates blocked.</strong> The same text from the same source is returned as an existing item instead of being stored twice.</li>
            <li><strong>Private data excluded.</strong> Author handles are hashed with a one-way key and never stored raw. Do not paste names, phone numbers, UPI IDs or account numbers.</li>
            <li><strong>No side effects.</strong> Nothing is sent to anyone in a group; no reminder, nudge, incentive or payment is triggered.</li>
          </ul>
        </section>
        <section class="card card-tint">
          <h2 class="card-title">Where this sits</h2>
          <p class="small">Mode 1 of 7. A new item is classified immediately in <a href="#/classify">Mode 2 · Classification</a>, then feeds <a href="#/patterns">patterns</a>, <a href="#/opportunities">opportunity hypotheses</a>, <a href="#/validate">validation</a>, the <a href="#/quality">quality check</a> and the <a href="#/report">report</a>.</p>
          <dl class="kv">
            <div><dt>Loaded evidence</dt><dd>${meta.counts.evidence} items</dd></div>
            <div><dt>Public sources</dt><dd>${meta.counts.sources}</dd></div>
            <div><dt>Rule limits</dt><dd>${minChars}–${maxChars.toLocaleString('en-GB')} characters per item</dd></div>
            <div><dt>Analyzer</dt><dd>${esc(analyzerText)}</dd></div>
          </dl>
        </section>
      </aside>
    </div>`;

  const form = $('#ingest-form', view);
  const text = $('#f-text', form);
  const counter = $('#f-count', view);
  const updateCount = () => { counter.textContent = `${text.value.length.toLocaleString('en-GB')} / ${maxChars.toLocaleString('en-GB')}`; };
  text.addEventListener('input', updateCount);
  updateCount();
  form.addEventListener('submit', submitIngest);
  $('#ingest-clear', view).addEventListener('click', () => {
    state.ingest.result = null;
    state.evidence.filters = { q: '', timing: '', evidence_type: '', theme: '' };
    renderTab();
  });
  if (st.result) {
    const card = $('#ingest-result');
    if (card) card.focus();
  }
}

async function submitIngest(e) {
  e.preventDefault();
  if (state.ingest.busy) return;
  const form = e.currentTarget;
  const errEl = $('#ingest-error', form);
  const showErr = (msg, selector) => {
    errEl.textContent = msg;
    errEl.hidden = false;
    const target = selector ? $(selector, form) : null;
    if (target) target.focus();
  };
  const fd = new FormData(form);
  const text = String(fd.get('text') || '').trim();
  const url = String(fd.get('url') || '').trim();
  const maxChars = num(state.meta.limits && state.meta.limits.max_text_chars, 12000);
  const minChars = num(state.meta.limits && state.meta.limits.min_text_chars, 8);
  if (text.length < minChars) return showErr(`Paste at least ${minChars} characters of verbatim text.`, '#f-text');
  if (text.length > maxChars) return showErr(`Text is too long (limit ${maxChars.toLocaleString('en-GB')} characters).`, '#f-text');
  if (!/^https?:\/\/\S+$/i.test(url)) return showErr('Enter a public source URL starting with http:// or https://.', '#f-url');
  errEl.hidden = true;
  const body = {
    text,
    url,
    source_type: String(fd.get('source_type') || 'manual'),
    platform: String(fd.get('platform') || '').trim(),
    title: String(fd.get('title') || '').trim(),
    published_date: String(fd.get('published_date') || '').trim(),
    independent_experience: Boolean(form.elements.independent_experience && form.elements.independent_experience.checked),
  };
  const btn = $('#ingest-submit', form);
  state.ingest.busy = true;
  btn.disabled = true;
  btn.textContent = 'Ingesting & classifying…';
  try {
    const res = await api('/api/ingest/comment', { method: 'POST', body });
    state.ingest.busy = false;
    state.ingest.result = res;
    invalidate(['evidence', 'patterns', 'opportunities', 'report', 'validate']);
    await refreshCounts();
    toast(res.created ? `Ingested ${res.evidence.id} and classified it.` : `${res.evidence.id} already exists — returned the existing item.`);
    renderTab();
  } catch (err) {
    state.ingest.busy = false;
    btn.disabled = false;
    btn.textContent = 'Ingest & classify';
    showErr(err.message || 'Could not ingest the item.');
  }
}

/* --------------------------------------------------------------------------
   9. Mode 2 — Classification
   -------------------------------------------------------------------------- */
async function loadEvidence() {
  const ev = state.evidence;
  const req = ++ev.req;
  const qs = new URLSearchParams();
  const f = ev.filters;
  if (f.q) qs.set('q', f.q);
  if (f.timing) qs.set('timing', f.timing);
  if (f.evidence_type) qs.set('evidence_type', f.evidence_type);
  if (f.theme) qs.set('theme', f.theme);
  const suffix = qs.toString() ? `?${qs.toString()}` : '';
  const data = await api(`/api/evidence${suffix}`);
  if (req !== ev.req) return false;
  ev.items = data.items || [];
  ev.total = num(data.total, ev.items.length);
  ev.count = num(data.count, ev.items.length);
  ev.dirty = false;
  return true;
}

async function reloadClassify() {
  const ev = state.evidence;
  let ok = false;
  try {
    ok = await loadEvidence();
  } catch (err) {
    const list = $('#ev-list');
    if (list) list.innerHTML = emptyState('Could not load evidence', err.message || '');
    return;
  }
  if (!ok || state.tab !== 'classify') return;
  if (ev.focusId) {
    if (ev.items.some((it) => it.id === ev.focusId)) ev.selected = ev.focusId;
    ev.focusId = null;
  }
  if (ev.selected && !ev.items.some((it) => it.id === ev.selected)) ev.selected = null;
  paintClassifyList();
  paintClassifyDetail();
}

function paintClassifyList() {
  const ev = state.evidence;
  const list = $('#ev-list');
  if (!list) return;
  const count = $('#ev-count');
  if (count) count.textContent = `Showing ${ev.count} of ${ev.total} evidence items`;
  if (!ev.items.length) {
    list.innerHTML = emptyState('No evidence matches these filters', 'Try a different search term or clear the filters.');
    return;
  }
  list.innerHTML = ev.items.map((it) => {
    const themes = it.themes || [];
    const themeHtml = themes.slice(0, 2).map((t) => themeChip(t)).join('')
      + (themes.length > 2 ? `<span class="chip tone-outline">+${themes.length - 2}</span>` : '');
    const active = ev.selected === it.id;
    return `<button type="button" class="ev-row${active ? ' is-active' : ''}" data-ev-id="${esc(it.id)}" aria-pressed="${active ? 'true' : 'false'}">
      <span class="ev-row-top"><span class="mono ev-id">${esc(it.id)}</span>${timingChip(it.timing_category)}${it.human_validated ? '<span class="chip tone-blue">Human-validated</span>' : ''}</span>
      <span class="ev-excerpt">${esc(truncate(it.excerpt, 170))}</span>
      <span class="ev-row-bot"><span class="ev-type">${esc(it.evidence_type_label || evidenceTypeLabel(it.evidence_type))}</span>${themeHtml}</span>
    </button>`;
  }).join('');
  list.scrollTop = 0;
}

function classifyDetailHtml(item) {
  const themes = item.themes || [];
  const themeQuotes = item.theme_evidence || {};
  const methods = item.methods || [];
  const extras = [];
  if (item.explicit_reason && item.explicit_reason !== 'Not stated') extras.push(`<div><dt>Explicit reason (verbatim)</dt><dd>${esc(item.explicit_reason)}</dd></div>`);
  if (item.workaround && item.workaround !== 'Not stated') extras.push(`<div><dt>Workaround (verbatim)</dt><dd>${esc(item.workaround)}</dd></div>`);
  if (item.actual_behaviour && item.actual_behaviour !== 'Not stated') extras.push(`<div><dt>Described behaviour (verbatim)</dt><dd>${esc(item.actual_behaviour)}</dd></div>`);
  const duration = daysText(item);
  const themeLines = themes.map((t) => {
    const quotes = Array.isArray(themeQuotes[t]) ? themeQuotes[t] : [];
    return `<div class="theme-line"><span class="chip tone-outline">${esc(themeLabel(t))}</span>${quotes.length ? `<span class="small muted">“${esc(quotes.join('”, “'))}”</span>` : '<span class="small muted">no quote captured</span>'}</div>`;
  }).join('');
  return `
    <button type="button" class="btn btn-small btn-ghost only-narrow" id="ev-back" data-back-list>← Back to list</button>
    <div class="detail-head">
      <div>
        <span class="eyebrow">Evidence item</span>
        <h2 class="detail-id mono">${esc(item.id)} <span class="muted">· ${esc(item.source_id)}</span></h2>
      </div>
      <div class="chip-row">${timingChip(item.timing_category)}${chip(item.evidence_type_label || evidenceTypeLabel(item.evidence_type), 'slate')}${item.human_validated ? chip('Human-validated', 'blue') : chip('Automatic analysis', 'outline')}</div>
    </div>
    <blockquote class="quote-full">${esc(item.excerpt)}</blockquote>
    <p class="small muted">${extLink(item.url, 'Open public source ↗')}${item.published_date ? ` · published ${esc(item.published_date)}` : ''} · verbatim excerpt; labels describe this text only.</p>

    <section class="detail-block">
      <h3>Settlement timing</h3>
      <div class="chip-row">${timingChip(item.timing_category)}<span class="chip tone-outline">basis: ${esc(basisLabel(item.timing_basis))}</span>${item.unsettled ? '<span class="chip tone-amber">unsettled</span>' : ''}${item.vague_delay ? '<span class="chip tone-amber">vague delay</span>' : ''}</div>
      ${item.timing_evidence ? `<p class="quote-inline">“${esc(item.timing_evidence)}”</p>` : '<p class="small muted">No verbatim timing signal was found, so the item stays <strong>unclear</strong> rather than guessing.</p>'}
      ${duration ? `<p class="small muted">Stated duration: ${esc(duration)}</p>` : ''}
    </section>

    <section class="detail-block">
      <h3>Evidence type</h3>
      <div class="chip-row">${chip(item.evidence_type_label || evidenceTypeLabel(item.evidence_type), 'slate')}<span class="chip tone-outline">basis: ${esc(basisLabel(item.evidence_type_basis))}</span></div>
    </section>

    <section class="detail-block">
      <h3>Behavioural themes</h3>
      ${themeLines || '<p class="small muted">No behavioural theme matched this text.</p>'}
    </section>

    <section class="detail-block">
      <h3>Context</h3>
      <dl class="kv kv-2">
        <div><dt>Role of the speaker</dt><dd>${esc(roleLabel(item.role))}</dd></div>
        <div><dt>Relationship segment</dt><dd>${esc(segmentLabel(item.segment))}</dd></div>
        <div><dt>Independent experience</dt><dd>${item.independent_experience ? 'Yes — counts as its own support unit' : 'No — shares its discussion’s single unit'}</dd></div>
        <div><dt>Analyzer confidence</dt><dd>${num(item.confidence).toFixed(2)}</dd></div>
        ${extras.join('')}
      </dl>
      ${methods.length ? `<p class="mini-head">Methods mentioned</p><div class="chip-row">${methods.map((m) => `<span class="chip tone-outline">${esc(m.label || m.key)}</span>`).join('')}</div>` : ''}
    </section>

    <div class="detail-actions">
      <button type="button" class="btn btn-small btn-primary" data-open-validate="${esc(item.id)}">Validate this item in Mode 5</button>
    </div>`;
}

function paintClassifyDetail() {
  const ev = state.evidence;
  const pane = $('#ev-detail');
  const split = $('#classify-split');
  if (!pane) return;
  const item = ev.items.find((it) => it.id === ev.selected) || null;
  if (split) split.classList.toggle('has-selection', Boolean(item));
  if (!item) {
    pane.innerHTML = `<div class="detail-empty"><span class="detail-empty-icon" aria-hidden="true">${ICONS.classify}</span><p class="empty-title">Select an item to inspect its classification</p><p class="small muted">You will see the verbatim excerpt, the public source link, the timing basis, evidence type, themes and the quoted words behind each label.</p></div>`;
    return;
  }
  pane.innerHTML = classifyDetailHtml(item);
  pane.scrollTop = 0;
}

async function renderClassify(view, token) {
  const meta = state.meta;
  const ev = state.evidence;
  view.innerHTML = `
    ${viewHead(2, 'Traceable labels for every item', 'Classification', 'Every evidence item is labelled for settlement timing, evidence type and behavioural themes. Each label carries the words that produced it or a stated basis; when no duration is stated, timing stays unclear rather than guessed.')}
    <section class="card toolbar" aria-label="Filter evidence">
      <div class="field toolbar-search">
        <label for="ev-q">Search the verbatim text</label>
        <input id="ev-q" type="search" maxlength="200" placeholder="e.g. salary, Splitwise, week…" value="${esc(ev.filters.q)}">
      </div>
      <div class="field">
        <label for="ev-timing">Settlement timing</label>
        <select id="ev-timing"><option value="">All timing categories</option>${meta.timing_categories.map((c) => `<option value="${esc(c.key)}" ${ev.filters.timing === c.key ? 'selected' : ''}>${esc(c.short || c.label)}</option>`).join('')}</select>
      </div>
      <div class="field">
        <label for="ev-type">Evidence type</label>
        <select id="ev-type"><option value="">All evidence types</option>${meta.evidence_types.map((t) => `<option value="${esc(t.key)}" ${ev.filters.evidence_type === t.key ? 'selected' : ''}>${esc(t.label)}</option>`).join('')}</select>
      </div>
      <div class="field">
        <label for="ev-theme">Behavioural theme</label>
        <select id="ev-theme"><option value="">All themes</option>${meta.themes.map((t) => `<option value="${esc(t.key)}" ${ev.filters.theme === t.key ? 'selected' : ''}>${esc(t.label)}</option>`).join('')}</select>
      </div>
      <div class="toolbar-foot">
        <span id="ev-count" class="count-label" role="status">Loading…</span>
        <button type="button" class="btn btn-small btn-ghost" id="ev-clear">Clear filters</button>
      </div>
    </section>
    <div class="classify-split" id="classify-split">
      <section class="classify-list" id="ev-list" aria-label="Evidence items"></section>
      <section class="detail-pane card" id="ev-detail" aria-live="polite" aria-label="Classification detail"></section>
    </div>`;

  const applySearch = debounce(async () => {
    ev.dirty = true;
    await reloadClassify();
  }, 260);
  $('#ev-q', view).addEventListener('input', (e) => {
    ev.filters.q = e.target.value.trim();
    applySearch();
  });
  for (const [selector, key] of [['#ev-timing', 'timing'], ['#ev-type', 'evidence_type'], ['#ev-theme', 'theme']]) {
    $(selector, view).addEventListener('change', async (e) => {
      ev.filters[key] = e.target.value;
      ev.dirty = true;
      await reloadClassify();
    });
  }
  $('#ev-clear', view).addEventListener('click', async () => {
    ev.filters = { q: '', timing: '', evidence_type: '', theme: '' };
    ev.dirty = true;
    applySearch.cancel();
    $('#ev-q', view).value = '';
    $('#ev-timing', view).value = '';
    $('#ev-type', view).value = '';
    $('#ev-theme', view).value = '';
    await reloadClassify();
  });
  $('#ev-list', view).addEventListener('click', (e) => {
    const row = e.target.closest('[data-ev-id]');
    if (!row) return;
    ev.selected = row.dataset.evId;
    paintClassifyList();
    paintClassifyDetail();
    const back = $('#ev-back');
    const split = $('#classify-split');
    if (split && split.classList.contains('has-selection') && back && back.offsetParent !== null) back.focus();
  });
  $('#ev-detail', view).addEventListener('click', (e) => {
    if (!e.target.closest('[data-back-list]')) return;
    ev.selected = null;
    paintClassifyList();
    paintClassifyDetail();
    const first = $('#ev-list .ev-row');
    if (first) first.focus();
  });
  if (token !== state.renderSeq) return;
  await reloadClassify();
}

/* --------------------------------------------------------------------------
   10. Mode 3 — Pattern discovery
   -------------------------------------------------------------------------- */
async function loadPatterns() {
  if (state.patterns.dirty || !state.patterns.data) {
    state.patterns.data = await api('/api/patterns');
    state.patterns.dirty = false;
  }
  return state.patterns.data;
}

function barList(title, rows) {
  const body = (rows || []).map((r) => {
    const tone = TIMING_TONE[r.key] || r.tone || 'slate';
    const width = Math.max(0, Math.min(100, num(r.share_pct)));
    return `<div class="bar-row">
      <span class="bar-label"><span class="chip tone-${tone}">${esc(r.short || r.label)}</span></span>
      <span class="bar-track" aria-hidden="true"><span class="bar-fill tone-bg-${tone}" style="width:${width}%"></span></span>
      <span class="bar-num">${r.count} · ${pct1(r.share_pct)}</span>
    </div>`;
  }).join('');
  return `<div class="bar-block"><h3 class="mini-head">${esc(title)}</h3>${body}</div>`;
}

function themeCard(t) {
  const s = t.support || {};
  const es = t.evidence_strength || {};
  const quote = (t.theme_evidence_quotes || [])[0];
  const mix = (t.timing_mix && t.timing_mix.by_units) || [];
  const segments = t.top_segments || [];
  const questions = t.unanswered_questions || [];
  const ids = t.evidence_ids || [];
  return `<article class="card theme-card">
    <div class="theme-head">
      <span class="rank-badge" aria-hidden="true">${esc(t.rank)}</span>
      <div class="theme-title-wrap">
        <h3 class="theme-title">${esc(t.label)}</h3>
        <p class="theme-story">${esc(t.story_name)}</p>
      </div>
      <span class="chip tone-${STRENGTH_TONE[es.level] || 'slate'}">${esc(es.label || es.level || 'Strength n/a')}</span>
    </div>
    <p class="theme-metrics"><strong>${s.support_units ?? 0}</strong> support units · ${s.evidence_items ?? 0} evidence items · ${s.first_hand_units ?? 0} first-hand units · ${t.source_count ?? 0} sources · ${t.counter_example_count ?? 0} counter-examples</p>
    <div class="theme-cols">
      <div><h4 class="mini-head">Problem</h4><p>${esc(t.problem)}</p></div>
      <div><h4 class="mini-head">AI interpretation</h4><p>${esc(t.interpretation)}</p></div>
    </div>
    ${quote ? `<blockquote class="quote-sm">“${esc(quote.quote)}” <span class="quote-src mono">${esc(quote.evidence_id)} · ${esc(quote.source_id)}</span></blockquote>` : ''}
    <div class="theme-mix">
      <span class="mini-head">Timing mix (support units)</span>
      <div class="chip-row">${mix.map((m) => `<span class="chip tone-${TIMING_TONE[m.key] || 'slate'}">${esc(m.label)} · ${m.count}</span>`).join('') || '<span class="small muted">No support units</span>'}</div>
    </div>
    ${segments.length ? `<p class="small muted">Top segments: ${segments.map((x) => `${esc(x.label)} (${x.count})`).join(', ')}</p>` : ''}
    <details class="more"><summary>Nuance, open questions &amp; evidence IDs</summary>
      ${questions.length ? `<p class="mini-head">Unanswered questions</p><ul class="plain-list small">${questions.map((q) => `<li>${esc(q)}</li>`).join('')}</ul>` : ''}
      <p class="mini-head">Evidence IDs (${ids.length})</p>
      <p class="id-list mono">${ids.map(esc).join(' ')}</p>
    </details>
  </article>`;
}

function outcomeCard(o) {
  const support = o.support || {};
  const examples = (o.examples || []).slice(0, 3);
  return `<article class="card outcome-card">
    <div class="outcome-head">
      <span class="chip tone-${TIMING_TONE[o.timing_category] || 'slate'}">${esc(o.short || o.label)}</span>
      <span class="outcome-share">${pct1(o.share_of_support_units_pct)} of support units</span>
    </div>
    <p class="small muted">${support.support_units ?? 0} support units · ${support.evidence_items ?? 0} evidence items · ${support.first_hand_units ?? 0} first-hand units</p>
    <p>${esc(o.interpretation)}</p>
    ${o.unsettled_items_within_category ? `<p class="small muted">${o.unsettled_items_within_category} of these items describe money not yet settled.</p>` : ''}
    ${examples.length
      ? `<ul class="example-list">${examples.map((ex) => `<li>“${esc(truncate(ex.excerpt, 200))}” <span class="mono muted">${esc(ex.evidence_id)}</span></li>`).join('')}</ul>`
      : (o.empty_note ? `<p class="small muted">${esc(o.empty_note)}</p>` : '')}
  </article>`;
}

async function renderPatterns(view, token) {
  const p = await loadPatterns();
  if (token !== state.renderSeq) return;
  const c = p.corpus || {};
  const td = p.timing_distribution || {};
  const clarity = td.timing_clarity || {};
  const supportMethod = p.support_method || {};
  view.innerHTML = `
    ${viewHead(3, 'What repeats across the loaded evidence', 'Pattern discovery', 'Counts, timing splits and theme patterns over the loaded convenience sample. Every count describes this corpus only and is never a market rate; patterns are associations, not causes.')}

    <section class="stat-grid" aria-label="Corpus snapshot">
      ${statTile('Evidence items', c.evidence_total ?? '—', 'verbatim public excerpts')}
      ${statTile('Public sources', c.source_total ?? '—', 'traceable URLs')}
      ${statTile('Distinct discussions', c.discussion_total ?? '—', 'counted once unless confirmed', 'teal')}
      ${statTile('Support units', c.support_units_total ?? '—', 'distinct counting units', 'teal')}
      ${statTile('Human-validated items', c.human_validated ?? '—', 'reviewed in Mode 5', 'blue')}
      ${statTile('Timing classifiable', pct1(clarity.support_units_pct), 'of support units state a duration', 'amber')}
    </section>

    <section class="card" aria-labelledby="timing-dist-title">
      <h2 class="card-title" id="timing-dist-title">Settlement timing in the loaded corpus</h2>
      <p class="card-lede">Share of support units and of evidence items in each timing category. “Unclear” is kept visible rather than dropped: it is the honest answer when the text states no duration.</p>
      <div class="grid-2 grid-tight">
        ${barList('By support unit', td.by_support_units)}
        ${barList('By evidence item', td.by_evidence)}
      </div>
      <p class="note">${esc(td.note || '')}${td.unsettled_evidence != null ? ` ${td.unsettled_evidence} evidence items describe money not yet settled; ${td.vague_delay_evidence} describe a vague delay with no stated duration.` : ''}</p>
      <details class="more"><summary>How support units are counted</summary>
        <p class="small">${esc(supportMethod.summary || '')}</p>
        <ul class="plain-list small">
          <li><strong>Default unit:</strong> ${esc(supportMethod.default_unit || '')}</li>
          <li><strong>Confirmed:</strong> ${esc(supportMethod.confirmed_unit || '')}</li>
          <li><strong>Never independent:</strong> ${esc(supportMethod.never_counts_as_independent || '')}</li>
        </ul>
      </details>
    </section>

    <section aria-labelledby="theme-patterns-title">
      <h2 class="section-title" id="theme-patterns-title">Theme patterns</h2>
      <p class="section-lede">Ranked by support units. Problem statements and interpretations are AI synthesis over counted evidence; quotes are verbatim. Open “Nuance, open questions &amp; evidence IDs” for counter-examples and the underlying IDs.</p>
      <div class="stack">${(p.theme_patterns || []).map(themeCard).join('')}</div>
    </section>

    <section aria-labelledby="outcome-patterns-title">
      <h2 class="section-title" id="outcome-patterns-title">Settlement outcome patterns</h2>
      <p class="section-lede">What the evidence says about each settlement-timing outcome, including the large “unclear” bucket.</p>
      <div class="grid-2 grid-tight">${(p.outcome_patterns || []).map(outcomeCard).join('')}</div>
    </section>

    <section class="grid-2 grid-tight" aria-label="Nuance and caveats">
      <div class="card">
        <h2 class="card-title">Contradictions &amp; nuance</h2>
        <ul class="plain-list contradiction-list">${(p.contradictions_and_nuance || []).map((x) => `<li><strong>${esc(x.title)}</strong><p class="small">${esc(x.detail)}</p>${(x.evidence_ids || []).length ? `<p class="id-list mono">${x.evidence_ids.map(esc).join(' ')}</p>` : ''}</li>`).join('')}</ul>
      </div>
      <div class="card card-tint">
        <h2 class="card-title">Caveats before you quote a number</h2>
        <ul class="plain-list">${(p.caveats || []).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
      </div>
    </section>`;
}

/* --------------------------------------------------------------------------
   11. Mode 4 — Opportunity analysis
   -------------------------------------------------------------------------- */
async function loadOpportunities() {
  if (state.opportunities.dirty || !state.opportunities.data) {
    state.opportunities.data = await api('/api/opportunities');
    state.opportunities.dirty = false;
  }
  return state.opportunities.data;
}

function oppCard(o, data) {
  const weights = data.weights || {};
  const labels = data.weight_labels || {};
  const support = o.evidence_support || {};
  const details = o.score_details || {};
  const scores = o.scores || {};
  const constraint = o.constraint_check || {};
  const ids = o.evidence_ids || [];
  const sources = o.source_ids || [];
  const scoreRows = SCORE_DIMS.map((dim) => {
    const score = num(scores[dim]);
    const weight = Math.round(num(weights[dim]) * 100);
    return `<div class="score-row">
      <span class="score-name">${esc(labels[dim] || dim)} <span class="muted">(${weight}%)</span></span>
      <span class="score-track" aria-hidden="true"><span class="score-fill" style="width:${Math.max(0, Math.min(100, score * 20))}%"></span></span>
      <span class="score-val">${score}/5</span>
    </div>`;
  }).join('');

  const hypothesis = Array.isArray(o.what_would_need_to_be_true) ? o.what_would_need_to_be_true : (o.what_would_need_to_be_true ? [o.what_would_need_to_be_true] : []);
  const questions = Array.isArray(o.research_questions) ? o.research_questions : [];
  return `<article class="card opp-card">
    <div class="opp-head">
      <span class="rank-badge" aria-hidden="true">${esc(o.rank)}</span>
      <div class="opp-title-wrap">
        <p class="eyebrow">${esc(o.theme_label || o.theme)} · unvalidated hypothesis</p>
        <h2 class="opp-title">${esc(o.title)}</h2>
      </div>
      <div class="opp-index" title="Weighted index, range 20–100"><span class="opp-index-num">${Math.round(num(o.weighted_index))}</span><span class="opp-index-label">index / 100</span></div>
    </div>
    <p class="opp-hyp">${esc(o.hypothesis)}</p>
    <div class="score-grid">${scoreRows}</div>
    <div class="chip-row opp-meta">
      <span class="chip tone-${num(o.confidence) >= 4 ? 'teal' : num(o.confidence) >= 3 ? 'amber' : 'slate'}">Confidence ${esc(o.confidence)}/5</span>
      <span class="chip tone-outline">${support.support_units ?? 0} support units</span>
      <span class="chip tone-outline">${support.first_hand_units ?? 0} first-hand units</span>
      <span class="chip tone-outline">${support.source_count ?? 0} sources</span>
    </div>
    <p class="constraint-note"><strong>Constraint check:</strong> ${esc(constraint.note || (constraint.within_constraints ? 'Within the fixed constraints.' : 'Check the constraints before acting.'))}</p>
    <details class="more"><summary>Scoring detail, mechanism &amp; evidence IDs</summary>
      ${o.mechanism ? `<p class="small"><strong>Mechanism (hypothesised):</strong> ${esc(o.mechanism)}</p>` : ''}
      <ul class="plain-list small">${SCORE_DIMS.map((dim) => `<li><strong>${esc(labels[dim] || dim)} — ${esc(scores[dim])}/5:</strong> ${esc((details[dim] && details[dim].rationale) || '')} <span class="muted">(${esc((details[dim] && details[dim].source) || 'analyst judgement')})</span></li>`).join('')}</ul>
      ${details.confidence && details.confidence.rationale ? `<p class="small muted">Confidence: ${esc(details.confidence.rationale)}.</p>` : ''}
      ${hypothesis.length ? `<p class="mini-head">What would need to be true</p><ul class="plain-list small">${hypothesis.map((h) => `<li>${esc(h)}</li>`).join('')}</ul>` : ''}
      ${questions.length ? `<p class="mini-head">Research questions</p><ul class="plain-list small">${questions.map((q) => `<li>${esc(q)}</li>`).join('')}</ul>` : ''}
      <p class="mini-head">Evidence IDs (${ids.length})</p>
      <p class="id-list mono">${ids.map(esc).join(' ')}</p>
      <p class="mini-head">Source IDs (${sources.length})</p>
      <p class="id-list mono">${sources.map(esc).join(' ')}</p>
    </details>
  </article>`;
}

async function renderOpportunities(view, token) {
  const data = await loadOpportunities();
  if (token !== state.renderSeq) return;
  const rubric = data.scoring_rubric || {};
  const formula = data.formula || {};
  view.innerHTML = `
    ${viewHead(4, 'Where the evidence points next', 'Opportunity analysis', 'Each theme pattern becomes a testable opportunity hypothesis, scored on support, impact, relevance to seven-day settlement, evidence quality and influenceability within the fixed constraints. None of these is a recommendation or a proven cause.')}
    <section class="callout callout-warn" aria-labelledby="opp-disclaimer-title">
      <h2 class="callout-title" id="opp-disclaimer-title">Read these as hypotheses, not a roadmap</h2>
      <p class="small">${esc(data.disclaimer || '')}</p>
      <p class="small">Fixed constraints: ${(data.constraints || []).map(esc).join(' · ')}.</p>
    </section>
    <div class="stack">${(data.opportunities || []).map((o) => oppCard(o, data)).join('')}</div>
    <section class="card card-tint" aria-labelledby="opp-rubric-title">
      <h2 class="card-title" id="opp-rubric-title">How opportunities are scored</h2>
      <p class="small"><strong>Weighted index:</strong> ${esc(formula.index || '')} · <strong>Scale:</strong> ${esc(rubric.scale || '')}</p>
      <ul class="plain-list small">${SCORE_DIMS.map((dim) => `<li><strong>${esc((data.weight_labels || {})[dim] || dim)} (${Math.round(num((data.weights || {})[dim]) * 100)}%):</strong> ${esc(rubric[dim] || '')}</li>`).join('')}</ul>
      <p class="note">Only the support score and the evidence-quality score are computed from the corpus. Impact, relevance and influenceability are labelled analyst judgements. ${esc(rubric.confidence || '')}</p>
    </section>`;
}

/* --------------------------------------------------------------------------
   12. Mode 5 — Evidence validation
   -------------------------------------------------------------------------- */
async function loadValidateItems() {
  if (state.validate.dirty || !state.validate.items) {
    const data = await api('/api/evidence');
    state.validate.items = data.items || [];
    state.validate.dirty = false;
  }
  return state.validate.items;
}

function validateVisibleItems() {
  const v = state.validate;
  const items = v.items || [];
  if (v.filter === 'queue') return items.filter((it) => !it.human_validated);
  if (v.filter === 'validated') return items.filter((it) => it.human_validated);
  return items;
}

function ensureValidateSelection() {
  const visible = validateVisibleItems();
  if (!visible.some((it) => it.id === state.validate.selected)) {
    state.validate.selected = visible.length ? visible[0].id : null;
  }
}

function applyValidateFocus() {
  const v = state.validate;
  if (v.focusId) {
    const hit = (v.items || []).find((it) => it.id === v.focusId);
    if (hit) {
      v.filter = hit.human_validated ? 'validated' : 'queue';
      v.selected = hit.id;
    }
    v.focusId = null;
    return;
  }
  ensureValidateSelection();
}

function replaceValidateItem(updated) {
  const items = state.validate.items || [];
  const idx = items.findIndex((it) => it.id === updated.id);
  if (idx >= 0) items[idx] = { ...items[idx], ...updated };
  else items.unshift(updated);
  state.validate.items = items;
}

function focusValidateSelection() {
  const active = $('#val-list .ev-row.is-active');
  if (active) active.focus();
}

function automaticOf(item) {
  const auto = item.auto_json;
  if (auto && typeof auto === 'object' && Object.keys(auto).length) return auto;
  if (item.auto_timing_category) {
    return {
      timing_category: item.auto_timing_category,
      evidence_type: item.auto_evidence_type,
      themes: item.auto_themes || [],
    };
  }
  return null;
}

function validateFormHtml(item) {
  const meta = state.meta;
  const selectedThemes = new Set(item.themes || []);
  const auto = automaticOf(item);
  const autoBlock = auto ? `<div class="auto-box">
      <h3 class="mini-head">Automatic analysis <span class="muted">(preserved, never overwritten)</span></h3>
      <div class="chip-row">${timingChip(auto.timing_category)}${chip(evidenceTypeLabel(auto.evidence_type), 'slate')}${themeChips(auto.themes)}</div>
      ${auto.timing_evidence ? `<p class="small muted">Timing quote: “${esc(auto.timing_evidence)}”</p>` : ''}
    </div>` : '';
  return `
    <div class="detail-head">
      <div>
        <span class="eyebrow">Review item</span>
        <h2 class="detail-id mono">${esc(item.id)} <span class="muted">· ${esc(item.source_id)}</span></h2>
      </div>
      <div class="chip-row">${item.human_validated ? chip('Human-validated', 'blue') : chip('Awaiting validation', 'outline')}${timingChip(item.timing_category)}</div>
    </div>
    <blockquote class="quote-full">${esc(item.excerpt)}</blockquote>
    <p class="small muted">${extLink(item.url, 'Open public source ↗')} · the excerpt is read-only</p>
    ${autoBlock}
    <form id="validate-form" novalidate>
      <div class="form-grid">
        <div class="field">
          <label for="v-timing">Settlement timing</label>
          <select id="v-timing" name="timing_category">${meta.timing_categories.map((c) => `<option value="${esc(c.key)}" ${c.key === item.timing_category ? 'selected' : ''}>${esc(c.short || c.label)}</option>`).join('')}</select>
        </div>
        <div class="field">
          <label for="v-type">Evidence type</label>
          <select id="v-type" name="evidence_type">${meta.evidence_types.map((t) => `<option value="${esc(t.key)}" ${t.key === item.evidence_type ? 'selected' : ''}>${esc(t.label)}</option>`).join('')}</select>
        </div>
        <div class="field">
          <label for="v-role">Role of the speaker</label>
          <select id="v-role" name="role">${meta.roles.map((r) => `<option value="${esc(r.key)}" ${r.key === item.role ? 'selected' : ''}>${esc(r.label)}</option>`).join('')}</select>
        </div>
        <div class="field">
          <label for="v-segment">Relationship segment</label>
          <select id="v-segment" name="segment">${meta.segments.map((s) => `<option value="${esc(s.key)}" ${s.key === item.segment ? 'selected' : ''}>${esc(s.label)}</option>`).join('')}</select>
        </div>
      </div>
      <fieldset class="field theme-fieldset">
        <legend>Behavioural themes <span class="opt">select all that apply</span></legend>
        <div class="theme-checks">${meta.themes.map((t) => `<label class="theme-check"><input type="checkbox" name="themes" value="${esc(t.key)}" ${selectedThemes.has(t.key) ? 'checked' : ''}> <span>${esc(t.label)}</span></label>`).join('')}</div>
      </fieldset>
      <label class="check" for="v-independent">
        <input type="checkbox" id="v-independent" name="independent_experience" ${item.independent_experience ? 'checked' : ''}>
        <span><strong>Independent first-hand experience</strong><span class="help">Counts as its own support unit; unticked items share one unit per discussion.</span></span>
      </label>
      <div class="field">
        <label for="v-notes">Reviewer notes <span class="opt">optional, max 1,000 characters</span></label>
        <textarea id="v-notes" name="human_notes" rows="3" maxlength="1000" placeholder="Why you changed or confirmed a label…">${esc(item.human_notes || '')}</textarea>
      </div>
      <p id="validate-error" class="form-error" role="alert" hidden></p>
      <div class="form-actions">
        <button type="submit" class="btn btn-primary" id="validate-save">Save validation</button>
        ${item.human_validated ? '<button type="button" class="btn btn-ghost" id="validate-reset">Restore automatic labels</button>' : ''}
      </div>
      <p class="small muted">Saving marks the item human-validated and updates the final labels used by patterns, opportunities and the report. The automatic analysis above is kept so it can be restored.</p>
    </form>`;
}

function paintValidateSummary() {
  const host = $('#val-summary');
  if (!host) return;
  const items = state.validate.items || [];
  const total = items.length;
  const done = items.filter((it) => it.human_validated).length;
  const queue = total - done;
  const width = total ? (done / total) * 100 : 0;
  host.innerHTML = `<section class="card validate-summary" aria-label="Validation progress">
    <div class="validate-summary-top">
      <div><span class="eyebrow">Validation progress</span><p class="validate-count"><strong>${done}</strong> of ${total} items human-validated <span class="muted">· ${queue} in the queue</span></p></div>
      <div class="chip-row"><span class="chip tone-blue">${done} validated</span><span class="chip tone-outline">${queue} awaiting</span></div>
    </div>
    <div class="progress" role="img" aria-label="${done} of ${total} items human-validated"><span class="progress-fill" style="width:${width.toFixed(1)}%"></span></div>
    <p class="small muted">Items marked automatic are engine output only. Human-validated items keep their automatic analysis in <code>auto_json</code> for comparison and restore.</p>
  </section>`;
}

function paintValidateTabs() {
  const host = $('#val-tabs');
  if (!host) return;
  const items = state.validate.items || [];
  const done = items.filter((it) => it.human_validated).length;
  const counts = { queue: items.length - done, validated: done, all: items.length };
  const tabs = [['queue', 'Queue'], ['validated', 'Validated'], ['all', 'All']];
  host.innerHTML = tabs.map(([key, label]) => {
    const active = state.validate.filter === key;
    return `<button type="button" role="tab" class="filter-tab${active ? ' is-active' : ''}" data-vfilter="${key}" aria-selected="${active ? 'true' : 'false'}">${label} <span class="filter-count">${counts[key]}</span></button>`;
  }).join('');
}

function paintValidateList() {
  const host = $('#val-list');
  if (!host) return;
  const visible = validateVisibleItems();
  if (!visible.length) {
    const msg = state.validate.filter === 'queue'
      ? ['Queue is clear', 'Every loaded item has been human-validated. Switch to “All” or “Validated” to review one again.']
      : state.validate.filter === 'validated'
        ? ['Nothing validated yet', 'Validate an item from the queue and it will be listed here.']
        : ['No evidence loaded', 'Ingest a public comment in Mode 1 first.'];
    host.innerHTML = emptyState(msg[0], msg[1]);
    return;
  }
  host.innerHTML = visible.map((it) => {
    const active = state.validate.selected === it.id;
    return `<button type="button" class="ev-row${active ? ' is-active' : ''}" data-val-id="${esc(it.id)}" aria-pressed="${active ? 'true' : 'false'}">
      <span class="ev-row-top"><span class="mono ev-id">${esc(it.id)}</span>${timingChip(it.timing_category)}${it.human_validated ? '<span class="chip tone-blue">Validated</span>' : '<span class="chip tone-outline">Automatic</span>'}</span>
      <span class="ev-excerpt">${esc(truncate(it.excerpt, 150))}</span>
    </button>`;
  }).join('');
  host.scrollTop = 0;
}

function paintValidateForm() {
  const pane = $('#val-form');
  if (!pane) return;
  const item = (state.validate.items || []).find((it) => it.id === state.validate.selected) || null;
  if (!item) {
    pane.innerHTML = `<div class="detail-empty"><span class="detail-empty-icon" aria-hidden="true">${ICONS.validate}</span><p class="empty-title">Nothing selected to review</p><p class="small muted">Pick an item from the queue to confirm or correct its labels.</p></div>`;
    return;
  }
  pane.innerHTML = validateFormHtml(item);
  const form = $('#validate-form', pane);
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    saveValidation(item);
  });
  const resetBtn = $('#validate-reset', pane);
  if (resetBtn) resetBtn.addEventListener('click', () => resetValidation(item));
}

function paintValidate() {
  if (state.tab !== 'validate') return;
  paintValidateSummary();
  paintValidateTabs();
  paintValidateList();
  paintValidateForm();
}

async function saveValidation(item) {
  if (state.validate.saving) return;
  const form = $('#validate-form');
  if (!form) return;
  const errEl = $('#validate-error', form);
  const fd = new FormData(form);
  const body = {
    timing_category: String(fd.get('timing_category') || ''),
    evidence_type: String(fd.get('evidence_type') || ''),
    role: String(fd.get('role') || ''),
    segment: String(fd.get('segment') || ''),
    themes: fd.getAll('themes').map(String),
    independent_experience: Boolean(form.elements.independent_experience && form.elements.independent_experience.checked),
    human_notes: String(fd.get('human_notes') || '').trim(),
  };
  state.validate.saving = true;
  const btn = $('#validate-save', form);
  if (btn) { btn.disabled = true; btn.textContent = 'Saving…'; }
  try {
    const res = await api(`/api/evidence/${encodeURIComponent(item.id)}`, { method: 'PATCH', body });
    state.validate.saving = false;
    replaceValidateItem(res.evidence);
    invalidate(['evidence', 'patterns', 'opportunities', 'report']);
    paintValidate();
    focusValidateSelection();
    toast(res.message || `Saved human review for ${item.id}.`);
  } catch (err) {
    state.validate.saving = false;
    if (btn) { btn.disabled = false; btn.textContent = 'Save validation'; }
    if (errEl) { errEl.textContent = err.message || 'Could not save the validation.'; errEl.hidden = false; }
  }
}

async function resetValidation(item) {
  if (state.validate.saving) return;
  state.validate.saving = true;
  try {
    const res = await api(`/api/evidence/${encodeURIComponent(item.id)}/reset`, { method: 'POST' });
    state.validate.saving = false;
    replaceValidateItem(res.evidence);
    invalidate(['evidence', 'patterns', 'opportunities', 'report']);
    paintValidate();
    focusValidateSelection();
    toast(res.message || `Restored the automatic analysis for ${item.id}.`);
  } catch (err) {
    state.validate.saving = false;
    const errEl = $('#validate-error');
    if (errEl) { errEl.textContent = err.message || 'Could not restore the automatic analysis.'; errEl.hidden = false; }
  }
}

async function renderValidate(view, token) {
  view.innerHTML = `
    ${viewHead(5, 'A human check on every label', 'Evidence validation', 'Confirm or correct what the engine recorded for an item: settlement timing, evidence type, themes, role and segment. Saving marks the item human-validated and updates the final labels; the automatic analysis is preserved and can be restored. Validating a label is not validating the underlying claim.')}
    <div id="val-summary"></div>
    <div class="validate-split">
      <section class="queue-pane card" aria-label="Validation queue">
        <div class="filter-tabs" id="val-tabs" role="tablist" aria-label="Filter items"></div>
        <div id="val-list" class="val-list"></div>
      </section>
      <section class="detail-pane card" id="val-form" aria-live="polite" aria-label="Validation form"></section>
    </div>`;
  $('#val-tabs', view).addEventListener('click', (e) => {
    const btn = e.target.closest('[data-vfilter]');
    if (!btn) return;
    state.validate.filter = btn.dataset.vfilter;
    paintValidate();
  });
  $('#val-list', view).addEventListener('click', (e) => {
    const row = e.target.closest('[data-val-id]');
    if (!row) return;
    state.validate.selected = row.dataset.valId;
    paintValidateList();
    paintValidateForm();
  });
  try {
    await loadValidateItems();
  } catch (err) {
    const list = $('#val-list', view);
    if (list) list.innerHTML = emptyState('Could not load evidence', err.message || '');
    return;
  }
  if (token !== state.renderSeq) return;
  applyValidateFocus();
  paintValidate();
}

/* --------------------------------------------------------------------------
   13. Mode 6 — AI quality evaluation (author-confirmed golden set)
   -------------------------------------------------------------------------- */
async function loadQuality() {
  if (state.quality.dirty || !state.quality.data) {
    state.quality.data = await api('/api/golden-set');
    state.quality.dirty = false;
  }
  return state.quality.data;
}

function ciText(acc) {
  const ci = (acc && acc.ci95) || {};
  return `Wilson 95% CI ${num(ci.low_pct).toFixed(1)}–${num(ci.high_pct).toFixed(1)}%`;
}

function metricCard(label, value, pctText, sub, tone = '') {
  return `<div class="metric-card${tone ? ` metric-${tone}` : ''}">
    <span class="eyebrow">${esc(label)}</span>
    <span class="metric-value">${esc(value)}</span>
    ${pctText ? `<span class="metric-pct">${esc(pctText)}</span>` : ''}
    <span class="metric-sub">${esc(sub)}</span>
  </div>`;
}

function selectionTable(d) {
  const rows = [
    { label: 'All items', ...d.summary },
    ...(d.by_selection || []),
  ];
  return `<div class="table-wrap"><table class="data-table">
    <thead><tr><th scope="col">Selection</th><th scope="col">n</th><th scope="col">Timing</th><th scope="col">Evidence type</th><th scope="col">Themes exact</th><th scope="col">Agreement / partial / disagreement / error</th><th scope="col">Macro Jaccard</th></tr></thead>
    <tbody>${rows.map((r) => `<tr>
      <th scope="row">${esc(r.label || 'All items')}</th>
      <td>${r.n}</td>
      <td>${r.timing.correct}/${r.timing.n} · ${pct1(r.timing.pct)}</td>
      <td>${r.evidence_type.correct}/${r.evidence_type.n} · ${pct1(r.evidence_type.pct)}</td>
      <td>${r.themes_exact.correct}/${r.themes_exact.n} · ${pct1(r.themes_exact.pct)}</td>
      <td>${r.outcomes.agreement} / ${r.outcomes.partial} / ${r.outcomes.disagreement} / ${r.outcomes.error}</td>
      <td>${pct1(r.macro_jaccard_pct)}</td>
    </tr>`).join('')}</tbody>
  </table></div>`;
}

function confusionMatrix(m) {
  const labels = m.labels || [];
  const names = m.label_names || {};
  const rows = m.rows_gold || {};
  const head = labels.map((c) => `<th scope="col">${esc(names[c] || c)}</th>`).join('');
  const body = labels.map((r) => {
    const cells = labels.map((c) => {
      const count = num((rows[r] || {})[c]);
      const isDiag = r === c;
      const cls = isDiag && count ? 'matrix-correct' : (!isDiag && count ? 'matrix-error' : 'matrix-zero');
      const text = !isDiag && count ? `${count} ✱` : String(count);
      return `<td class="${cls}">${text}</td>`;
    }).join('');
    return `<tr><th scope="row">${esc(names[r] || r)}</th>${cells}<td class="matrix-total">${num((m.row_totals || {})[r])}</td></tr>`;
  }).join('');
  const totals = labels.map((c) => `<td class="matrix-total">${num((m.col_totals || {})[c])}</td>`).join('');
  return `<div class="table-wrap"><table class="data-table matrix">
    <thead><tr><th scope="col">Author label ↓ / Engine →</th>${head}<th scope="col">Total</th></tr></thead>
    <tbody>${body}<tr class="matrix-totals"><th scope="row">Total</th>${totals}<td>${m.correct} correct</td></tr></tbody>
  </table></div>
  <p class="note">${esc(m.note || '')} ✱ = off-diagonal count (timing disagreement).</p>`;
}

function themeTable(themes) {
  const micro = themes.micro || {};
  const rows = (themes.per_theme || []).map((t) => `<tr>
    <th scope="row">${esc(t.label)}</th><td>${t.gold}</td><td>${t.predicted}</td><td>${t.tp}</td><td>${t.fp}</td><td>${t.fn}</td>
    <td>${t.precision_pct == null ? '—' : pct1(t.precision_pct)}</td><td>${t.recall_pct == null ? '—' : pct1(t.recall_pct)}</td>
  </tr>`).join('');
  return `<p class="small"><strong>Micro across all theme labels:</strong> precision ${pct1(micro.precision_pct)} · recall ${pct1(micro.recall_pct)} · F1 ${pct1(micro.f1_pct)} · tp ${micro.tp} · fp ${micro.fp} · fn ${micro.fn} · ${micro.n_theme_labels} author-confirmed theme labels</p>
  <div class="table-wrap"><table class="data-table">
    <thead><tr><th scope="col">Theme</th><th scope="col">Gold</th><th scope="col">Predicted</th><th scope="col">TP</th><th scope="col">FP</th><th scope="col">FN</th><th scope="col">Precision</th><th scope="col">Recall</th></tr></thead>
    <tbody>${rows}</tbody>
  </table></div>`;
}

function correctedCard(c) {
  const ai = c.ai_output || {};
  const cor = c.corrected_output || {};
  return `<article class="card correct-card" aria-labelledby="corr-${esc(c.id)}">
    <div class="correct-head">
      <div>
        <span class="eyebrow">${esc(c.id)} · ${esc(String(c.kind || 'timing disagreement').replace(/_/g, ' '))}</span>
        <h3 class="correct-title" id="corr-${esc(c.id)}">Engine timing label rejected in author review</h3>
      </div>
      <span class="chip tone-amber">Corrected AI output</span>
    </div>
    <blockquote class="quote-full">${esc(c.text)}</blockquote>
    <p class="small muted">${extLink(c.url, 'Open public source ↗')} · ${esc(c.source_id || '')} / ${esc(c.evidence_id || '')}${c.published_date ? ` · ${esc(c.published_date)}` : ''}</p>
    <div class="vs-grid">
      <div class="vs-box vs-wrong">
        <h4 class="mini-head">Engine said <span class="muted">(${esc(ai.engine || 'deterministic analyzer, no LLM')})</span></h4>
        <div class="chip-row">${timingChip(ai.timing_category)}${chip(evidenceTypeLabel(ai.evidence_type), 'slate')}${themeChips(ai.themes)}</div>
        ${ai.timing_evidence ? `<p class="small muted">Timing quote: “${esc(ai.timing_evidence)}”</p>` : `<p class="small muted">Basis: ${esc(basisLabel(ai.timing_basis))} — no verbatim timing signal was captured.</p>`}
      </div>
      <div class="vs-box vs-right">
        <h4 class="mini-head">Author-confirmed label</h4>
        <div class="chip-row">${timingChip(cor.timing_category)}${chip(evidenceTypeLabel(cor.evidence_type), 'slate')}${themeChips(cor.themes)}</div>
        <p class="small muted">Confirmed as drafted by the study author on 25 Dec 2026.</p>
      </div>
    </div>
    <p class="what-wrong"><strong>What was wrong:</strong> ${esc(c.what_was_wrong || '')}</p>
    <p class="small muted">${esc(c.status || '')}</p>
  </article>`;
}

function goldenItemRow(it) {
  const g = it.gold || {};
  const e = it.engine || {};
  const oc = OUTCOME[it.outcome] || { label: String(it.outcome || ''), tone: 'slate' };
  const extraThemes = it.false_positive_themes || [];
  const missedThemes = it.missed_themes || [];
  const issues = it.issues || [];
  return `<details class="g-item">
    <summary>
      <span class="mono g-id">${esc(it.id)}</span>
      <span class="chip tone-${oc.tone}">${esc(oc.label)}</span>
      <span class="g-excerpt">${esc(truncate(it.text, 150))}</span>
      <span class="g-src mono muted">${esc(it.source_id || '')}</span>
    </summary>
    <div class="g-body">
      <blockquote class="quote-full">${esc(it.text)}</blockquote>
      <p class="small muted">${extLink(it.url, 'Open public source ↗')} · ${esc(String(it.selection || '').replace(/_/g, ' '))}${it.stratum ? ` · ${esc(it.stratum)}` : ''}${it.difficulty ? ` · ${esc(it.difficulty)}` : ''}${it.published_date ? ` · ${esc(it.published_date)}` : ''}</p>
      <div class="vs-grid">
        <div class="vs-box">
          <h4 class="mini-head">Author-confirmed label</h4>
          <div class="chip-row">${timingChip(g.timing_category)}${chip(evidenceTypeLabel(g.evidence_type), 'slate')}${themeChips(g.themes)}</div>
          ${g.timing_rationale ? `<p class="small"><strong>Timing:</strong> ${esc(g.timing_rationale)}</p>` : ''}
          ${g.evidence_type_rationale ? `<p class="small"><strong>Evidence type:</strong> ${esc(g.evidence_type_rationale)}</p>` : ''}
          ${g.theme_rationale ? `<p class="small"><strong>Themes:</strong> ${esc(g.theme_rationale)}</p>` : ''}
        </div>
        <div class="vs-box">
          <h4 class="mini-head">Engine output</h4>
          <div class="chip-row">${timingChip(e.timing_category)}${chip(evidenceTypeLabel(e.evidence_type), 'slate')}${themeChips(e.themes)}</div>
          ${e.timing_evidence ? `<p class="small"><strong>Timing quote:</strong> “${esc(e.timing_evidence)}”</p>` : `<p class="small muted">Timing basis: ${esc(basisLabel(e.timing_basis))}</p>`}
          ${e.evidence_type_basis ? `<p class="small muted">Evidence-type basis: ${esc(basisLabel(e.evidence_type_basis))}</p>` : ''}
        </div>
      </div>
      ${issues.length
        ? `<p class="small"><strong>Mismatch:</strong> ${esc(issues.map((x) => String(x).replace(/_/g, ' ')).join(', '))}${extraThemes.length ? ` · extra themes: ${esc(extraThemes.map(themeLabel).join(', '))}` : ''}${missedThemes.length ? ` · missed themes: ${esc(missedThemes.map(themeLabel).join(', '))}` : ''}</p>`
        : '<p class="small muted">Timing, evidence type and theme set all match the author-confirmed label.</p>'}
    </div>
  </details>`;
}

async function renderQuality(view, token) {
  const d = await loadQuality();
  if (token !== state.renderSeq) return;
  const md = d.metadata || {};
  const s = d.summary || {};
  const themes = d.theme_metrics || {};
  const micro = themes.micro || {};
  const outcomes = s.outcomes || {};
  view.innerHTML = `
    ${viewHead(6, 'How reliable is the classifier?', 'AI quality evaluation', 'The frozen deterministic analyzer scored against an author-confirmed 22-item golden set drawn from Splitwise-scoped public evidence. Labels were AI-drafted and confirmed as drafted by the study author — single labeler, no independent second annotator.')}

    <section class="callout callout-info" aria-labelledby="prov-title">
      <h2 class="callout-title" id="prov-title">How to read this evaluation</h2>
      <p class="small"><strong>Label provenance:</strong> ${esc(md.labeler || '')}</p>
      <div class="chip-row">
        <span class="chip tone-green">Golden set v${esc(md.golden_set_version || '1.0')}</span>
        <span class="chip tone-outline">${esc(md.llm_calls ?? 0)} LLM calls</span>
        <span class="chip tone-outline">Frozen analyzer · not tuned on this set</span>
        <span class="chip tone-outline">Not persisted to the app database</span>
        <span class="chip tone-outline">n = ${esc(s.n ?? '—')} · non-probability sample</span>
        <span class="chip tone-outline">Evaluated ${esc(fmtDate(md.evaluated_at))}</span>
      </div>
      <p class="small muted">${esc(md.status || '')}</p>
      <details class="more"><summary>Caveats &amp; disclosure</summary><ul class="plain-list small">${(md.caveats || []).map((c) => `<li>${esc(c)}</li>`).join('')}</ul></details>
    </section>

    <section class="card" aria-labelledby="headline-title">
      <h2 class="card-title" id="headline-title">Headline metrics</h2>
      <div class="metric-grid">
        ${metricCard('Timing agreement', `${s.timing.correct}/${s.timing.n}`, pct1(s.timing.pct), ciText(s.timing), 'teal')}
        ${metricCard('Evidence type agreement', `${s.evidence_type.correct}/${s.evidence_type.n}`, pct1(s.evidence_type.pct), ciText(s.evidence_type), 'blue')}
        ${metricCard('Theme set exact match', `${s.themes_exact.correct}/${s.themes_exact.n}`, pct1(s.themes_exact.pct), ciText(s.themes_exact), 'violet')}
        ${metricCard('Theme overlap', '—', pct1(s.macro_jaccard_pct), 'macro Jaccard: mean per-item theme-set overlap')}
        ${metricCard('Theme capture (micro)', `F1 ${pct1(micro.f1_pct)}`, `P ${pct1(micro.precision_pct)} · R ${pct1(micro.recall_pct)}`, `tp ${micro.tp ?? '—'} · fp ${micro.fp ?? '—'} · fn ${micro.fn ?? '—'} · ${micro.n_theme_labels ?? '—'} gold labels`)}
      </div>
      <div class="outcome-block">
        <h3 class="mini-head">Per-item outcome mix (${s.n} items)</h3>
        <div class="outcome-bar" role="img" aria-label="Outcome mix: ${outcomes.agreement} agreement, ${outcomes.partial} partial, ${outcomes.disagreement} disagreement, ${outcomes.error} error">
          ${OUTCOME_ORDER.map((k) => (outcomes[k] ? `<span class="outcome-seg tone-bg-${OUTCOME[k].tone}" style="width:${(outcomes[k] / s.n) * 100}%"></span>` : '')).join('')}
        </div>
        <ul class="legend">${OUTCOME_ORDER.map((k) => `<li><span class="legend-dot tone-bg-${OUTCOME[k].tone}" aria-hidden="true"></span><strong>${esc(OUTCOME[k].label)}</strong> ${outcomes[k]} (${pct1((s.outcome_pct || {})[k])})</li>`).join('')}</ul>
        <p class="note">${esc(OUTCOME.agreement.desc)} ${esc(OUTCOME.partial.desc)} ${esc(OUTCOME.disagreement.desc)} An error outranks a disagreement, which outranks a partial.</p>
      </div>
    </section>

    <section class="card" aria-labelledby="selection-title">
      <h2 class="card-title" id="selection-title">Results by selection</h2>
      <p class="card-lede">The 13 stratified-random items and the 9 targeted items are reported separately. All 13 random items carry the timing label “unclear”; the targeted items were chosen for timing-class coverage and adversarial decoys, so they are not a random sample.</p>
      ${selectionTable(d)}
    </section>

    <div class="stack">
      <section class="card" aria-labelledby="matrix-title">
        <h2 class="card-title" id="matrix-title">Timing confusion matrix</h2>
        ${confusionMatrix(d.timing_confusion_matrix || {})}
      </section>
      <section class="card" aria-labelledby="theme-title">
        <h2 class="card-title" id="theme-title">Theme capture</h2>
        ${themeTable(themes)}
        <p class="note">${esc(micro.note || '')} Per-theme counts are tiny (1–9 author-confirmed labels); read them as descriptive, not as estimates.</p>
      </section>
    </div>

    <section aria-labelledby="corrected-title">
      <h2 class="section-title" id="corrected-title">Three timing disagreements — corrected AI outputs</h2>
      <p class="section-lede">These are the three timing disagreements in the set (G18, G19, G20). The rejected output is the deterministic analyzer’s label; no LLM was used. The author reviewed each item and confirmed the corrected label as drafted on 25 Dec 2026.</p>
      <div class="stack">${(d.evidence_log_candidates || []).map(correctedCard).join('')}</div>
    </section>

    <section class="card" aria-labelledby="items-title">
      <h2 class="card-title" id="items-title">All 22 items — labels, engine output and flags</h2>
      <p class="card-lede">Open any row to compare the author-confirmed label with the engine output, see the verbatim excerpt, the source URL and the mismatch flags recorded during author review.</p>
      <div class="g-list">${(d.per_item || []).map(goldenItemRow).join('')}</div>
    </section>

    <p class="footnote">Source artefacts: <code>docs/GOLDEN_SET_EVALUATION.md</code> (full report) · <code>docs/GOLDEN_SET_REVIEW_SHEET.md</code> (review record) · <code>data/golden_set_results.json</code> (machine-readable). The bundled development benchmark (22/22, rules inspected while building, single labeler) is a development-set upper bound only and is not the headline result.</p>`;
}

/* --------------------------------------------------------------------------
   14. Mode 7 — Research reporting
   -------------------------------------------------------------------------- */
async function loadReport() {
  if (state.report.dirty || !state.report.data) {
    const data = await api('/api/report');
    state.report.data = data;
    state.report.html = renderMd(data.markdown || '');
    state.report.dirty = false;
  }
  return state.report;
}

async function renderReport(view, token) {
  const rep = await loadReport();
  if (token !== state.renderSeq) return;
  const hs = (rep.data && rep.data.headline_stats) || {};
  const meta = rep.data && rep.data.meta ? rep.data.meta : {};
  view.innerHTML = `
    ${viewHead(7, 'The evidence, written up with its limits', 'Research reporting', 'The engine composes an eight-section report with a source ledger and an evidence appendix. Every block is labelled direct evidence, AI interpretation, unvalidated hypothesis or method / definition, and counts reflect the current loaded evidence base.')}
    <section class="card report-toolbar" aria-label="Report actions">
      <div class="chip-row">
        <span class="chip tone-teal">${hs.evidence_total ?? '—'} evidence items</span>
        <span class="chip tone-outline">${hs.source_total ?? '—'} public sources</span>
        <span class="chip tone-outline">${hs.discussion_total ?? '—'} discussions</span>
        <span class="chip tone-outline">${hs.support_units_total ?? '—'} support units</span>
        <span class="chip tone-outline">timing classifiable ${pct1(hs.timing_clarity_pct)} of evidence</span>
        ${meta.generated_at ? `<span class="chip tone-outline">generated ${esc(fmtDate(meta.generated_at))}</span>` : ''}
      </div>
      <div class="report-actions">
        <a class="btn btn-small" href="/api/report.md" target="_blank" rel="noopener noreferrer">Open Markdown ↗</a>
        <a class="btn btn-small btn-primary" href="/api/report.md?download=1">Download Markdown</a>
      </div>
    </section>
    <article class="card report-md" aria-label="Research report">${rep.html}</article>`;
}

/* --------------------------------------------------------------------------
   15. Start
   -------------------------------------------------------------------------- */
async function init() {
  buildNav();
  window.addEventListener('hashchange', renderTab);
  const view = $('#view');
  if (view) view.addEventListener('click', onViewClick);
  await boot();
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
else init();
