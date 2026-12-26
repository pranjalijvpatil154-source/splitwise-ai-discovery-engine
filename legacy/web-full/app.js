/* ==========================================================================
   Shared Expense AI Discovery Engine — single-page front end
   No dependencies, no external assets. All dynamic text is escaped before it
   is inserted into the DOM. Hash routes: #/overview, #/ingest, #/evidence,
   #/patterns, #/opportunities, #/quality, #/report.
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
function pct(value, digits = 0) {
  return `${num(value).toFixed(digits)}%`;
}
function truncate(text, max = 160) {
  const s = String(text ?? '').replace(/\s+/g, ' ').trim();
  if (s.length <= max) return s;
  return `${s.slice(0, Math.max(0, max - 1)).trimEnd()}…`;
}
function fmtDate(iso, withTime = true) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  const date = d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
  if (!withTime) return date;
  const time = d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  return `${date}, ${time}`;
}
function plural(n, one, many) {
  return `${n} ${num(n) === 1 ? one : (many || `${one}s`)}`;
}
function debounce(fn, wait = 200) {
  let timer = null;
  const wrapped = (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => { timer = null; fn(...args); }, wait);
  };
  wrapped.cancel = () => { window.clearTimeout(timer); timer = null; };
  return wrapped;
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
function displayUrl(url) {
  return String(url ?? '').replace(/^https?:\/\/(www\.)?/i, '').replace(/\/$/, '');
}
function extLink(url, label, cls = '') {
  const href = safeUrl(url);
  const text = label == null ? truncate(displayUrl(url), 60) : label;
  if (!href) return `<span class="${cls}">${esc(text)}</span>`;
  return `<a class="${cls}" href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(text)}</a>`;
}

/* --------------------------------------------------------------------------
   2. Icons & static navigation model
   -------------------------------------------------------------------------- */
const SVG_OPEN = '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
const ICONS = {
  overview: `${SVG_OPEN}<rect x="3" y="3" width="6" height="6" rx="1.6"/><rect x="11" y="3" width="6" height="6" rx="1.6"/><rect x="3" y="11" width="6" height="6" rx="1.6"/><rect x="11" y="11" width="6" height="6" rx="1.6"/></svg>`,
  ingest: `${SVG_OPEN}<circle cx="10" cy="10" r="7"/><path d="M10 6.5v7M6.5 10h7"/></svg>`,
  evidence: `${SVG_OPEN}<path d="M4 5.5h12M4 10h12M4 14.5h8"/><circle cx="15.5" cy="14.5" r="2.2"/></svg>`,
  patterns: `${SVG_OPEN}<path d="M10 3 3.5 6.5 10 10l6.5-3.5L10 3Z"/><path d="m3.5 10.5 6.5 3.5 6.5-3.5"/><path d="m3.5 14 6.5 3.5L16.5 14"/></svg>`,
  opportunities: `${SVG_OPEN}<circle cx="10" cy="10" r="7"/><circle cx="10" cy="10" r="3.4"/><circle cx="10" cy="10" r="0.8" fill="currentColor"/></svg>`,
  quality: `${SVG_OPEN}<path d="M10 2.8 4 5.2v4.3c0 3.7 2.5 6.5 6 7.7 3.5-1.2 6-4 6-7.7V5.2L10 2.8Z"/><path d="m7.3 10 2 2 3.5-3.8"/></svg>`,
  report: `${SVG_OPEN}<path d="M6 2.8h6l3.5 3.6v10.8H6V2.8Z"/><path d="M12 2.8v3.6h3.5M8.5 10h5M8.5 13h5"/></svg>`,
};

const NAV = [
  { id: 'overview', label: 'Overview', mode: 'Landscape dashboard' },
  { id: 'ingest', label: 'Ingest Evidence', mode: 'Mode 1 · Ingestion' },
  { id: 'evidence', label: 'Evidence Explorer', mode: 'Modes 2 + 5 · Classify & validate' },
  { id: 'patterns', label: 'Pattern Discovery', mode: 'Mode 3 · Patterns' },
  { id: 'opportunities', label: 'Opportunity Analysis', mode: 'Mode 4 · Opportunities' },
  { id: 'quality', label: 'Quality Evaluation', mode: 'Mode 6 · AI evaluation' },
  { id: 'report', label: 'Research Report', mode: 'Mode 7 · Reporting' },
];
const TABS = NAV.map((n) => n.id);

const CT_LABELS = {
  direct_evidence: 'Direct evidence',
  ai_interpretation: 'AI interpretation',
  unvalidated_hypothesis: 'Unvalidated hypothesis',
  method: 'Method / definition',
};
const STRENGTH_TONE = { strong: 'green', moderate: 'teal', emerging: 'amber', thin: 'slate', weak: 'slate' };
const OUTCOME_META = {
  agreement: { label: 'Agreement', tone: 'green', desc: 'Timing, evidence type and theme set all match the human label.' },
  partial: { label: 'Partial', tone: 'blue', desc: 'Timing matches, but evidence type or the theme set differs.' },
  disagreement: { label: 'Disagreement', tone: 'amber', desc: 'Timing category differs from the human label.' },
  error: { label: 'Error', tone: 'red', desc: 'The engine raised an error on this example.' },
};
const OUTCOME_ORDER = ['agreement', 'partial', 'disagreement', 'error'];
const BASIS_LABELS = {
  no_timing_signal: 'no timing signal in text',
  unsettled_without_duration: 'unsettled, no duration stated',
  vague_delay_without_duration: 'vague delay, no duration',
  product_documentation_not_user_timing: 'product documentation, not user timing',
  duration_0_1_day: '0–1 day duration',
  duration_2_7_days: '2–7 day duration',
  duration_over_7_days: '8+ day duration',
  open_ended_over_7_days: 'open-ended 8+ days',
  human_validated: 'human validated',
};

/* --------------------------------------------------------------------------
   3. App state
   -------------------------------------------------------------------------- */
const state = {
  meta: null,
  tab: 'overview',
  dashboard: null, dashboardDirty: true,
  patterns: null, patternsDirty: true,
  opportunities: null, opportunitiesDirty: true,
  evalData: null, evalDirty: true,
  report: null, reportDirty: true,
  sources: null, sourcesDirty: true,
  filters: { q: '', timing: '', theme: '', segment: '', evidence_type: '', source_id: '', human_only: false },
  evidenceReq: 0,
  evList: null,
  ingestTab: 'comment',
  lastIngest: null,
  lastCustomUpload: null,
  qualityTab: 'summary',
  qualityFilter: 'all',
  qualityOpen: null,
  qualityOverride: null, // 'benchmark' shows latest_bundled_benchmark even if a newer custom run exists
  drawerId: null,
  drawerData: null,
  drawerReturnFocus: null,
  pendingOpenEvidence: null,
  renderToken: 0,
  reportScrollHandler: null,
  reportSpyFrame: null,
};

/* --------------------------------------------------------------------------
   4. API client & toasts
   -------------------------------------------------------------------------- */
class ApiError extends Error {
  constructor(message, status = 0, details = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

async function api(path, { method = 'GET', body } = {}) {
  const options = { method, headers: { Accept: 'application/json' } };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = typeof body === 'string' ? body : JSON.stringify(body);
  }
  let res;
  try {
    res = await fetch(path, options);
  } catch (err) {
    throw new ApiError('Could not reach the local server. Is it still running?', 0);
  }
  const text = await res.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch (err) { data = null; }
  }
  if (!res.ok) {
    const message = (data && typeof data === 'object' && data.error) ? data.error : `Request failed (HTTP ${res.status}).`;
    const details = (data && typeof data === 'object' && data.details) ? data.details : null;
    throw new ApiError(message, res.status, details);
  }
  if (data === null) throw new ApiError('The server returned an unreadable response.', res.status);
  return data;
}

function toast(message, kind = 'ok', ms = 4600) {
  const root = $('#toast-root');
  if (!root) return;
  const el = document.createElement('div');
  el.className = `toast${kind === 'error' ? ' error' : kind === 'info' ? ' info' : ''}`;
  el.textContent = String(message ?? '');
  root.appendChild(el);
  window.setTimeout(() => {
    el.classList.add('leaving');
    window.setTimeout(() => el.remove(), 280);
  }, ms);
}

function setBusy(btn, busy, label = 'Working…') {
  if (!btn) return;
  if (busy) {
    if (!btn.dataset.originalHtml) btn.dataset.originalHtml = btn.innerHTML;
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');
    const light = btn.classList.contains('btn-primary') ? ' light' : '';
    btn.innerHTML = `<span class="spinner${light}" aria-hidden="true"></span><span>${esc(label)}</span>`;
  } else {
    btn.disabled = false;
    btn.removeAttribute('aria-busy');
    if (btn.dataset.originalHtml) {
      btn.innerHTML = btn.dataset.originalHtml;
      delete btn.dataset.originalHtml;
    }
  }
}

/* --------------------------------------------------------------------------
   5. Metadata lookups & shared chip renderers
   -------------------------------------------------------------------------- */
function metaBy(listName, key) {
  const list = (state.meta && state.meta[listName]) || [];
  return list.find((x) => x.key === key) || null;
}
function timingInfo(key) {
  return metaBy('timing_categories', key) || { key, label: key || 'Unknown', short: key || 'Unknown', definition: '', tone: 'slate' };
}
function themeInfo(key) {
  return metaBy('themes', key) || { key, label: String(key || '').replace(/_/g, ' ') };
}
function etypeInfo(key) {
  return metaBy('evidence_types', key) || { key, label: String(key || 'unknown').replace(/_/g, ' ') };
}
function roleInfo(key) {
  return metaBy('roles', key) || { key, label: key || 'Not stated' };
}
function segmentInfo(key) {
  return metaBy('segments', key) || { key, label: key || 'Not stated' };
}
function basisLabel(code) {
  const raw = String(code || '').trim();
  if (!raw) return 'not recorded';
  if (BASIS_LABELS[raw]) return BASIS_LABELS[raw];
  if (raw.startsWith('periodic_phrase:')) return `periodic rhythm (${raw.slice('periodic_phrase:'.length).trim()})`;
  return raw.replace(/_/g, ' ');
}

function ctChip(ct, block = false) {
  const key = CT_LABELS[ct] ? ct : 'method';
  return `<span class="ct-chip ct-${key}${block ? ' block' : ''}">${esc(CT_LABELS[key])}</span>`;
}
function timingChip(key) {
  const t = timingInfo(key);
  return `<span class="chip tone-${esc(t.tone || 'slate')}">${esc(t.short || t.label)}</span>`;
}
function themeChips(themes, max = 0) {
  const list = themes || [];
  const shown = max > 0 ? list.slice(0, max) : list;
  const html = shown.map((key) => `<span class="chip chip-plain chip-wrap">${esc(themeInfo(key).label)}</span>`).join('');
  const rest = list.length - shown.length;
  return html + (rest > 0 ? `<span class="chip chip-plain">+${rest}</span>` : '');
}
function strengthChip(strength) {
  if (!strength) return '';
  const tone = STRENGTH_TONE[strength.level] || 'slate';
  return `<span class="chip tone-${tone}" title="${esc(strength.rationale || '')}">${esc(strength.label || strength.level || 'n/a')}</span>`;
}
function outcomeChip(outcome) {
  const meta = OUTCOME_META[outcome] || { label: String(outcome || 'unknown'), tone: 'slate' };
  return `<span class="chip tone-${meta.tone}">${esc(meta.label)}</span>`;
}
function evIdChips(ids, max = 12) {
  const list = ids || [];
  const shown = max > 0 ? list.slice(0, max) : list;
  const html = shown.map((id) => `<button type="button" class="id-chip" data-action="open-evidence" data-id="${esc(id)}" title="Open evidence ${esc(id)}">${esc(id)}</button>`).join('');
  const rest = list.length - shown.length;
  return html + (rest > 0 ? `<span class="chip chip-plain">+${rest} more</span>` : '');
}
function sourceChips(sources, max = 14) {
  const list = sources || [];
  const shown = max > 0 ? list.slice(0, max) : list;
  const html = shown.map((s) => {
    const href = safeUrl(s.url);
    const title = `${s.id} · ${s.title || s.platform || ''}`;
    if (!href) return `<span class="id-chip" title="${esc(title)}">${esc(s.id)}</span>`;
    return `<a class="id-chip" href="${esc(href)}" target="_blank" rel="noopener noreferrer" title="${esc(title)}">${esc(s.id)}</a>`;
  }).join('');
  const rest = list.length - shown.length;
  return html + (rest > 0 ? `<span class="chip chip-plain">+${rest} more</span>` : '');
}
function meterRow(label, count, total, tone = 'teal', valueText = '') {
  const share = total > 0 ? (num(count) / total) * 100 : 0;
  const shown = valueText || `${count} · ${share.toFixed(0)}%`;
  return `<div class="meter-row"><div class="meter-label" title="${esc(label)}">${esc(label)}</div><div class="meter tone-${tone}" role="img" aria-label="${esc(label)}: ${esc(shown)}"><div class="meter-fill" style="width:${Math.max(0, Math.min(100, share)).toFixed(1)}%"></div></div><div class="meter-val">${esc(shown)}</div></div>`;
}
function stackbar(items, total) {
  const sum = num(total) || items.reduce((acc, x) => acc + num(x.count), 0) || 1;
  const bars = items.filter((x) => num(x.count) > 0).map((x) => {
    const width = (num(x.count) / sum) * 100;
    return `<span class="tone-${esc(x.tone || 'slate')}" style="width:${width.toFixed(2)}%" title="${esc(x.label)}: ${esc(x.count)}"></span>`;
  }).join('');
  return `<div class="stackbar" role="img" aria-label="Distribution across timing categories">${bars}</div>`;
}
function stackLegend(items) {
  return `<div class="legend">${items.map((x) => `<span class="legend-item"><span class="legend-dot tone-${esc(x.tone || 'slate')}" aria-hidden="true"></span>${esc(x.label)} <b>${esc(x.count)}</b></span>`).join('')}</div>`;
}
function kv(label, valueHtml) {
  return `<div class="kv"><dt>${esc(label)}</dt><dd>${valueHtml}</dd></div>`;
}
function evDiff(ev) {
  if (!ev) return [];
  const diffs = [];
  if ((ev.timing_category || '') !== (ev.auto_timing_category || '')) diffs.push({ field: 'Timing', was: timingInfo(ev.auto_timing_category).short, now: timingInfo(ev.timing_category).short });
  if ((ev.evidence_type || '') !== (ev.auto_evidence_type || '')) diffs.push({ field: 'Evidence type', was: etypeInfo(ev.auto_evidence_type).label, now: etypeInfo(ev.evidence_type).label });
  const autoThemes = ev.auto_themes || [];
  if (!(autoThemes.length === (ev.themes || []).length && autoThemes.every((t) => (ev.themes || []).includes(t)))) {
    diffs.push({ field: 'Themes', was: autoThemes.length ? autoThemes.map((t) => themeInfo(t).label).join(', ') : 'None', now: (ev.themes || []).length ? ev.themes.map((t) => themeInfo(t).label).join(', ') : 'None' });
  }
  if ((ev.role || '') !== (ev.auto_role || '')) diffs.push({ field: 'Role', was: roleInfo(ev.auto_role).label, now: roleInfo(ev.role).label });
  if ((ev.segment || '') !== (ev.auto_segment || '')) diffs.push({ field: 'Segment', was: segmentInfo(ev.auto_segment).label, now: segmentInfo(ev.segment).label });
  return diffs;
}

/* --------------------------------------------------------------------------
   6. Layout fragments
   -------------------------------------------------------------------------- */
function loadingBlock(text = 'Loading…') {
  return `<div class="boot-loading"><span class="spinner" aria-hidden="true"></span><span>${esc(text)}</span></div>`;
}
function errorBox(title, message) {
  return `<div class="error-box"><strong>${esc(title)}</strong>${esc(message)}</div>`;
}
function stateBlock(title, text, actionHtml = '') {
  return `<div class="state-block"><div class="state-title">${esc(title)}</div><p class="state-text">${esc(text)}</p>${actionHtml}</div>`;
}
function pageHead({ mode = '', eyebrow = '', title, lede = '', actions = '' }) {
  return `<header class="page-head">
    <div>
      <div class="eyebrow-row">${mode ? `<span class="mode-tag">${esc(mode)}</span>` : ''}${eyebrow ? `<span class="eyebrow">${esc(eyebrow)}</span>` : ''}</div>
      <h1>${esc(title)}</h1>
      ${lede ? `<p class="lede">${esc(lede)}</p>` : ''}
    </div>
    ${actions ? `<div class="head-actions">${actions}</div>` : ''}
  </header>`;
}

/* --------------------------------------------------------------------------
   7. Data loaders & cache invalidation
   -------------------------------------------------------------------------- */
async function loadMeta() {
  state.meta = await api('/api/meta');
  applyMeta();
  return state.meta;
}
async function refreshMeta() {
  try {
    state.meta = await api('/api/meta');
    applyMeta();
    renderNav();
  } catch (err) { /* non-fatal: keep the previous metadata */ }
}
async function ensureSources() {
  if (state.sources && !state.sourcesDirty) return state.sources;
  const data = await api('/api/sources');
  state.sources = data.sources || [];
  state.sourcesDirty = false;
  return state.sources;
}
async function ensureDashboard() {
  if (state.dashboard && !state.dashboardDirty) return state.dashboard;
  state.dashboard = await api('/api/dashboard');
  state.dashboardDirty = false;
  return state.dashboard;
}
async function ensurePatterns() {
  if (state.patterns && !state.patternsDirty) return state.patterns;
  state.patterns = await api('/api/patterns');
  state.patternsDirty = false;
  return state.patterns;
}
async function ensureOpportunities() {
  if (state.opportunities && !state.opportunitiesDirty) return state.opportunities;
  state.opportunities = await api('/api/opportunities');
  state.opportunitiesDirty = false;
  return state.opportunities;
}
async function ensureEval() {
  if (state.evalData && !state.evalDirty) return state.evalData;
  state.evalData = await api('/api/evaluation');
  state.evalDirty = false;
  return state.evalData;
}
async function ensureReport() {
  if (state.report && !state.reportDirty) return state.report;
  state.report = await api('/api/report');
  state.reportDirty = false;
  return state.report;
}
function invalidateAfterCorpusChange() {
  state.dashboardDirty = true;
  state.patternsDirty = true;
  state.opportunitiesDirty = true;
  state.evalDirty = true;
  state.reportDirty = true;
  state.sourcesDirty = true;
}
function invalidateAfterReview() {
  state.dashboardDirty = true;
  state.patternsDirty = true;
  state.opportunitiesDirty = true;
  state.reportDirty = true;
}
function invalidateAfterEvaluation() {
  state.evalDirty = true;
  state.dashboardDirty = true;
  state.reportDirty = true;
}

/* --------------------------------------------------------------------------
   8. Sidebar, hash routing & tab painting
   -------------------------------------------------------------------------- */
function navBadge(id) {
  if (id === 'evidence') {
    const n = (state.meta && state.meta.counts && state.meta.counts.evidence);
    return n == null ? '' : String(n);
  }
  if (id === 'quality') {
    const ev = (state.evalData && (state.evalData.latest_bundled_benchmark || state.evalData.evaluation))
      || (state.dashboard && (state.dashboard.benchmark_evaluation || state.dashboard.evaluation));
    const all = ev && ev.all_three_fields_exact;
    return all ? `${all.correct}/${all.n}` : '';
  }
  return '';
}
function applyMeta() {
  const m = state.meta;
  if (!m) return;
  const objective = $('#side-objective');
  if (objective) objective.textContent = m.app.objective;
  const engine = $('#side-engine');
  if (engine) {
    const p = m.provider || {};
    const label = p.configured ? `LLM refinement available (${p.model || p.provider || 'configured'})` : 'Deterministic analyzer active';
    engine.innerHTML = `<span class="side-dot${p.configured ? ' llm' : ''}" aria-hidden="true"></span><span>${esc(label)}</span>`;
    engine.title = p.reason || p.label || '';
  }
}
function renderNav() {
  const nav = $('#nav');
  if (!nav) return;
  if (nav.dataset.built !== '1') {
    nav.innerHTML = NAV.map((item) => `<a class="nav-item" href="#/${item.id}" data-nav="${item.id}">
      <span class="nav-icon" aria-hidden="true">${ICONS[item.id] || ''}</span>
      <span class="nav-text"><span class="nav-label">${esc(item.label)}</span><span class="nav-mode">${esc(item.mode)}</span></span>
      <span class="nav-badge" data-badge="${item.id}" hidden></span>
    </a>`).join('');
    nav.dataset.built = '1';
  }
  for (const item of NAV) {
    const link = nav.querySelector(`[data-nav="${item.id}"]`);
    if (!link) continue;
    const active = item.id === state.tab;
    link.classList.toggle('active', active);
    if (active) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
    const badge = link.querySelector('.nav-badge');
    const text = navBadge(item.id);
    if (badge) { badge.textContent = text; badge.hidden = !text; }
  }
}
function tabFromHash() {
  const raw = String(window.location.hash || '').replace(/^#\/?/, '').split(/[?&]/)[0].trim().toLowerCase();
  return TABS.includes(raw) ? raw : 'overview';
}
function navigate(tab) {
  const next = TABS.includes(tab) ? tab : 'overview';
  if (tabFromHash() === next) {
    if (state.tab === next) showTab(next, { force: true });
    return;
  }
  window.location.hash = `#/${next}`;
}
function teardownReportScroll() {
  if (state.reportScrollHandler) {
    window.removeEventListener('scroll', state.reportScrollHandler);
    state.reportScrollHandler = null;
  }
  if (state.reportSpyFrame) {
    window.cancelAnimationFrame(state.reportSpyFrame);
    state.reportSpyFrame = null;
  }
}
function showTab(tab, opts = {}) {
  const next = TABS.includes(tab) ? tab : 'overview';
  const changed = next !== state.tab || opts.force;
  state.tab = next;
  state.qualityOpen = null;
  closeDrawer({ restoreFocus: false, silent: true });
  teardownReportScroll();
  renderNav();
  const navItem = NAV.find((n) => n.id === next);
  document.title = `${navItem ? navItem.label : 'Overview'} · Shared Expense AI Discovery Engine`;
  const view = $('#view');
  if (changed) {
    if (view) {
      view.innerHTML = loadingBlock(`Loading ${(navItem ? navItem.label : 'view').toLowerCase()}…`);
      view.setAttribute('aria-live', 'off');
    }
    window.scrollTo({ top: 0, behavior: 'auto' });
  }
  return paintCurrent(opts);
}
async function paintCurrent(opts = {}) {
  const token = ++state.renderToken;
  const y = window.scrollY;
  const view = $('#view');
  try {
    await renderTab(state.tab, token);
  } catch (err) {
    if (token !== state.renderToken || !view) return;
    const message = err && err.message ? err.message : 'Unexpected error.';
    view.innerHTML = `<div class="card card-pad">${stateBlock('This view could not be loaded', message, '<button class="btn btn-primary" type="button" data-action="retry-view">Try again</button>')}</div>`;
    return;
  }
  if (token !== state.renderToken) return;
  if (view) view.setAttribute('aria-live', 'polite');
  renderNav();
  if (opts.keepScroll) window.scrollTo({ top: y, behavior: 'auto' });
  if (typeof opts.after === 'function') opts.after();
}
async function renderTab(tab, token) {
  switch (tab) {
    case 'overview': return renderOverview(token);
    case 'ingest': return renderIngest(token);
    case 'evidence': return renderEvidence(token);
    case 'patterns': return renderPatterns(token);
    case 'opportunities': return renderOpportunities(token);
    case 'quality': return renderQuality(token);
    case 'report': return renderReport(token);
    default: return renderOverview(token);
  }
}

/* --------------------------------------------------------------------------
   9. Overview (landscape dashboard)
   -------------------------------------------------------------------------- */
function engineModeLabel(mode) {
  const m = String(mode || '');
  if (m === 'deterministic_heuristic') return 'Deterministic analyzer';
  if (m === 'heuristic') return 'Deterministic analyzer';
  if (m === 'deterministic_plus_llm' || m === 'llm_refined' || m === 'llm') return 'LLM-refined';
  return m ? m.replace(/_/g, ' ') : 'Unknown engine';
}
function statCard(value, label, note) {
  return `<div class="stat"><div class="stat-num">${esc(value)}</div><div class="stat-label">${esc(label)}</div><div class="stat-note">${esc(note)}</div></div>`;
}
function evalSnapshotHtml(ev) {
  const all = ev.all_three_fields_exact || { correct: 0, n: ev.n_examples || 0, pct: 0 };
  const lines = [
    ['Timing', ev.timing_accuracy],
    ['Evidence type', ev.evidence_type_accuracy],
    ['Exact theme set', ev.themes_exact_set_accuracy],
  ].filter((pair) => pair[1]);
  const outcomes = ev.outcome_counts || {};
  return `<div class="eval-snap">
      <div class="eval-big"><div class="num">${esc(all.correct)}/${esc(all.n)}</div><div class="of">all three fields exact</div></div>
      <div class="eval-metrics">
        ${lines.map(([label, m]) => `<div class="eval-line"><span>${esc(label)}</span><div class="meter tone-teal"><div class="meter-fill" style="width:${Math.max(0, Math.min(100, num(m.pct))).toFixed(1)}%"></div></div><b>${pct(m.pct)}</b></div>`).join('')}
      </div>
    </div>
    <div class="row mt-12">${OUTCOME_ORDER.map((key) => `<span class="chip tone-${OUTCOME_META[key].tone}">${esc(OUTCOME_META[key].label)} ${num(outcomes[key])}</span>`).join('')}</div>
    <p class="hint mt-12">${ev.is_bundled_benchmark ? `Bundled ${num(ev.n_examples)}-item benchmark` : 'Custom labelled set'} · run #${esc(ev.evaluation_id ?? '—')} · ${esc(fmtDate(ev.evaluated_at))} · ${esc(engineModeLabel(ev.engine_mode))}${ev.use_llm ? ' with LLM refinement' : ''}.</p>
    <p class="hint">${ev.is_bundled_benchmark ? 'Development-set result: the benchmark was inspected while rules were tuned, so treat it as an upper bound rather than an unbiased test score.' : 'Custom runs never replace the bundled benchmark score used in the report.'}</p>`;
}
async function renderOverview(token) {
  const d = await ensureDashboard();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const td = d.timing_distribution || {};
  const clarity = td.timing_clarity || {};
  const byEv = td.by_evidence || [];
  const byUnits = td.by_support_units || [];
  const unitMap = {};
  byUnits.forEach((x) => { unitMap[x.key] = num(x.count); });
  const totalEv = num(d.corpus.evidence_total);
  const totalUnits = num(d.corpus.support_units_total);
  const firstHand = (d.evidence_type_mix || []).find((x) => x.key === 'first_hand_experience') || { count: 0 };
  const topOpp = (d.opportunities || [])[0];
  const ev = d.benchmark_evaluation || d.evaluation;

  const stats = [
    statCard(String(d.corpus.evidence_total), 'Evidence items', `${num(d.corpus.human_validated)} human-validated in Mode 5`),
    statCard(String(d.corpus.source_total), 'Public sources', `${num(d.corpus.discussion_total)} distinct discussions`),
    statCard(String(d.corpus.support_units_total), 'Support units', `${num(d.corpus.confirmed_independent_experiences)} confirmed independent`),
    statCard(String(firstHand.count), 'First-hand items', `of ${totalEv} evidence items (by evidence type)`),
    statCard(String(d.themes_total), 'Themes observed', `${(d.contradictions || []).length} contradictions / nuance notes`),
    statCard(String(d.opportunities_total), 'Opportunity hypotheses', topOpp ? `top index ${num(topOpp.weighted_index).toFixed(0)} / 100` : 'none yet'),
  ].join('');

  const themeRows = (d.themes || []).slice(0, 5).map((t) => `<button type="button" class="theme-row" data-action="filter-evidence" data-theme="${esc(t.theme)}" title="Open ${esc(t.label)} evidence in the explorer">
      <span class="theme-rank">${esc(t.rank)}</span>
      <span>
        <span class="theme-title">${esc(t.label)} ${strengthChip(t.evidence_strength)}</span>
        <span class="theme-story">${esc(t.story_name)}</span>
        <span class="theme-desc">${esc(truncate(t.interpretation, 165))}</span>
      </span>
      <span class="theme-side"><span class="theme-support">${esc(t.support.support_units)}<small>support units · ${esc(t.source_count)} sources</small></span></span>
    </button>`).join('');

  const oppMinis = (d.opportunities || []).slice(0, 3).map((o) => `<a class="opp-mini" href="#/opportunities" title="Open opportunity hypotheses">
      <span class="opp-mini-top"><span class="opp-mini-title">${esc(o.title)}</span><span class="opp-mini-index">${num(o.weighted_index).toFixed(0)}</span></span>
      <span class="opp-mini-meta"><span class="chip tone-slate">${esc(o.theme_label)}</span><span>${esc(o.support_units)} support units</span><span>·</span><span>${esc(o.source_count)} sources</span><span>·</span><span>confidence ${esc(o.confidence)}/5</span></span>
      <div class="meter tone-teal"><div class="meter-fill" style="width:${Math.max(0, Math.min(100, num(o.weighted_index))).toFixed(1)}%"></div></div>
    </a>`).join('');

  const timingTiles = byEv.map((x) => {
    const info = timingInfo(x.key);
    return `<div class="timing-tile tone-${esc(x.tone || info.tone || 'slate')}">
      <div class="t-count">${esc(x.count)}<small>${pct(x.share_pct, 1)} of evidence</small></div>
      <div class="t-name">${esc(info.short || x.label)}</div>
      <div class="t-def">${esc(info.definition || '')}</div>
      <div class="hint">${esc(unitMap[x.key] ?? 0)} support units</div>
    </div>`;
  }).join('');

  const platforms = (d.source_mix || []).slice(0, 8).map((p) => meterRow(p.platform, p.evidence, totalEv, 'teal', `${p.evidence} items · ${p.sources} src`)).join('');
  const platformMore = (d.source_mix || []).length > 8 ? `<p class="hint mt-8">+${(d.source_mix || []).length - 8} more platform(s) are listed in the source ledger (Appendix A).</p>` : '';

  const groupTones = { app: 'teal', rail: 'green', coordination: 'violet', manual: 'amber' };
  const methodGroups = (d.method_group_mix || []).map((g) => meterRow(`${g.label} (${g.method_count})`, g.mention_count, num(d.method_mentions_total), groupTones[g.group] || 'slate', `${g.mention_count} mentions`)).join('');
  const typeChips = (d.evidence_type_mix || []).map((x) => `<span class="chip chip-plain">${esc(x.label)} <b>${esc(x.count)}</b></span>`).join('');
  const segmentRows = (d.segment_mix || []).filter((x) => num(x.count) > 0).map((x) => meterRow(x.label, x.count, totalEv, 'teal', `${x.count} · ${pct(x.share_pct, 1)}`)).join('');

  view.innerHTML = `
    <section class="hero">
      <div class="hero-copy">
        <span class="eyebrow">Business objective · live evidence landscape</span>
        <h1>What helps shared expenses get <em>fully settled</em> within seven days?</h1>
        <p>A traceable research workbench that turns public conversations about splitting bills, tracking debts and paying friends back into structured evidence, inspectable patterns and testable opportunity hypotheses — across apps, payment rails, WhatsApp-style coordination, cash and spreadsheets.</p>
        <div class="hero-actions">
          <button type="button" class="btn btn-primary" data-action="go-tab" data-tab="report">Read the research report</button>
          <button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="evidence">Explore the evidence</button>
          <button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="patterns">See the patterns</button>
        </div>
      </div>
      <div class="hero-panel">
        <span class="eyebrow">Settlement timing clarity</span>
        <div class="hero-big">${num(clarity.evidence_pct).toFixed(1)}<small>%</small></div>
        <div class="hero-note">of evidence items state a settlement duration clear enough to place on one side of seven days. Everything else is left honestly <strong>unclear</strong>.</div>
        ${stackbar(byEv, totalEv)}
        ${stackLegend(byEv)}
        <div class="hero-note">${esc(td.note || '')}</div>
      </div>
    </section>

    <div class="stats-row">${stats}</div>

    <div class="grid cols-2">
      <section class="card card-pad" aria-labelledby="ov-themes">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-themes">Top behavioural themes</h2><p class="card-sub">Ranked by distinct support units. Click a theme to open its evidence in the explorer.</p></div>
          <button type="button" class="card-link" data-action="go-tab" data-tab="patterns">Open Mode 3 →</button>
        </div>
        <div class="theme-list">${themeRows || stateBlock('No themes yet', 'Ingest public evidence to discover themes.')}</div>
      </section>

      <div class="stack">
        <section class="card card-pad" aria-labelledby="ov-opps">
          <div class="card-head">
            <div><h2 class="card-title" id="ov-opps">Top opportunity hypotheses</h2><p class="card-sub">Unvalidated hypotheses ranked by a weighted index (20–100) built from corpus support plus analyst judgement.</p></div>
            <button type="button" class="card-link" data-action="go-tab" data-tab="opportunities">All ${esc(d.opportunities_total)} →</button>
          </div>
          ${oppMinis || stateBlock('No opportunities yet', 'Themes are needed before hypotheses can be proposed.')}
          <p class="hint mt-12">${esc(truncate(d.opportunity_disclaimer || '', 220))}</p>
        </section>

        <section class="card card-pad" aria-labelledby="ov-eval">
          <div class="card-head">
            <div><h2 class="card-title" id="ov-eval">Latest quality evaluation</h2><p class="card-sub">${ev ? (ev.is_bundled_benchmark ? 'Bundled human-labelled benchmark (Mode 6).' : 'A custom labelled set; the bundled benchmark has not been run yet.') : 'How well the analyzer agrees with human labels on timing, evidence type and themes.'}</p></div>
          </div>
          ${ev ? evalSnapshotHtml(ev) : stateBlock('No evaluation saved yet', 'Run the bundled 22-item benchmark to measure agreement with human labels.', '<button type="button" class="btn btn-primary" data-action="run-benchmark">Run bundled benchmark</button>')}
        </section>
      </div>
    </div>

    <div class="grid cols-2 section-gap">
      <section class="card card-pad" aria-labelledby="ov-timing">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-timing">Settlement timing distribution</h2><p class="card-sub">Each item is placed in at most one timing category; only explicit settlement durations count.</p></div>
        </div>
        <div class="timing-grid">${timingTiles}</div>
        <p class="hint mt-12">${esc(clarity.note || '')} ${num(clarity.support_units_pct).toFixed(1)}% of support units are classifiable. ${esc(td.unsettled_evidence ?? 0)} items say a debt is unsettled without a duration; ${esc(td.vague_delay_evidence ?? 0)} describe a vague delay.</p>
      </section>

      <section class="card card-pad" aria-labelledby="ov-platforms">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-platforms">Platform mix</h2><p class="card-sub">Evidence items and sources by platform. A self-selected convenience sample, not the market.</p></div>
        </div>
        <div class="platform-list">${platforms || `<p class="hint">No sources yet.</p>`}</div>
        ${platformMore}
      </section>
    </div>

    <div class="grid cols-2 section-gap">
      <section class="card card-pad" aria-labelledby="ov-ecosystem">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-ecosystem">Ecosystem coverage</h2><p class="card-sub">Mentions of tools, payment rails, coordination channels and manual methods. One item can mention several.</p></div>
        </div>
        <div class="stack-sm">${methodGroups || '<p class="hint">No methods recorded yet.</p>'}</div>
        <p class="hint mt-8">${esc(d.method_mentions_total)} method mentions across the corpus.</p>
        <hr class="subtle-sep mt-16">
        <div class="eyebrow mb-8">Evidence types</div>
        <div class="kv-chips">${typeChips}</div>
      </section>

      <section class="card card-pad" aria-labelledby="ov-segments">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-segments">Relationship segments</h2><p class="card-sub">Who the shared expense is with, as stated or inferred from cues. “Not stated” is kept visible.</p></div>
        </div>
        <div>${segmentRows || '<p class="hint">No segments recorded yet.</p>'}</div>
      </section>
    </div>

    <div class="grid cols-2 section-gap">
      <section class="card card-pad" aria-labelledby="ov-constraints">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-constraints">Fixed constraints</h2><p class="card-sub">Applied to every opportunity, score and proposed experiment.</p></div>
        </div>
        <ul class="constraint-list">${(d.constraints || []).map((c) => `<li><span class="ico" aria-hidden="true">✕</span><span>${esc(c)}</span></li>`).join('')}</ul>
        <div class="callout info mt-16"><div class="callout-title">What is in scope</div><p>Workflow, record-keeping, clarity and coordination improvements that help people settle completely — without reminding debtors, paying rewards, or touching how UPI or other payment rails work.</p></div>
      </section>

      <section class="card card-pad" aria-labelledby="ov-caveats">
        <div class="card-head">
          <div><h2 class="card-title" id="ov-caveats">Honest limits</h2><p class="card-sub">Read every number with these in mind.</p></div>
        </div>
        <ul class="rt-list">${(d.caveats || []).map((c) => `<li>${esc(c)}</li>`).join('')}</ul>
        <p class="hint mt-8">${esc(d.support_method ? d.support_method.summary : '')}</p>
      </section>
    </div>`;
}

/* --------------------------------------------------------------------------
   10. Mode 1 — Evidence ingestion
   -------------------------------------------------------------------------- */
const BATCH_SAMPLE = [
  {
    text: 'We split the holiday apartment between four of us. I paid the booking, and everyone sent me their share by UPI the same evening.',
    url: 'https://example.org/public-discussion/trip-apartment',
    title: 'Example public thread: splitting a holiday apartment',
    platform: 'Example forum',
    author: 'example-public-handle',
    independent_experience: true,
  },
  {
    text: 'My roommates and I keep a shared spreadsheet for rent and utilities and settle up at the end of every month.',
    url: 'https://example.org/public-discussion/shared-spreadsheet',
    title: 'Example public thread: shared spreadsheet for rent',
    platform: 'Example forum',
    independent_experience: true,
  },
];

function readFileBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || '');
      const comma = text.indexOf(',');
      resolve(comma >= 0 ? text.slice(comma + 1) : text);
    };
    reader.onerror = () => reject(new Error('The file could not be read by the browser.'));
    reader.readAsDataURL(file);
  });
}

function ingestResultHtml(kind, res) {
  if (kind === 'sheet') {
    const errors = res.errors || [];
    const rows = res.rows || [];
    const ignored = (res.columns && res.columns.ignored) || [];
    const rowsHtml = rows.map((r) => {
      const statusChip = r.status === 'created'
        ? '<span class="chip tone-green">Created</span>'
        : r.status === 'duplicate'
          ? '<span class="chip tone-amber">Duplicate</span>'
          : '<span class="chip tone-red">Error</span>';
      return `<tr>
        <td class="num">${esc(num(r.row))}</td>
        <td>${r.evidence_id ? `<button type="button" class="id-chip" data-action="open-evidence" data-id="${esc(r.evidence_id)}">${esc(r.evidence_id)}</button>` : '—'}</td>
        <td>${statusChip}</td>
        <td>${r.timing_category ? timingChip(r.timing_category) : '—'}</td>
        <td>${r.evidence_type ? esc(etypeInfo(r.evidence_type).label) : '—'}</td>
        <td>${(r.themes || []).length ? themeChips(r.themes, 3) : '—'}</td>
        <td>${r.excerpt ? `<span class="sheet-excerpt">${esc(truncate(r.excerpt, 120))}</span>` : '—'}</td>
        <td>${esc(r.message || '')}</td>
      </tr>`;
    }).join('');
    return `<section class="result-panel" id="ingest-result" aria-label="Spreadsheet ingestion result">
      <div class="card card-pad">
        <div class="card-head">
          <div><div class="eyebrow">Result · Excel / CSV upload</div><h2 class="card-title">${esc(res.created)} created · ${esc(res.duplicates)} duplicate${num(res.duplicates) === 1 ? '' : 's'} · ${esc(errors.length)} error${errors.length === 1 ? '' : 's'}</h2><p class="card-sub">${esc(res.filename || 'upload')} · ${esc(num(res.total))} data row(s)${res.sheet ? ` · sheet “${esc(res.sheet)}”` : ''} · ${esc(num(res.blank_rows_skipped || 0))} blank row(s) skipped. Invalid rows are reported with their spreadsheet row number; valid rows are still processed.</p></div>
          <button type="button" class="btn btn-ghost btn-sm" data-action="clear-ingest-result">Dismiss result</button>
        </div>
        ${ignored.length ? `<p class="hint mb-12">Ignored column(s) not recognised: ${esc(ignored.join(', '))}.</p>` : ''}
        ${rowsHtml ? `<div class="table-wrap"><table class="data"><thead><tr><th class="num">Row</th><th>Evidence</th><th>Status</th><th>Timing</th><th>Evidence type</th><th>Themes</th><th>Excerpt</th><th>Message</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>` : ''}
        <div class="form-actions"><button type="button" class="btn btn-primary btn-sm" data-action="go-tab" data-tab="evidence">Go to Evidence Explorer</button></div>
      </div>
    </section>`;
  }
  if (kind === 'batch') {
    const errors = res.errors || [];
    const results = res.results || [];
    const rows = results.map((r) => `<tr>
        <td class="num">${esc(num(r.index) + 1)}</td>
        <td>${r.evidence_id ? `<button type="button" class="id-chip" data-action="open-evidence" data-id="${esc(r.evidence_id)}">${esc(r.evidence_id)}</button>` : '—'}</td>
        <td>${esc(r.source_id || '—')}</td>
        <td>${r.created ? '<span class="chip tone-green">Created</span>' : '<span class="chip tone-amber">Duplicate</span>'}</td>
        <td>${esc(engineModeLabel(r.engine_mode))}</td>
        <td>${esc(r.message || '')}</td>
      </tr>`).join('');
    return `<section class="result-panel" id="ingest-result" aria-label="Batch ingestion result">
      <div class="card card-pad">
        <div class="card-head">
          <div><div class="eyebrow">Result · batch JSON</div><h2 class="card-title">${esc(res.created)} created · ${esc(res.duplicates)} duplicate${num(res.duplicates) === 1 ? '' : 's'} · ${esc(errors.length)} error${errors.length === 1 ? '' : 's'}</h2><p class="card-sub">${esc(res.total)} item(s) submitted. Errors are reported per item; valid items are still processed.</p></div>
          <button type="button" class="btn btn-ghost btn-sm" data-action="clear-ingest-result">Dismiss result</button>
        </div>
        ${errors.length ? `<div class="stack-sm mb-12">${errors.map((e) => `<div class="error-box"><strong>Item #${esc(num(e.index) + 1)}</strong>${esc(e.error || 'Unknown error')}</div>`).join('')}</div>` : ''}
        ${rows ? `<div class="table-wrap"><table class="data"><thead><tr><th class="num">#</th><th>Evidence</th><th>Source</th><th>Status</th><th>Engine</th><th>Message</th></tr></thead><tbody>${rows}</tbody></table></div>` : ''}
        <div class="form-actions"><button type="button" class="btn btn-primary btn-sm" data-action="go-tab" data-tab="evidence">Go to Evidence Explorer</button></div>
      </div>
    </section>`;
  }
  const ev = res.evidence || {};
  const src = res.source || {};
  const created = !!res.created;
  const fetch = res.fetch;
  const llmUsed = !!(res.llm && (res.llm.used || res.llm.applied));
  return `<section class="result-panel" id="ingest-result" aria-label="Ingestion result">
    <div class="card card-pad">
      <div class="card-head">
        <div><div class="eyebrow">Result · ${kind === 'url' ? 'public URL' : 'single item'}</div><h2 class="card-title">${created ? 'Evidence item created' : 'Identical item already exists'}</h2><p class="card-sub">${esc(res.message || '')}</p></div>
        <span class="chip tone-${created ? 'green' : 'amber'}">${created ? 'Created' : 'Duplicate'}</span>
      </div>
      <div class="result-head">
        <span class="ev-id">${esc(ev.id)}</span>
        ${timingChip(ev.timing_category)}
        ${themeChips(ev.themes)}
        <span class="chip chip-plain">${esc(etypeInfo(ev.evidence_type).label)}</span>
        <span class="chip chip-plain">${esc(engineModeLabel(res.engine_mode))}</span>
        ${llmUsed ? '<span class="chip tone-violet">Validated LLM refinement applied</span>' : ''}
      </div>
      <div class="quote-block">${esc(truncate(ev.excerpt, 700))}</div>
      ${fetch ? `<p class="hint mt-8">Fetched ${extLink(fetch.url, truncate(displayUrl(fetch.url), 64))} · “${esc(truncate(fetch.title || 'untitled', 80))}” · ${num(fetch.text_chars_analysed)} characters analysed${fetch.truncated ? ' (truncated)' : ''}. The page's extracted main text was analysed as one page-level item.</p>` : ''}
      <dl class="result-grid mt-16">
        ${kv('Timing', `${timingChip(ev.timing_category)} <span class="hint">${esc(timingInfo(ev.timing_category).label)}${ev.timing_evidence ? ` · stated span: “${esc(ev.timing_evidence)}”` : ''} · basis: ${esc(basisLabel(ev.timing_basis))}</span>`)}
        ${kv('Evidence type', esc(etypeInfo(ev.evidence_type).label))}
        ${kv('Themes', (ev.themes || []).length ? themeChips(ev.themes) : '<span class="muted">None coded</span>')}
        ${kv('Role / segment', `${esc(roleInfo(ev.role).label)} · ${esc(segmentInfo(ev.segment).label)}`)}
        ${kv('Source', extLink(src.url, `${src.id || ''} · ${truncate(src.title || src.platform || 'source', 64)}`))}
        ${kv('Discussion / counting', `${esc(ev.discussion_id || '—')} · ${ev.independent_experience ? 'confirmed independent experience (counts as one unit)' : 'not confirmed independent (discussion contributes at most one unit)'}`)}
      </dl>
      <div class="form-actions">
        <button type="button" class="btn btn-primary btn-sm" data-action="open-evidence" data-id="${esc(ev.id)}">Open &amp; review in drawer</button>
        <button type="button" class="btn btn-ghost btn-sm" data-action="go-tab" data-tab="evidence">Go to Evidence Explorer</button>
        <button type="button" class="btn btn-ghost btn-sm" data-action="clear-ingest-result">Dismiss result</button>
      </div>
    </div>
  </section>`;
}

function ingestCommentPanel(limits, provider) {
  const sourceTypes = (state.meta && state.meta.source_types) || [];
  const maxChars = num(limits.max_text_chars, 12000);
  const llmDisabled = provider.configured ? '' : ' disabled';
  return `<form id="form-comment" class="card card-pad" novalidate>
    <div class="callout info mb-16"><div class="callout-title">Public excerpts only</div><p>Paste one public comment, review or forum post. It is stored verbatim with its public URL, analysed by the deterministic analyzer, and counted as one support unit only when the discussion is distinct or the experience is confirmed independent. Author handles are hashed before storage.</p></div>
    <div class="form-grid">
      <div class="field full">
        <label for="in-text"><span>Excerpt text · required</span><span class="counter" id="in-text-count">0 / ${maxChars} characters</span></label>
        <textarea class="textarea" id="in-text" rows="5" placeholder="Paste the public comment or review verbatim…"></textarea>
        <span class="hint">Minimum ${num(limits.min_text_chars, 8)} characters. Never edit the quote; add your interpretation in the review notes instead.</span>
      </div>
      <div class="field full">
        <label for="in-url">Public source URL · required</label>
        <input class="input" id="in-url" type="url" autocomplete="off" placeholder="https://…">
        <span class="hint">Must be a public http(s) address. Private, logged-in and paywalled sources are out of scope.</span>
      </div>
      <div class="field"><label for="in-title">Source title <span class="opt">optional for a new source</span></label><input class="input" id="in-title" type="text" autocomplete="off" placeholder="Thread or page title"></div>
      <div class="field"><label for="in-platform">Platform <span class="opt">optional</span></label><input class="input" id="in-platform" type="text" autocomplete="off" placeholder="e.g. Hacker News, Reddit · r/roommates"></div>
      <div class="field">
        <label for="in-source-type">Source type</label>
        <select class="select" id="in-source-type">${sourceTypes.map((s) => `<option value="${esc(s.key)}"${s.key === 'manual' ? ' selected' : ''}>${esc(s.label)}</option>`).join('')}</select>
      </div>
      <div class="field">
        <label for="in-source-id">Attach to existing source <span class="opt">optional</span></label>
        <input class="input" id="in-source-id" type="text" autocomplete="off" placeholder="e.g. S001, S101, S201">
        <span class="hint">Leave blank to match by URL or create a new source from the fields on the left.</span>
      </div>
      <div class="field">
        <label for="in-discussion">Discussion ID <span class="opt">optional</span></label>
        <input class="input" id="in-discussion" type="text" autocomplete="off" placeholder="e.g. hn-9785083">
        <span class="hint">Items in the same discussion count as at most one support unit unless each is confirmed independent.</span>
      </div>
      <div class="field"><label for="in-external">External comment ID <span class="opt">optional</span></label><input class="input" id="in-external" type="text" autocomplete="off" placeholder="Comment or review ID"></div>
      <div class="field"><label for="in-author">Author handle <span class="opt">optional · hashed, never stored raw</span></label><input class="input" id="in-author" type="text" autocomplete="off" placeholder="Public handle"></div>
      <div class="field full">
        <label for="in-context">Curator context note <span class="opt">optional · kept separate from the excerpt</span></label>
        <input class="input" id="in-context" type="text" autocomplete="off" placeholder="Why this excerpt is relevant, or what surrounds it in the thread">
      </div>
    </div>
    <div class="form-actions">
      <button type="submit" class="btn btn-primary">Analyse &amp; ingest</button>
      <button type="reset" class="btn btn-ghost">Clear form</button>
      <span class="hint">Deterministic rules always run first; an LLM proposal, if configured, is validated against the quote and can only fill an unclear timing label.</span>
    </div>
    <div class="form-actions mt-8" style="margin-top:6px">
      <label class="checkbox"><input type="checkbox" id="in-indep"><span>Confirmed independent experience — this item counts as its own support unit even if the discussion has others</span></label>
    </div>
    <div class="form-actions" style="margin-top:6px">
      <label class="checkbox"><input type="checkbox" id="in-llm" checked${llmDisabled}><span>Allow optional LLM refinement when a provider is configured ${provider.configured ? '' : '— no provider is configured, so the deterministic analyzer will be used'}</span></label>
    </div>
    <div id="ingest-error" class="form-error" hidden></div>
  </form>`;
}

function ingestBatchPanel(limits) {
  const maxBatch = num(limits.max_batch_items, 100);
  return `<form id="form-batch" class="card card-pad" novalidate>
    <div class="callout info mb-16"><div class="callout-title">Batch ingestion</div><p>Submit up to ${maxBatch} public excerpts in one request. Each object needs <code>text</code> and a public <code>url</code>; optional fields are <code>title</code>, <code>platform</code>, <code>source_type</code>, <code>source_id</code>, <code>discussion_id</code>, <code>external_id</code>, <code>author</code>, <code>independent_experience</code>, <code>context_note</code> and <code>allow_llm</code>.</p></div>
    <div class="field">
      <label for="batch-json"><span>Batch JSON</span><span class="opt">array of items, or an object with an “items” array</span></label>
      <textarea class="textarea" id="batch-json" rows="12" spellcheck="false" placeholder='[{"text": "…", "url": "https://…"}]'></textarea>
    </div>
    <details class="ingest-example-wrap">
      <summary>Show an example batch</summary>
      <pre class="code-block" id="batch-example">${esc(JSON.stringify(BATCH_SAMPLE, null, 2))}</pre>
    </details>
    <div id="batch-error" class="form-error" hidden></div>
    <div class="form-actions">
      <button type="submit" class="btn btn-primary">Ingest batch</button>
      <button type="button" class="btn btn-ghost" data-action="batch-sample">Load example into editor</button>
      <span class="hint">Exact duplicates are reported, not stored twice. Invalid rows are listed with reasons; the rest are still ingested.</span>
    </div>
  </form>`;
}

function ingestSheetPanel(limits, provider) {
  const sourceTypes = (state.meta && state.meta.source_types) || [];
  const maxBatch = num(limits.max_batch_items, 100);
  const maxUpload = num(limits.max_upload_bytes, 1048576);
  const maxMb = Math.max(1, Math.round(maxUpload / (1024 * 1024)));
  const llmDisabled = provider.configured ? '' : ' disabled';
  return `<form id="form-sheet" class="card card-pad" novalidate>
    <div class="callout info mb-16"><div class="callout-title">Upload an Excel workbook or CSV</div><p>Put one public excerpt per row. The first sheet's first non-empty row must contain column headers; up to ${maxBatch} data rows and ${maxMb} MB per file. Each valid row is analysed and ingested like a batch item, with its own source URL, and the full classification appears in the result table below. Blank cells fall back to the defaults you set here.</p></div>
    <div class="file-drop mb-16">
      <label for="sheet-file"><strong>Excel / CSV file</strong></label>
      <input type="file" id="sheet-file" accept=".xlsx,.xlsm,.csv,.tsv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/csv">
      <span class="upload-templates"><span>Template:</span> <a class="btn btn-ghost btn-sm" href="/api/ingest/template?format=xlsx" download>Excel (.xlsx)</a> <a class="btn btn-ghost btn-sm" href="/api/ingest/template?format=csv" download>CSV</a></span>
    </div>
    <div class="form-grid">
      <div class="field"><label for="sheet-url">Default source URL <span class="opt">used when a row's url cell is blank</span></label><input class="input" id="sheet-url" type="url" autocomplete="off" placeholder="https://…"><span class="hint">Every item still needs a public http(s) URL for traceability — either in each row's url cell or as this default.</span></div>
      <div class="field"><label for="sheet-source-type">Default source type</label><select class="select" id="sheet-source-type">${sourceTypes.map((s) => `<option value="${esc(s.key)}"${s.key === 'manual' ? ' selected' : ''}>${esc(s.label)}</option>`).join('')}</select></div>
      <div class="field"><label for="sheet-title">Default source title <span class="opt">optional</span></label><input class="input" id="sheet-title" type="text" autocomplete="off" placeholder="Thread or page title"></div>
      <div class="field"><label for="sheet-platform">Default platform <span class="opt">optional</span></label><input class="input" id="sheet-platform" type="text" autocomplete="off" placeholder="e.g. Hacker News, Reddit · r/roommates"></div>
      <div class="field"><label for="sheet-source-id">Default existing source ID <span class="opt">optional</span></label><input class="input" id="sheet-source-id" type="text" autocomplete="off" placeholder="e.g. S001"></div>
      <div class="field"><label for="sheet-discussion">Default discussion ID <span class="opt">optional</span></label><input class="input" id="sheet-discussion" type="text" autocomplete="off" placeholder="e.g. hn-9785083"></div>
      <div class="field full"><label for="sheet-context">Default curator context note <span class="opt">optional · kept separate from each excerpt</span></label><input class="input" id="sheet-context" type="text" autocomplete="off" placeholder="Why these excerpts are relevant"></div>
    </div>
    <div class="form-actions" style="margin-top:10px">
      <label class="checkbox"><input type="checkbox" id="sheet-indep"><span>Treat rows as confirmed independent experiences unless a row's independent_experience cell says otherwise</span></label>
    </div>
    <div class="form-actions" style="margin-top:6px">
      <label class="checkbox"><input type="checkbox" id="sheet-llm" checked${llmDisabled}><span>Allow optional LLM refinement when a provider is configured ${provider.configured ? '' : '— no provider is configured, so the deterministic analyzer will be used'}</span></label>
    </div>
    <div id="sheet-error" class="form-error" hidden></div>
    <div class="form-actions">
      <button type="submit" class="btn btn-primary">Analyse &amp; ingest file</button>
      <span class="hint">Columns: <code>text</code> (required), <code>url</code> (or the default above), <code>title</code>, <code>platform</code>, <code>source_type</code>, <code>source_id</code>, <code>discussion_id</code>, <code>external_id</code>, <code>author</code>, <code>independent_experience</code>, <code>context_note</code>, <code>allow_llm</code>, <code>published_date</code>. Unknown columns are ignored.</span>
    </div>
  </form>`;
}

function ingestUrlPanel(provider) {
  const llmDisabled = provider.configured ? '' : ' disabled';
  return `<form id="form-url" class="card card-pad" novalidate>
    <div class="callout warn mb-16"><div class="callout-title">One page-level item, fetched live</div><p>The server fetches a public HTML or plain-text page (no login, no private or local addresses) and analyses its extracted main text as <strong>one</strong> evidence item. It is not treated as a verified first-person account unless the text says so, and it is not counted as an independent experience by default. JavaScript-rendered or paywalled pages will usually fail.</p></div>
    <div class="field">
      <label for="url-input">Public page URL</label>
      <input class="input" id="url-input" type="url" autocomplete="off" placeholder="https://…">
      <span class="hint">The final URL (after redirects) is stored as the traceable source. The page's title, character count and a short preview are shown in the result.</span>
    </div>
    <div class="form-actions" style="margin-top:12px">
      <label class="checkbox"><input type="checkbox" id="url-llm" checked${llmDisabled}><span>Allow optional LLM refinement ${provider.configured ? '' : '(no provider configured — deterministic analyzer only)'}</span></label>
    </div>
    <div id="url-error" class="form-error" hidden></div>
    <div class="form-actions">
      <button type="submit" class="btn btn-primary">Fetch &amp; analyse page</button>
      <span class="hint">Fetching happens on this machine and can take a few seconds.</span>
    </div>
  </form>`;
}

async function renderIngest(token) {
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const meta = state.meta || {};
  const limits = meta.limits || {};
  const provider = meta.provider || {};
  const tab = state.ingestTab;
  const tabs = [
    ['comment', 'Single comment or review'],
    ['sheet', 'Excel / CSV upload'],
    ['batch', 'Batch JSON'],
    ['url', 'Public URL'],
  ];
  const activeTab = tabs.some((t) => t[0] === tab) ? tab : 'comment';
  state.ingestTab = activeTab;
  const panel = activeTab === 'sheet'
    ? ingestSheetPanel(limits, provider)
    : activeTab === 'batch'
      ? ingestBatchPanel(limits)
      : activeTab === 'url'
        ? ingestUrlPanel(provider)
        : ingestCommentPanel(limits, provider);
  const last = state.lastIngest;
  view.innerHTML = `
    ${pageHead({
      mode: 'Mode 1 · Evidence ingestion',
      title: 'Ingest new public evidence',
      lede: 'Add a public comment, an Excel / CSV file of excerpts, a batch of JSON or a public page. Every item keeps its source URL, is classified by the deterministic analyzer first, and joins the same corpus used by every pattern, opportunity and report.',
      actions: '<button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="evidence">Open Evidence Explorer</button>',
    })}
    <div class="subtabs" role="tablist" aria-label="Ingestion method">
      ${tabs.map(([key, label]) => `<button type="button" role="tab" aria-selected="${key === activeTab}" class="subtab${key === activeTab ? ' active' : ''}" data-action="ingest-tab" data-tab="${key}">${esc(label)}</button>`).join('')}
    </div>
    ${panel}
    <div class="row mt-16 ingest-note">
      <span class="chip chip-plain">Deterministic analyzer always runs</span>
      <span class="chip chip-plain">${provider.configured ? 'Optional LLM refinement available' : 'No LLM provider configured'}</span>
      <span class="chip chip-plain">Limits: ${num(limits.min_text_chars, 8)}–${num(limits.max_text_chars, 12000)} characters · ${num(limits.max_batch_items, 100)} items per batch or file · ${Math.max(1, Math.round(num(limits.max_upload_bytes, 1048576) / (1024 * 1024)))} MB upload</span>
    </div>
    ${last ? ingestResultHtml(last.kind, last.data) : ''}`;
}

function showFormError(id, message) {
  const box = $('#' + id);
  if (!box) return;
  box.hidden = false;
  box.innerHTML = `<div class="error-box"><strong>${esc(message.title || 'Something needs fixing')}</strong>${esc(message.text || '')}</div>`;
  box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}
function clearFormError(id) {
  const box = $('#' + id);
  if (box) { box.hidden = true; box.innerHTML = ''; }
}
function updateTextCounter() {
  const ta = $('#in-text');
  const counter = $('#in-text-count');
  if (!ta || !counter) return;
  const max = num(state.meta && state.meta.limits && state.meta.limits.max_text_chars, 12000);
  const len = ta.value.length;
  counter.textContent = `${len.toLocaleString('en-GB')} / ${max.toLocaleString('en-GB')} characters`;
  counter.classList.toggle('over', len > max);
}

async function submitCommentForm(form) {
  const provider = (state.meta && state.meta.provider) || {};
  const limits = (state.meta && state.meta.limits) || {};
  const minChars = num(limits.min_text_chars, 8);
  const maxChars = num(limits.max_text_chars, 12000);
  const text = ($('#in-text')?.value || '').trim();
  const url = ($('#in-url')?.value || '').trim();
  clearFormError('ingest-error');
  if (text.length < minChars) {
    showFormError('ingest-error', { title: 'Excerpt is too short', text: `Enter at least ${minChars} characters of public text.` });
    $('#in-text')?.focus();
    return;
  }
  if (text.length > maxChars) {
    showFormError('ingest-error', { title: 'Excerpt is too long', text: `The text has ${text.length.toLocaleString('en-GB')} characters; the limit is ${maxChars.toLocaleString('en-GB')}. Shorten it to the relevant passage.` });
    $('#in-text')?.focus();
    return;
  }
  if (!url) {
    showFormError('ingest-error', { title: 'Source URL is required', text: 'A public source URL is needed for traceability.' });
    $('#in-url')?.focus();
    return;
  }
  const payload = {
    text,
    url,
    title: ($('#in-title')?.value || '').trim(),
    platform: ($('#in-platform')?.value || '').trim(),
    source_type: $('#in-source-type')?.value || 'manual',
    source_id: ($('#in-source-id')?.value || '').trim(),
    discussion_id: ($('#in-discussion')?.value || '').trim(),
    external_id: ($('#in-external')?.value || '').trim(),
    author: ($('#in-author')?.value || '').trim(),
    independent_experience: !!$('#in-indep')?.checked,
    allow_llm: provider.configured ? !!$('#in-llm')?.checked : false,
    context_note: ($('#in-context')?.value || '').trim(),
  };
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Analysing…');
  try {
    const res = await api('/api/ingest/comment', { method: 'POST', body: payload });
    state.lastIngest = { kind: 'single', data: res, at: new Date().toISOString() };
    invalidateAfterCorpusChange();
    await refreshMeta();
    toast(res.created ? `Evidence ${res.evidence.id} ingested and classified.` : `Duplicate: returned existing evidence ${res.evidence.id} unchanged.`, res.created ? 'ok' : 'info');
    await paintCurrent({ after: () => { $('#ingest-result')?.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('ingest-error', { title: 'Could not ingest this item', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

async function submitBatchForm(form) {
  clearFormError('batch-error');
  const raw = ($('#batch-json')?.value || '').trim();
  if (!raw) {
    showFormError('batch-error', { title: 'Nothing to ingest', text: 'Paste a JSON array of items or load the example first.' });
    return;
  }
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch (err) {
    showFormError('batch-error', { title: 'Invalid JSON', text: err.message || 'The editor does not contain valid JSON.' });
    return;
  }
  let items;
  if (Array.isArray(parsed)) items = parsed;
  else if (parsed && typeof parsed === 'object' && Array.isArray(parsed.items)) items = parsed.items;
  else {
    showFormError('batch-error', { title: 'Unexpected batch shape', text: 'Provide a JSON array of items, or an object with an “items” array.' });
    return;
  }
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Ingesting batch…');
  try {
    const res = await api('/api/ingest/batch', { method: 'POST', body: { items } });
    state.lastIngest = { kind: 'batch', data: res, at: new Date().toISOString() };
    if (num(res.created) > 0) {
      invalidateAfterCorpusChange();
      await refreshMeta();
    }
    toast(`Batch processed: ${res.created} created, ${res.duplicates} duplicate(s), ${(res.errors || []).length} error(s).`, num(res.created) > 0 ? 'ok' : 'info');
    await paintCurrent({ after: () => { $('#ingest-result')?.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('batch-error', { title: 'Batch request failed', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

async function submitSheetForm(form) {
  clearFormError('sheet-error');
  const file = $('#sheet-file') && $('#sheet-file').files && $('#sheet-file').files[0];
  if (!file) {
    showFormError('sheet-error', { title: 'Choose a file first', text: 'Select an .xlsx or .csv file of public excerpts (you can start from the template).' });
    return;
  }
  const limits = (state.meta && state.meta.limits) || {};
  const maxUpload = num(limits.max_upload_bytes, 1048576);
  if (file.size > maxUpload) {
    showFormError('sheet-error', { title: 'File is too large', text: `The file is ${(file.size / (1024 * 1024)).toFixed(2)} MB; the limit is ${Math.max(1, Math.round(maxUpload / (1024 * 1024)))} MB. Split it into smaller files.` });
    return;
  }
  const provider = (state.meta && state.meta.provider) || {};
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Reading & analysing rows…');
  try {
    const contentBase64 = await readFileBase64(file);
    const payload = {
      filename: file.name,
      content_base64: contentBase64,
      defaults: {
        url: ($('#sheet-url') && $('#sheet-url').value || '').trim(),
        title: ($('#sheet-title') && $('#sheet-title').value || '').trim(),
        platform: ($('#sheet-platform') && $('#sheet-platform').value || '').trim(),
        source_type: ($('#sheet-source-type') && $('#sheet-source-type').value) || 'manual',
        source_id: ($('#sheet-source-id') && $('#sheet-source-id').value || '').trim(),
        discussion_id: ($('#sheet-discussion') && $('#sheet-discussion').value || '').trim(),
        context_note: ($('#sheet-context') && $('#sheet-context').value || '').trim(),
        independent_experience: !!($('#sheet-indep') && $('#sheet-indep').checked),
        allow_llm: provider.configured ? !!($('#sheet-llm') && $('#sheet-llm').checked) : false,
      },
    };
    const res = await api('/api/ingest/spreadsheet', { method: 'POST', body: payload });
    state.lastIngest = { kind: 'sheet', data: res, at: new Date().toISOString() };
    if (num(res.created) > 0) {
      invalidateAfterCorpusChange();
      await refreshMeta();
    }
    toast(res.message || 'Spreadsheet processed.', num(res.created) > 0 ? 'ok' : 'info', 5600);
    await paintCurrent({ after: () => { $('#ingest-result')?.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('sheet-error', { title: 'Could not process this spreadsheet', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

async function submitUrlForm(form) {
  clearFormError('url-error');
  const provider = (state.meta && state.meta.provider) || {};
  const url = ($('#url-input')?.value || '').trim();
  if (!url) {
    showFormError('url-error', { title: 'URL is required', text: 'Enter a public http(s) page address.' });
    $('#url-input')?.focus();
    return;
  }
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Fetching & analysing…');
  try {
    const res = await api('/api/ingest/url', { method: 'POST', body: { url, allow_llm: provider.configured ? !!$('#url-llm')?.checked : false } });
    state.lastIngest = { kind: 'url', data: res, at: new Date().toISOString() };
    invalidateAfterCorpusChange();
    await refreshMeta();
    toast(res.created ? `Page fetched and ingested as ${res.evidence.id}.` : `Page already ingested; returned ${res.evidence.id} unchanged.`, res.created ? 'ok' : 'info');
    await paintCurrent({ after: () => { $('#ingest-result')?.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('url-error', { title: 'Could not fetch or analyse this page', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

/* --------------------------------------------------------------------------
   11. Modes 2 + 5 — Evidence explorer & human validation drawer
   -------------------------------------------------------------------------- */
function sourceTypeInfo(key) {
  return metaBy('source_types', key) || { key, label: String(key || 'unknown').replace(/_/g, ' ') };
}
function emptyFilters() {
  return { q: '', timing: '', theme: '', segment: '', evidence_type: '', source_id: '', human_only: false };
}
function setFilters(patch) {
  state.filters = { ...emptyFilters(), ...(patch || {}) };
}
function buildFilterQuery() {
  const f = state.filters;
  const p = new URLSearchParams();
  if (f.q.trim()) p.set('q', f.q.trim());
  if (f.timing) p.set('timing', f.timing);
  if (f.theme) p.set('theme', f.theme);
  if (f.segment) p.set('segment', f.segment);
  if (f.evidence_type) p.set('evidence_type', f.evidence_type);
  if (f.source_id) p.set('source_id', f.source_id);
  if (f.human_only) p.set('human_only', '1');
  return p.toString();
}
function syncFilterControls() {
  const f = state.filters;
  const set = (id, value) => { const el = $('#' + id); if (el) el.value = value || ''; };
  set('f-q', f.q); set('f-timing', f.timing); set('f-theme', f.theme); set('f-segment', f.segment); set('f-etype', f.evidence_type); set('f-source', f.source_id);
  const human = $('#f-human'); if (human) human.checked = !!f.human_only;
}

function evidenceRowHtml(ev, source) {
  const diffs = evDiff(ev);
  const badges = [
    ev.human_validated ? '<span class="badge badge-human">Human reviewed</span>' : '',
    diffs.length ? `<span class="badge badge-edited" title="${esc(diffs.map((d) => `${d.field}: ${d.was} → ${d.now}`).join('; '))}">Auto changed</span>` : '',
    ev.independent_experience ? '<span class="badge badge-indep">Independent unit</span>' : '',
  ].join('');
  const platform = source && source.platform ? source.platform : '';
  return `<button type="button" class="ev-row${ev.human_validated ? ' validated' : ''}" data-action="open-evidence" data-id="${esc(ev.id)}" aria-label="Open evidence ${esc(ev.id)} for review">
    <span class="ev-main">
      <span class="ev-top">
        <span class="ev-id">${esc(ev.id)}</span>
        ${timingChip(ev.timing_category)}
        ${ev.unsettled ? '<span class="chip tone-amber chip-plain">Unsettled stated</span>' : ''}
        ${badges}
      </span>
      <span class="ev-excerpt">${esc(ev.excerpt)}</span>
      <span class="ev-tags">
        ${(ev.themes || []).length ? (ev.themes || []).map((t) => `<span class="chip chip-plain chip-wrap">${esc(themeInfo(t).label)}</span>`).join('') : '<span class="chip chip-plain">No problem theme</span>'}
        <span class="chip chip-plain">${esc(etypeInfo(ev.evidence_type).label)}</span>
        ${ev.segment && ev.segment !== 'unknown' ? `<span class="chip chip-plain">${esc(segmentInfo(ev.segment).label)}</span>` : ''}
        <span class="chip chip-mono chip-plain">${esc(ev.source_id)}</span>
      </span>
    </span>
    <span class="ev-side">
      <span class="src">${esc(ev.source_id)}</span>
      <span>${esc(platform)}</span>
      <span class="ev-arrow" aria-hidden="true">→</span>
    </span>
  </button>`;
}

function renderEvidenceResults(data) {
  const results = $('#ev-results');
  const count = $('#ev-count');
  if (!results) return;
  state.evList = data;
  if (count) {
    const f = data.filters || {};
    const active = [
      f.timing && timelineFilterLabel(f.timing),
      f.theme && themeInfo(f.theme).label,
      f.segment && segmentInfo(f.segment).label,
      f.evidence_type && etypeInfo(f.evidence_type).label,
      f.source_id,
      f.q && `“${truncate(f.q, 30)}”`,
      f.human_only && 'human-reviewed only',
    ].filter(Boolean);
    count.innerHTML = `<strong>${esc(data.count)}</strong> of ${esc(data.total)} evidence items${active.length ? ` · filtered by ${active.map(esc).join(' · ')}` : ''}`;
  }
  if (!data.items || !data.items.length) {
    results.innerHTML = `<div class="card">${stateBlock('No evidence matches these filters', 'Try removing a filter or clearing the search box.', '<button type="button" class="btn btn-ghost" data-action="reset-filters">Reset filters</button>')}</div>`;
    return;
  }
  const srcById = {};
  (state.sources || []).forEach((s) => { srcById[s.id] = s; });
  results.innerHTML = data.items.map((ev) => evidenceRowHtml(ev, srcById[ev.source_id])).join('');
}
function timelineFilterLabel(key) {
  const t = timingInfo(key);
  return t.short || t.label || key;
}
async function refreshEvidenceResults() {
  const results = $('#ev-results');
  if (!results) return;
  const seq = ++state.evidenceReq;
  const qs = buildFilterQuery();
  results.innerHTML = `<div class="ev-list">${loadingBlock('Filtering evidence…')}</div>`;
  try {
    const data = await api('/api/evidence' + (qs ? `?${qs}` : ''));
    if (seq !== state.evidenceReq || state.tab !== 'evidence') return;
    renderEvidenceResults(data);
  } catch (err) {
    if (seq !== state.evidenceReq) return;
    results.innerHTML = errorBox('Could not load evidence', err.message || String(err));
  }
}
const debouncedEvidenceRefresh = debounce(() => { refreshEvidenceResults(); }, 220);

async function renderEvidence(token) {
  const sources = await ensureSources();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const f = state.filters;
  const timingOpts = (state.meta?.timing_categories || []).map((t) => `<option value="${esc(t.key)}"${f.timing === t.key ? ' selected' : ''}>${esc(t.short || t.label)}</option>`).join('');
  const themeOpts = (state.meta?.themes || []).map((t) => `<option value="${esc(t.key)}"${f.theme === t.key ? ' selected' : ''}>${esc(t.label)}</option>`).join('');
  const segmentOpts = (state.meta?.segments || []).map((s) => `<option value="${esc(s.key)}"${f.segment === s.key ? ' selected' : ''}>${esc(s.label)}</option>`).join('');
  const etypeOpts = (state.meta?.evidence_types || []).map((s) => `<option value="${esc(s.key)}"${f.evidence_type === s.key ? ' selected' : ''}>${esc(s.label)}</option>`).join('');
  const sourceOpts = `<option value="">All sources</option>${sources.map((s) => `<option value="${esc(s.id)}"${f.source_id === s.id ? ' selected' : ''}>${esc(s.id)} · ${esc(truncate(s.title || s.platform || 'source', 44))}</option>`).join('')}`;
  view.innerHTML = `
    ${pageHead({
      mode: 'Modes 2 + 5 · Classification & evidence validation',
      eyebrow: 'Evidence Explorer',
      title: 'Inspect every item, then correct the labels',
      lede: 'Every evidence item is a verbatim public excerpt with a traceable source. Open any row to see what the engine saw, override timing, evidence type, themes, role or segment, and keep the automatic output preserved for comparison.',
      actions: '<button type="button" class="btn btn-primary" data-action="go-tab" data-tab="ingest">Ingest evidence</button><a class="btn btn-ghost" href="/api/export">Export JSON</a>',
    })}
    <div class="filter-bar" role="search" aria-label="Filter evidence">
      <div class="filters-grid">
        <div class="filter-field"><label for="f-q">Search</label><input class="input" id="f-q" type="search" placeholder="Excerpt, theme, method…" value="${esc(f.q)}" autocomplete="off"></div>
        <div class="filter-field"><label for="f-timing">Timing</label><select class="select" id="f-timing"><option value="">All timing</option>${timingOpts}</select></div>
        <div class="filter-field"><label for="f-theme">Theme</label><select class="select" id="f-theme"><option value="">All themes</option>${themeOpts}</select></div>
        <div class="filter-field"><label for="f-segment">Segment</label><select class="select" id="f-segment"><option value="">All segments</option>${segmentOpts}</select></div>
        <div class="filter-field"><label for="f-etype">Evidence type</label><select class="select" id="f-etype"><option value="">All types</option>${etypeOpts}</select></div>
        <div class="filter-field"><label for="f-source">Source</label><select class="select" id="f-source">${sourceOpts}</select></div>
      </div>
      <div class="filter-foot">
        <div class="row">
          <span class="results-line" id="ev-count" aria-live="polite">Loading evidence…</span>
          <label class="checkbox"><input type="checkbox" id="f-human"${f.human_only ? ' checked' : ''}><span>Only human-reviewed items</span></label>
        </div>
        <div class="row">
          <button type="button" class="btn btn-ghost btn-sm" data-action="reset-filters">Reset filters</button>
          <span class="hint">Click any item to review it. Esc closes the drawer.</span>
        </div>
      </div>
    </div>
    <div id="ev-results" class="ev-list" aria-live="polite">${loadingBlock('Loading evidence…')}</div>`;
  await refreshEvidenceResults();
}

/* ---- Drawer -------------------------------------------------------------- */
function drawerFocusable(drawer) {
  return $$('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), summary, [tabindex]:not([tabindex="-1"])', drawer)
    .filter((el) => el.getClientRects().length > 0);
}
function applyDrawerState(open) {
  document.body.classList.toggle('drawer-open', !!open);
  const app = $('#app');
  if (!app) return;
  if (open) { app.setAttribute('inert', ''); app.setAttribute('aria-hidden', 'true'); }
  else { app.removeAttribute('inert'); app.removeAttribute('aria-hidden'); }
}
function focusDrawerClose() {
  window.setTimeout(() => { const btn = $('#drawer-root .drawer-close'); if (btn) btn.focus({ preventScroll: true }); }, 0);
}
function renderDrawerShell() {
  const root = $('#drawer-root');
  if (!root) return;
  root.innerHTML = `<div class="drawer-overlay" data-overlay>
    <div class="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title" aria-busy="true">
      <div class="drawer-head">
        <div><div class="eyebrow">Evidence detail · loading</div><div class="drawer-title" id="drawer-title"><span class="ev-id">${esc(state.drawerId)}</span></div></div>
        <button type="button" class="drawer-close" data-action="close-drawer" aria-label="Close evidence detail">×</button>
      </div>
      <div class="drawer-body"><div class="drawer-loading"><span class="spinner" aria-hidden="true"></span><span>Loading the excerpt, automatic analysis and review form…</span></div></div>
    </div>
  </div>`;
  applyDrawerState(true);
  focusDrawerClose();
}
async function openEvidence(id) {
  if (!id) return;
  state.pendingOpenEvidence = null;
  const switching = state.drawerId !== id || !state.drawerData;
  if (switching) {
    const active = document.activeElement;
    if (active && typeof active.focus === 'function' && !$('#drawer-root')?.contains(active)) state.drawerReturnFocus = active;
    state.drawerId = id;
    state.drawerData = null;
    renderDrawerShell();
  } else {
    state.drawerId = id;
  }
  try {
    const data = await api('/api/evidence/' + encodeURIComponent(id));
    if (state.drawerId !== id) return;
    state.drawerData = data;
    renderDrawer();
  } catch (err) {
    if (state.drawerId !== id) return;
    const root = $('#drawer-root');
    if (!root) return;
    root.innerHTML = `<div class="drawer-overlay" data-overlay>
      <div class="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
        <div class="drawer-head">
          <div><div class="eyebrow">Evidence detail</div><div class="drawer-title" id="drawer-title"><span class="ev-id">${esc(id)}</span></div></div>
          <button type="button" class="drawer-close" data-action="close-drawer" aria-label="Close evidence detail">×</button>
        </div>
        <div class="drawer-body">${errorBox('Evidence item unavailable', err.message || String(err))}</div>
        <div class="drawer-foot"><span class="hint">Nothing was changed.</span><button type="button" class="btn btn-ghost" data-action="close-drawer">Close</button></div>
      </div>
    </div>`;
    applyDrawerState(true);
    focusDrawerClose();
  }
}
function closeDrawer({ restoreFocus = true, silent = false } = {}) {
  const root = $('#drawer-root');
  const wasOpen = !!state.drawerId;
  const id = state.drawerId;
  state.drawerId = null;
  state.drawerData = null;
  if (root) root.innerHTML = '';
  if (wasOpen || !silent) applyDrawerState(false);
  const target = state.drawerReturnFocus;
  state.drawerReturnFocus = null;
  if (!restoreFocus || !wasOpen) return;
  window.setTimeout(() => {
    let el = null;
    if (target && document.contains(target) && !target.disabled && typeof target.focus === 'function') el = target;
    if (!el && id) {
      try { el = document.querySelector(`.ev-row[data-id="${id}"]`); } catch (err) { el = null; }
    }
    if (el) el.focus({ preventScroll: true });
  }, 0);
}
function optionsHtml(pairs, selected) {
  return pairs.map(([value, label]) => `<option value="${esc(value)}"${value === selected ? ' selected' : ''}>${esc(label)}</option>`).join('');
}
function renderDrawer(opts = {}) {
  const root = $('#drawer-root');
  const data = state.drawerData;
  if (!root || !data) return;
  const ev = data.evidence || {};
  const src = data.source || {};
  const auto = ev.auto_json || {};
  const active = document.activeElement;
  const activeId = active && active.id ? active.id : '';
  const diffs = evDiff(ev);
  const themes = (state.meta && state.meta.themes) || [];
  const themeQuotes = ev.theme_evidence || {};
  const selected = new Set(ev.themes || []);
  const autoThemes = new Set(ev.auto_themes || []);
  const timingOpts = optionsHtml((state.meta?.timing_categories || []).map((t) => [t.key, t.label]), ev.timing_category);
  const etypeOpts = optionsHtml((state.meta?.evidence_types || []).map((t) => [t.key, t.label]), ev.evidence_type);
  const roleOpts = optionsHtml((state.meta?.roles || []).map((t) => [t.key, t.label]), ev.role);
  const segmentOpts = optionsHtml((state.meta?.segments || []).map((t) => [t.key, t.label]), ev.segment);
  const themeChecks = themes.map((t) => {
    const quotes = Array.isArray(themeQuotes[t.key]) ? themeQuotes[t.key] : [];
    const isOn = selected.has(t.key);
    const autoOn = autoThemes.has(t.key);
    const quoteHtml = quotes.length ? `<span class="theme-quotes">Automatic quote${quotes.length > 1 ? 's' : ''}: ${quotes.slice(0, 4).map((q) => `<span class="quote-chip">“${esc(truncate(q, 120))}”</span>`).join('')}</span>` : '';
    const autoNote = autoOn && !isOn ? '<span class="hint"> (coded automatically)</span>' : (!autoOn && isOn ? '<span class="hint"> (added by reviewer)</span>' : '');
    return `<label class="theme-check" title="${esc(t.problem || '')}"><input type="checkbox" name="d-theme" value="${esc(t.key)}"${isOn ? ' checked' : ''}><span><span>${esc(t.label)}</span>${autoNote}${quoteHtml}</span></label>`;
  }).join('');
  const badges = [
    ev.human_validated ? '<span class="badge badge-human">Human reviewed</span>' : '<span class="badge badge-auto">Automatic labels</span>',
    diffs.length ? `<span class="badge badge-edited">${esc(diffs.length)} auto label${diffs.length === 1 ? '' : 's'} changed</span>` : '',
    ev.independent_experience ? '<span class="badge badge-indep">Independent unit</span>' : '',
  ].join('');
  const min = auto.timing_days_min;
  const max = auto.timing_days_max;
  const daysText = (min == null && max == null) ? 'No day count extracted' : `${min == null ? '?' : esc(min)}–${max == null ? '?' : esc(max)} day(s)`;
  const autoRoles = (Array.isArray(auto.roles) && auto.roles.length ? auto.roles : [auto.role]).filter(Boolean).map((r) => roleInfo(r).label).join(', ') || 'Not stated';
  const autoSegments = (Array.isArray(auto.segments) && auto.segments.length ? auto.segments : [auto.segment]).filter(Boolean).map((s) => segmentInfo(s).label).join(', ') || 'Not stated';

  root.innerHTML = `<div class="drawer-overlay" data-overlay>
    <div class="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title">
      <div class="drawer-head${opts.flash ? ' save-flash' : ''}">
        <div style="min-width:0">
          <div class="eyebrow">Evidence detail · ${esc(src.id || ev.source_id || '')}${src.platform ? ` · ${esc(src.platform)}` : ''}</div>
          <div class="drawer-title" id="drawer-title"><span class="ev-id">${esc(ev.id)}</span>${timingChip(ev.timing_category)}${badges}</div>
        </div>
        <button type="button" class="drawer-close" data-action="close-drawer" aria-label="Close evidence detail">×</button>
      </div>
      <div class="drawer-body">
        <section class="drawer-section" aria-labelledby="d-sec-excerpt">
          <h3 id="d-sec-excerpt">Excerpt &amp; provenance ${ctChip('direct_evidence')}</h3>
          <div class="quote-block">${esc(ev.excerpt || '')}</div>
          <dl class="prov-grid">
            ${kv('Source', extLink(src.url, `${src.id || ev.source_id || ''} · ${truncate(src.title || src.platform || 'source', 64)}`))}
            ${kv('Platform', `${esc(src.platform || '—')}${src.source_type ? ` · ${esc(sourceTypeInfo(src.source_type).label)}` : ''}`)}
            ${kv('Published / accessed', `${esc(src.published_date || 'date not stated')} · accessed ${esc(fmtDate(src.accessed_at, false) || '—')}`)}
            ${kv('Source URL', extLink(src.url, truncate(displayUrl(src.url), 60), 'src-url'))}
            ${kv('Author key', ev.author_key ? `<span class="mono">${esc(ev.author_key)}</span> <span class="hint">hashed; raw handle never stored</span>` : '<span class="muted">not provided</span>')}
            ${kv('Discussion / external ID', `${esc(ev.discussion_id || '—')} · ${esc(ev.external_id || 'no external ID')}`)}
            ${kv('Support counting', ev.independent_experience ? 'Confirmed independent experience — counts as one unit' : 'Not confirmed independent — the discussion counts at most once')}
            ${kv('Engine record', `${esc(engineModeLabel(ev.engine_mode))} · confidence ${esc(ev.confidence ?? '—')} · updated ${esc(fmtDate(ev.updated_at) || '—')}`)}
          </dl>
        </section>

        <section class="drawer-section${opts.flash ? ' save-flash' : ''}" aria-labelledby="d-sec-review">
          <h3 id="d-sec-review">Your review · Mode 5 <span class="hint">Human labels are final; the automatic output stays preserved below.</span></h3>
          <form id="review-form" class="label-form" novalidate>
            <div class="form-grid">
              <div class="field"><label for="d-timing">Settlement timing</label><select class="select" id="d-timing">${timingOpts}</select></div>
              <div class="field"><label for="d-etype">Evidence type</label><select class="select" id="d-etype">${etypeOpts}</select></div>
              <div class="field"><label for="d-role">Role of the speaker</label><select class="select" id="d-role">${roleOpts}</select></div>
              <div class="field"><label for="d-segment">Relationship segment</label><select class="select" id="d-segment">${segmentOpts}</select></div>
            </div>
            <div class="field">
              <span class="field-label"><span>Behavioural themes</span><span class="opt">${selected.size} selected</span></span>
              <div class="theme-checks">${themeChecks}</div>
              <span class="hint">Quote chips are the words that triggered each theme automatically. A ticked theme without a quote is the reviewer's own judgement.</span>
            </div>
            <label class="checkbox"><input type="checkbox" id="d-indep"${ev.independent_experience ? ' checked' : ''}><span>Confirmed independent experience — counts as its own support unit within this discussion</span></label>
            <div class="field"><label for="d-notes">Reviewer notes <span class="opt">optional · max 1000 characters</span></label><textarea class="textarea" id="d-notes" rows="3" maxlength="1000" placeholder="Why a label changed, or context for later validation…">${esc(ev.human_notes || '')}</textarea></div>
            <div id="d-error" class="form-error" hidden></div>
          </form>
        </section>

        <section class="drawer-section" aria-labelledby="d-sec-engine">
          <h3 id="d-sec-engine">What the engine saw (automatic, preserved) ${ctChip('ai_interpretation')}</h3>
          <div class="explain-grid">
            ${kv('Automatic timing', `${timingChip(auto.timing_category || ev.auto_timing_category)} <span class="hint">${esc(timingInfo(auto.timing_category || ev.auto_timing_category).label)}</span>`)}
            ${kv('Timing basis', `<span class="chip chip-mono chip-plain chip-wrap">${esc(auto.timing_basis || '—')}</span> <span class="hint">${esc(basisLabel(auto.timing_basis))}</span>`)}
            ${kv('Stated duration span', auto.timing_evidence ? `<span class="quote-chip">“${esc(auto.timing_evidence)}”</span>` : '<span class="muted">No explicit settlement duration found</span>')}
            ${kv('Extracted day count', `${esc(daysText)} · confidence ${esc(auto.timing_confidence || '—')}`)}
            ${kv('Unsettled / vague delay', `${auto.unsettled ? '<span class="chip tone-amber">Unsettled wording</span>' : '<span class="chip chip-plain">No unsettled wording</span>'} ${auto.vague_delay ? '<span class="chip tone-amber">Vague delay</span>' : ''} ${auto.cycle_hint ? `<span class="chip chip-plain">Cycle: ${esc(auto.cycle_hint)}</span>` : ''}`)}
            ${kv('Evidence type (auto)', `${esc(etypeInfo(auto.evidence_type || ev.auto_evidence_type).label)} <span class="hint">basis: ${esc(auto.evidence_type_basis || '—')}</span>`)}
            ${kv('Role & segment (auto)', `${esc(autoRoles)} · ${esc(autoSegments)}`)}
            ${kv('Themes (auto)', (auto.themes || []).length ? themeChips(auto.themes) : '<span class="muted">None coded</span>')}
            ${kv('Explicit reason (verbatim clause)', `${auto.explicit_reason && auto.explicit_reason !== 'Not stated' ? `<span class="quote-chip">“${esc(auto.explicit_reason)}”</span>` : '<span class="muted">Not stated</span>'}`)}
            ${kv('Workaround (verbatim)', auto.workaround && auto.workaround !== 'Not stated' ? `<span class="quote-chip">“${esc(truncate(auto.workaround, 240))}”</span>` : '<span class="muted">Not stated</span>')}
            <div class="full">${kv('Actual behaviour (verbatim)', auto.actual_behaviour && auto.actual_behaviour !== 'Not stated' ? `<span class="quote-chip">“${esc(truncate(auto.actual_behaviour, 300))}”</span>` : '<span class="muted">Not stated</span>')}</div>
            <div class="full">${kv('Automatic summary', `${esc(auto.ai_summary || '—')} <span class="hint">(rule-based synthesis, not a validated causal claim)</span>`)}</div>
          </div>
        </section>

        <section class="drawer-section" aria-labelledby="d-sec-auto">
          <h3 id="d-sec-auto">Preserved automatic output &amp; differences ${ctChip('method')}</h3>
          ${diffs.length
    ? `<div class="diff-list">${diffs.map((d) => `<div class="diff-line"><span class="strong">${esc(d.field)}</span><span class="was">${esc(d.was)}</span><span aria-hidden="true">→</span><span class="now">${esc(d.now)}</span></div>`).join('')}</div><p class="hint mt-8">“Was” is the preserved automatic label; “now” is the current human label.</p>`
    : `<p class="hint">${ev.human_validated ? 'Human review is saved with no difference from the automatic labels (notes or confirmation only).' : 'No human edits yet — the final labels equal the automatic output.'}</p>`}
          <details class="auto-panel mt-12"><summary>Show the full automatic JSON (auto_json)</summary><pre>${esc(JSON.stringify(auto, null, 2))}</pre></details>
        </section>
      </div>
      <div class="drawer-foot">
        <div class="row">
          <button type="button" id="d-reset" class="btn btn-danger btn-sm" data-action="reset-review"${ev.human_validated ? '' : ' disabled'} title="Restore the preserved automatic analysis">Reset to automatic</button>
          <span class="hint">${ev.human_validated ? 'Human-reviewed item' : 'Not yet human-reviewed'}</span>
        </div>
        <div class="row">
          <button type="button" class="btn btn-ghost" data-action="close-drawer">Close</button>
          <button type="submit" id="d-save" form="review-form" class="btn btn-primary">Save review</button>
        </div>
      </div>
    </div>
  </div>`;
  applyDrawerState(true);
  if (opts.flash) {
    const sec = $('#d-sec-review');
    if (sec && sec.scrollIntoView) sec.scrollIntoView({ block: 'nearest' });
  }
  if (activeId) {
    const el = document.getElementById(activeId);
    if (el && !el.disabled) { el.focus({ preventScroll: true }); return; }
  }
  focusDrawerClose();
}
function drawerError(message, title = 'Could not save the review') {
  const box = $('#d-error');
  if (!box) return;
  box.hidden = false;
  box.innerHTML = `<div class="error-box"><strong>${esc(title)}</strong>${esc(message)}</div>`;
  box.scrollIntoView({ block: 'nearest' });
}
async function saveReview(event) {
  if (event) event.preventDefault();
  const id = state.drawerId;
  const form = $('#review-form');
  if (!id || !form) return;
  const box = $('#d-error');
  if (box) { box.hidden = true; box.innerHTML = ''; }
  const payload = {
    timing_category: $('#d-timing')?.value || 'unclear',
    evidence_type: $('#d-etype')?.value || 'unknown',
    themes: $$('input[name="d-theme"]:checked', form).map((x) => x.value),
    role: $('#d-role')?.value || 'unknown',
    segment: $('#d-segment')?.value || 'unknown',
    independent_experience: !!$('#d-indep')?.checked,
    human_notes: ($('#d-notes')?.value || '').trim(),
  };
  const btn = $('#d-save');
  setBusy(btn, true, 'Saving…');
  try {
    const res = await api('/api/evidence/' + encodeURIComponent(id), { method: 'PATCH', body: payload });
    if (state.drawerId !== id) return;
    state.drawerData = { evidence: res.evidence, source: res.source };
    invalidateAfterReview();
    renderDrawer({ flash: true });
    toast(res.message || `Saved human review for ${id}.`);
    if (state.tab === 'evidence') refreshEvidenceResults();
  } catch (err) {
    setBusy(btn, false);
    drawerError(err.message || String(err));
  }
}
async function resetReview() {
  const id = state.drawerId;
  const ev = state.drawerData && state.drawerData.evidence;
  if (!id || !ev || !ev.human_validated) return;
  const box = $('#d-error');
  if (box) { box.hidden = true; box.innerHTML = ''; }
  const btn = $('#d-reset');
  setBusy(btn, true, 'Resetting…');
  try {
    const res = await api('/api/evidence/' + encodeURIComponent(id) + '/reset', { method: 'POST', body: {} });
    if (state.drawerId !== id) return;
    state.drawerData = { evidence: res.evidence, source: res.source };
    invalidateAfterReview();
    renderDrawer({ flash: true });
    toast(res.message || `Restored the automatic analysis for ${id}.`, 'info');
    if (state.tab === 'evidence') refreshEvidenceResults();
  } catch (err) {
    setBusy(btn, false);
    drawerError(err.message || String(err), 'Could not reset this item');
  }
}
function trapDrawerFocus(event) {
  if (event.key !== 'Tab' || !state.drawerId) return;
  const drawer = $('#drawer-root .drawer');
  if (!drawer) return;
  const focusables = drawerFocusable(drawer);
  if (!focusables.length) { event.preventDefault(); return; }
  const first = focusables[0];
  const last = focusables[focusables.length - 1];
  const active = document.activeElement;
  if (!drawer.contains(active)) { event.preventDefault(); first.focus(); return; }
  if (event.shiftKey && active === first) { event.preventDefault(); last.focus(); }
  else if (!event.shiftKey && active === last) { event.preventDefault(); first.focus(); }
}

/* --------------------------------------------------------------------------
   12. Mode 3 — Pattern discovery
   -------------------------------------------------------------------------- */
function outcomePatternCard(op) {
  const sup = op.support || {};
  const examples = op.examples || [];
  const units = num(sup.support_units);
  const basisCounts = {};
  examples.forEach((ex) => { const key = ex.timing_basis || 'not recorded'; basisCounts[key] = (basisCounts[key] || 0) + 1; });
  const basisChips = Object.entries(basisCounts).map(([key, n]) => `<span class="basis-chip"><b>${n}</b> ${esc(basisLabel(key))}</span>`).join('');
  const exHtml = examples.slice(0, 3).map((ex) => `<button type="button" class="example" data-action="open-evidence" data-id="${esc(ex.evidence_id)}" title="Open ${esc(ex.evidence_id)} in the review drawer">
      <span class="ex-top"><span class="ev-id">${esc(ex.evidence_id)}</span>${ex.timing_evidence ? `<span class="quote-chip">“${esc(truncate(ex.timing_evidence, 80))}”</span>` : ''}<span class="chip chip-mono chip-plain chip-wrap">${esc(basisLabel(ex.timing_basis))}</span>${ex.unsettled ? '<span class="chip tone-amber chip-plain">Unsettled stated</span>' : ''}${ex.evidence_type ? `<span class="chip chip-plain">${esc(etypeInfo(ex.evidence_type).label)}</span>` : ''}</span>
      <span class="ex-text">${esc(truncate(ex.excerpt, 280))}</span>
    </button>`).join('');
  const sourceCount = (op.source_ids || []).length;
  const moreBtn = examples.length > 3
    ? `<p class="hint">Showing 3 of ${esc(examples.length)} coded examples. <button type="button" class="link-btn" data-action="filter-evidence" data-timing="${esc(op.timing_category)}">Open all ${esc(sup.evidence_items ?? examples.length)} in the explorer →</button></p>`
    : `<div class="row"><button type="button" class="link-btn" data-action="filter-evidence" data-timing="${esc(op.timing_category)}">Open ${esc(examples.length)} item(s) in the explorer →</button></div>`;
  const body = units > 0
    ? `${exHtml}${moreBtn}${basisChips ? `<div class="basis-list" aria-label="Unclear-timing basis counts">${basisChips}</div><p class="basis-note">Support units are distinct discussions unless an experience is confirmed independent: ${esc(sup.support_units)} unit(s) from ${esc(sup.distinct_discussions)} discussion(s); ${esc(sup.confirmed_independent_experiences)} confirmed independent; ${esc(sup.first_hand_units)} first-hand. Basis chips count the coded examples shown in the corpus for this category.</p>` : ''}`
    : `<p class="hint">${esc(op.empty_note || 'No evidence in the loaded corpus is classified in this category. This is an evidence gap, not evidence that the outcome does not occur.')}</p>`;
  return `<article class="outcome-card${units > 0 ? '' : ' empty'} tone-${esc(op.tone || 'slate')}">
    <div class="outcome-head">
      <div><div class="outcome-name">${esc(op.label)}</div><div class="outcome-story">${esc(op.story_name || '')}</div></div>
      <div class="outcome-count"><div class="big">${esc(units)}</div><div class="sub">support units · ${pct(op.share_of_support_units_pct, 1)}</div></div>
    </div>
    <div class="outcome-meta">${ctChip('ai_interpretation')}${units > 0 ? `${strengthChip(op.evidence_strength)}<span>${esc(sup.evidence_items)} items</span><span>·</span><span>${esc(sourceCount)} source(s)</span>` : '<span>No coded examples yet</span>'}</div>
    <p class="outcome-interp">${esc(op.interpretation || '')}</p>
    ${body}
  </article>`;
}

function themePatternCard(pat) {
  const sup = pat.support || {};
  const srcMap = {};
  (pat.sources || []).forEach((s) => { srcMap[s.id] = s; });
  const srcLink = (sid) => {
    const s = srcMap[sid];
    return s ? extLink(s.url, sid, 'chip chip-mono chip-outline') : `<span class="chip chip-mono chip-plain">${esc(sid || '')}</span>`;
  };
  const evBtn = (id) => `<button type="button" class="id-chip" data-action="open-evidence" data-id="${esc(id)}">${esc(id)}</button>`;
  const allQuotes = pat.theme_evidence_quotes || [];
  const quotesHtml = allQuotes.slice(0, 5).map((q) => `<li class="quote-item">“${esc(q.quote)}”<div class="q-src">${evBtn(q.evidence_id)}${srcLink(q.source_id)}</div></li>`).join('');
  const reasons = pat.explicit_reasons || [];
  const workarounds = pat.workarounds || [];
  const counters = pat.counter_examples_or_nuance || [];
  const mix = (pat.timing_mix && pat.timing_mix.by_units) || [];
  const mixTotal = sup.support_units || mix.reduce((acc, x) => acc + num(x.count), 0);
  const mixRows = mix.map((x) => meterRow(x.label, x.count, mixTotal, timingInfo(x.key).tone || 'slate', String(x.count))).join('');

  return `<details class="pattern"${pat.rank === 1 ? ' open' : ''}>
    <summary class="pattern-summary">
      <span class="pat-rank">${esc(pat.rank)}</span>
      <span class="pat-head-main">
        <span class="pat-name">${esc(pat.label)} <span class="story">${esc(pat.story_name || '')}</span></span>
        <span class="pat-sub">${strengthChip(pat.evidence_strength)}<span>${esc(sup.support_units)} support units</span><span>·</span><span>${esc(sup.first_hand_units)} first-hand</span><span>·</span><span>${esc((pat.source_ids || []).length)} sources</span></span>
      </span>
      <span class="pat-chevron" aria-hidden="true">▾</span>
    </summary>
    <div class="pattern-body">
      <div class="pattern-cols">
        <div class="stack-sm">
          <div class="pattern-block"><h4>Problem</h4><p>${esc(pat.problem || '')}</p></div>
          <div class="pattern-block"><h4>Interpretation ${ctChip('ai_interpretation')}</h4><p>${esc(pat.interpretation || '')}</p></div>
          <div class="pattern-block">
            <h4>Verbatim evidence quotes ${ctChip('direct_evidence')}</h4>
            ${quotesHtml ? `<ul class="quote-list">${quotesHtml}</ul>${allQuotes.length > 5 ? `<p class="hint mt-8">Showing 5 of ${esc(allQuotes.length)} quote spans for this theme. All coded items are listed below and in the evidence ledger.</p>` : ''}` : '<p class="hint">No verbatim quote span was recorded for this theme.</p>'}
          </div>
          ${reasons.length ? `<div class="pattern-block"><h4>Explicit reasons stated ${ctChip('direct_evidence')}</h4>
            <ul class="quote-list">${reasons.slice(0, 4).map((r) => `<li class="quote-item">“${esc(r.quote)}”<div class="q-src">${evBtn(r.evidence_id)}${srcLink(r.source_id)}${r.timing_category ? timingChip(r.timing_category) : ''}</div></li>`).join('')}</ul>
            <p class="hint mt-8">${esc(reasons[0].note || 'Verbatim causal clause. It may explain a workaround, a product design choice or an outcome, not necessarily the cause of a delay.')}</p>
          </div>` : ''}
          ${workarounds.length ? `<div class="pattern-block"><h4>Workarounds &amp; coping behaviours ${ctChip('direct_evidence')}</h4>
            <ul class="quote-list">${workarounds.slice(0, 4).map((w) => `<li class="quote-item">“${esc(truncate(w.quote, 300))}”<div class="q-src">${evBtn(w.evidence_id)}${srcLink(w.source_id)}</div></li>`).join('')}</ul>
          </div>` : ''}
          ${counters.length ? `<div class="pattern-block"><h4>Counter-examples &amp; nuance ${ctChip('direct_evidence')}</h4>
            <ul class="quote-list">${counters.slice(0, 4).map((c) => `<li class="quote-item">“${esc(truncate(c.excerpt, 240))}”<div class="q-src">${evBtn(c.evidence_id)}${srcLink(c.source_id)}${c.timing_category ? timingChip(c.timing_category) : ''}</div><p class="basis-note">${esc(c.why || '')}</p></li>`).join('')}</ul>
          </div>` : ''}
        </div>
        <div class="pat-side">
          <div class="side-box">
            <h4>Support &amp; strength</h4>
            <div class="kv-chips mb-8">${strengthChip(pat.evidence_strength)}<span class="chip chip-plain">${esc(sup.support_units)} support units</span><span class="chip chip-plain">${esc(sup.evidence_items)} items</span><span class="chip chip-plain">${esc(sup.first_hand_units)} first-hand units</span></div>
            <p class="hint">${esc((pat.evidence_strength && pat.evidence_strength.rationale) || '')}</p>
            ${(pat.unsettled_items || pat.vague_delay_items) ? `<p class="hint mt-8">${esc(pat.unsettled_items || 0)} item(s) say a debt is unsettled without a duration; ${esc(pat.vague_delay_items || 0)} describe a vague delay.</p>` : ''}
          </div>
          <div class="side-box">
            <h4>Timing mix (support units)</h4>
            ${mixRows || '<p class="hint">No timing data.</p>'}
            <p class="hint mt-8">${esc((pat.timing_mix && pat.timing_mix.note) || '')}</p>
          </div>
          ${(pat.top_segments || []).length ? `<div class="side-box"><h4>Segments</h4><div class="kv-chips">${pat.top_segments.map((s) => `<span class="chip chip-plain">${esc(s.label)} <b>${esc(s.count)}</b></span>`).join('')}</div></div>` : ''}
          ${(pat.top_roles || []).length ? `<div class="side-box"><h4>Roles</h4><div class="kv-chips">${pat.top_roles.map((s) => `<span class="chip chip-plain">${esc(s.label)} <b>${esc(s.count)}</b></span>`).join('')}</div></div>` : ''}
          ${(pat.methods_mentioned || []).length ? `<div class="side-box"><h4>Methods mentioned</h4><div class="kv-chips">${pat.methods_mentioned.slice(0, 8).map((m) => `<span class="chip chip-plain">${esc(m.label)} <b>${esc(m.count)}</b></span>`).join('')}</div></div>` : ''}
          ${(pat.unanswered_questions || []).length ? `<div class="side-box"><h4>Open questions ${ctChip('unvalidated_hypothesis')}</h4><ul class="assumption-list">${pat.unanswered_questions.map((q) => `<li>${esc(q)}</li>`).join('')}</ul></div>` : ''}
        </div>
      </div>
      <div class="pat-foot">
        <span class="lbl"><b>Evidence (${esc((pat.evidence_ids || []).length)}):</b></span>
        <span class="kv-chips">${evIdChips(pat.evidence_ids, 12)}</span>
        <button type="button" class="btn btn-soft btn-sm" data-action="filter-evidence" data-theme="${esc(pat.theme)}">Open in Evidence Explorer →</button>
      </div>
    </div>
  </details>`;
}

async function renderPatterns(token) {
  const p = await ensurePatterns();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const outcomes = (p.outcome_patterns || []).map(outcomePatternCard).join('');
  const themeCards = (p.theme_patterns || []).map(themePatternCard).join('');
  const contradictions = (p.contradictions_and_nuance || []).map((c) => `<div class="side-box">
      <div class="rt-block-title">${esc(c.title)}</div>
      <p class="small">${esc(c.detail)}</p>
      <div class="kv-chips mt-8">${evIdChips(c.evidence_ids, 10)}</div>
    </div>`).join('');
  const landscape = p.landscape || {};
  const methodGroups = (landscape.methods || []).map((g) => `<section class="landscape-group">
      <h3>${esc(g.label)} <small>${esc(g.method_count)} method(s) · ${esc(g.mention_count)} mention(s)</small></h3>
      <div class="method-list">${(g.methods || []).map((m) => `<div class="method-item">
          <div class="method-top"><b>${esc(m.label)}</b><span>${esc(m.count)} mention${num(m.count) === 1 ? '' : 's'}</span></div>
          <div class="method-ids">${evIdChips(m.evidence_ids, 10)}</div>
        </div>`).join('')}</div>
    </section>`).join('');
  const miniTable = (title, columns, rows) => `<section class="card card-pad">
      <div class="card-head"><div><h2 class="card-title">${esc(title)}</h2></div></div>
      <div class="table-wrap plain"><table class="data"><thead><tr>${columns.map((c, i) => `<th${i > 0 ? ' class="num"' : ''}>${esc(c)}</th>`).join('')}</tr></thead>
        <tbody>${rows.map((r) => `<tr>${r.map((cell, i) => `<td${i > 0 ? ' class="num"' : ''}>${esc(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
    </section>`;
  const segmentRows = (landscape.segments || []).map((s) => [s.label, s.count, pct(s.share_pct, 1)]);
  const typeRows = (landscape.evidence_types || []).map((s) => [s.label, s.count, pct(s.share_pct, 1)]);
  const roleRows = (landscape.roles || []).map((s) => [s.label, s.count]);

  view.innerHTML = `
    ${pageHead({
      mode: 'Mode 3 · Pattern discovery',
      title: 'Behavioural patterns behind settlement timing',
      lede: 'What the loaded corpus says about how, when and why shared expenses get settled — or do not. Counts describe this convenience sample only; themes are associations, never proven causes.',
      actions: '<button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="evidence">Open Evidence Explorer</button><button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="opportunities">Opportunity hypotheses →</button>',
    })}

    <div class="callout info mb-16">
      <div class="callout-title">How support is counted ${ctChip('method')}</div>
      <p>${esc(p.support_method.summary || '')}</p>
      <p class="hint">Default unit: ${esc(p.support_method.default_unit || '')} · Confirmed unit: ${esc(p.support_method.confirmed_unit || '')} · Never counted as independent: ${esc(p.support_method.never_counts_as_independent || '')}</p>
    </div>

    <h2 class="card-title mb-8">Settlement outcomes in the corpus</h2>
    <p class="lede mb-16">Each evidence item is placed in at most one timing category. A category with no evidence is shown as an evidence gap — not as proof that the outcome does not happen. Click an example to open it.</p>
    <div class="outcome-grid">${outcomes}</div>

    <h2 class="card-title mt-24 mb-8">Behavioural theme patterns</h2>
    <p class="lede mb-16">Ranked by distinct support units. Open a card for verbatim quotes, stated reasons, workarounds, counter-examples, timing mix, methods mentioned and open questions. Quotes are direct evidence; interpretations are rule-based synthesis.</p>
    ${themeCards || `<div class="card">${stateBlock('No theme patterns yet', 'Ingest public evidence to discover themes.')}</div>`}

    <div class="grid cols-2 section-gap">
      <section class="card card-pad" aria-labelledby="pat-contra">
        <div class="card-head"><div><h2 class="card-title" id="pat-contra">Contradictions &amp; nuance</h2><p class="card-sub">Where the corpus pushes back on a simple story. These are not averaged away.</p></div></div>
        <div class="stack-sm">${contradictions || '<p class="hint">No contradictions recorded.</p>'}</div>
      </section>
      <section class="card card-pad" aria-labelledby="pat-caveats">
        <div class="card-head"><div><h2 class="card-title" id="pat-caveats">Read before citing any pattern</h2><p class="card-sub">Patterns are leads for research and testing.</p></div></div>
        <ul class="rt-list">${(p.caveats || []).map((c) => `<li>${esc(c)}</li>`).join('')}</ul>
        <p class="hint mt-8">${esc(landscape.note || '')}</p>
      </section>
    </div>

    <h2 class="card-title mt-24 mb-8">Ecosystem &amp; method landscape</h2>
    <p class="lede mb-16">Not just Splitwise: apps, payment rails and instruments, coordination channels, and manual or turn-taking methods mentioned across the corpus. Click an evidence chip to inspect the item.</p>
    <div class="landscape-grid">${methodGroups || '<p class="hint">No methods recorded yet.</p>'}</div>

    <div class="grid cols-3 section-gap">
      ${miniTable('Relationship segments', ['Segment', 'Items', 'Share'], segmentRows)}
      ${miniTable('Evidence types', ['Type', 'Items', 'Share'], typeRows)}
      ${miniTable('Role of the speaker', ['Role', 'Items'], roleRows)}
    </div>`;
}

/* --------------------------------------------------------------------------
   13. Mode 4 — Opportunity analysis
   -------------------------------------------------------------------------- */
const SCORE_DIMS = ['support', 'impact', 'relevance', 'evidence_quality', 'influenceability'];
const SCORE_SHORT = { support: 'Support', impact: 'Impact', relevance: 'Relevance to 7-day goal', evidence_quality: 'Evidence quality', influenceability: 'Influenceability' };

function opportunityCard(op) {
  const sup = op.evidence_support || {};
  const details = op.score_details || {};
  const scoreItems = SCORE_DIMS.map((dim) => {
    const detail = details[dim] || { score: (op.scores || {})[dim], rationale: '', source: '' };
    const computed = /^computed/i.test(String(detail.source || ''));
    const score = Math.max(0, Math.min(5, num(detail.score)));
    const dots = Array.from({ length: 5 }, (_, i) => `<span class="dot${i < score ? ' on' : ''}${computed ? '' : ' analyst'}"></span>`).join('');
    return `<div class="score-item${computed ? '' : ' analyst'}">
      <div class="sc-head"><span>${esc(SCORE_SHORT[dim])}</span><span class="sc-num">${esc(score)}</span></div>
      <div class="score-dots" aria-hidden="true">${dots}</div>
      <div class="sc-rat">${esc(detail.rationale || '')}</div>
      <div class="sc-origin">${computed ? 'Computed from corpus' : 'Analyst judgement'}</div>
    </div>`;
  }).join('');
  const confDots = Array.from({ length: 5 }, (_, i) => `<span class="dot${i < num(op.confidence) ? ' on' : ''}"></span>`).join('');
  const counters = (sup.counter_examples_or_nuance || []).slice(0, 3).map((c) => `<li class="quote-item">“${esc(truncate(c.excerpt, 240))}”<div class="q-src"><button type="button" class="id-chip" data-action="open-evidence" data-id="${esc(c.evidence_id)}">${esc(c.evidence_id)}</button>${c.timing_category ? timingChip(c.timing_category) : ''}</div><p class="basis-note">${esc(c.why || '')}</p></li>`).join('');
  const check = op.constraint_check || {};
  return `<details class="opp"${op.rank === 1 ? ' open' : ''}>
    <summary class="opp-summary">
      <span class="opp-rank">${esc(op.rank)}</span>
      <span class="opp-head-main">
        <span class="opp-title">${esc(op.title)}</span>
        <span class="opp-meta"><span class="chip tone-slate">${esc(op.theme_label)}</span>${strengthChip(sup.evidence_strength)}<span>${esc(sup.support_units)} support units</span><span>·</span><span>${esc(sup.first_hand_units)} first-hand</span><span>·</span><span>${esc(sup.source_count)} sources</span></span>
      </span>
      <span class="opp-score">
        <span class="score-dots" title="Confidence ${esc(op.confidence)}/5" aria-label="Confidence ${esc(op.confidence)} of 5">${confDots}</span>
        <span class="opp-index-box"><span class="idx">${num(op.weighted_index).toFixed(0)}</span><span class="lbl">weighted index</span></span>
      </span>
    </summary>
    <div class="opp-body">
      <div class="opp-block hyp">
        <h4>Hypothesis to test ${ctChip('unvalidated_hypothesis')}</h4>
        <p>${esc(op.hypothesis || '')}</p>
        <p class="hint mt-8">Proposed mechanism: ${esc(op.mechanism || 'not stated')}</p>
      </div>
      <div class="opp-block">
        <h4>Scores &amp; prioritisation index <span class="hint">green dots = computed from the corpus · dashed amber = analyst judgement (hypothesis, not a finding)</span></h4>
        <div class="score-grid">${scoreItems}</div>
        <p class="hint mt-8">Confidence ${esc(op.confidence)}/5: ${esc((details.confidence && details.confidence.rationale) || '')}. Weighted index ${num(op.weighted_index).toFixed(1)} = ${esc(op.weighted_index_formula || '20 × Σ(weight × score)')}. ${esc((details.weighted_index && details.weighted_index.rationale) || '')}</p>
      </div>
      <div class="opp-cols">
        <div class="stack-sm">
          <div class="opp-block">
            <h4>What would need to be true ${ctChip('unvalidated_hypothesis')}</h4>
            <ul class="assumption-list">${(op.what_would_need_to_be_true || []).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
          </div>
          <div class="opp-block">
            <h4>Suggested experiment ${ctChip('unvalidated_hypothesis')}</h4>
            <p>${esc(op.suggested_experiment || '')}</p>
          </div>
          <div class="opp-block">
            <h4>Open research questions</h4>
            <ul class="rt-list">${(op.research_questions || []).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
          </div>
          <div class="opp-block">
            <h4>Caveats</h4>
            <ul class="rt-list">${(op.caveats || []).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
          </div>
        </div>
        <div class="stack-sm">
          <div class="opp-block">
            <h4>Constraint check</h4>
            <div class="callout ${check.within_constraints ? 'info' : 'danger'}">
              <div class="callout-title">${check.within_constraints ? 'Within project constraints' : 'Flagged for constraint review'}</div>
              <p>${esc(check.note || '')}</p>
            </div>
            <p class="hint mt-8">Prohibited directions checked: ${(check.prohibited_directions || []).map(esc).join(' · ')}</p>
          </div>
          <div class="opp-block">
            <h4>Supporting evidence ${ctChip('direct_evidence')}</h4>
            <div class="row mb-8"><span class="chip tone-slate">${esc(sup.support_units)} support units</span><span class="chip chip-plain">${esc(sup.evidence_items)} items</span><span class="chip chip-plain">${esc(sup.first_hand_units)} first-hand units</span><span class="chip chip-plain">${esc(sup.source_count)} sources</span></div>
            <p class="hint mb-8">Evidence IDs (click to open):</p>
            <div class="kv-chips">${evIdChips(op.evidence_ids, 14)}</div>
            <p class="hint mt-12 mb-8">Sources (links open the public page):</p>
            <div class="kv-chips">${sourceChips(sup.sources, 16)}</div>
            <div class="mt-12"><button type="button" class="link-btn" data-action="filter-evidence" data-theme="${esc(op.theme)}">Open the ${esc(sup.evidence_items)} supporting items in the Evidence Explorer →</button></div>
          </div>
          ${counters ? `<div class="opp-block"><h4>Counter-examples &amp; nuance</h4><ul class="quote-list">${counters}</ul></div>` : ''}
        </div>
      </div>
    </div>
  </details>`;
}

async function renderOpportunities(token) {
  const o = await ensureOpportunities();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const opps = o.opportunities || [];
  const weights = o.weights || {};
  const weightLabels = o.weight_labels || {};
  const rubric = o.scoring_rubric || {};
  const rubricRows = SCORE_DIMS.map((dim) => `<tr>
      <td class="strong">${esc(weightLabels[dim] || SHORT_OR(dim))}</td>
      <td class="num">${esc(Math.round(num(weights[dim]) * 100))}%</td>
      <td>${esc(rubric[dim] || '')}</td>
    </tr>`).join('') + `<tr><td class="strong">Confidence</td><td class="num">—</td><td>${esc(rubric.confidence || '')}</td></tr>`;
  view.innerHTML = `
    ${pageHead({
      mode: 'Mode 4 · Opportunity analysis',
      title: 'Opportunity hypotheses to test',
      lede: 'Each card turns a theme pattern into a testable hypothesis about how more shared expenses could be fully settled within seven days — scored on support, evidence quality and analyst judgement, checked against the fixed constraints, and paired with an experiment.',
      actions: '<button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="patterns">← Back to patterns</button><button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="report">Read Section 7 of the report</button>',
    })}
    <div class="callout warn mb-16">
      <div class="callout-title">These are hypotheses, not feature recommendations ${ctChip('unvalidated_hypothesis')}</div>
      <p>${esc(o.disclaimer || '')}</p>
      <p class="hint">${esc((o.formula && o.formula.index) || '20 × Σ(weight × score)')} · scores 1–5 · weights sum to 1 · index range 20–100. Computed dimensions use the corpus; analyst dimensions are explicitly labelled as judgement.</p>
    </div>

    <h2 class="card-title mb-8">Prioritised hypotheses (${esc(opps.length)})</h2>
    <p class="lede mb-16">Ordered by weighted index. The first card is open; expand any other card for assumptions, constraint checks, experiment design, supporting evidence and counter-examples.</p>
    ${opps.map(opportunityCard).join('') || `<div class="card">${stateBlock('No opportunities yet', 'Opportunities are generated from theme patterns once evidence is loaded.')}</div>`}

    <div class="grid cols-2 section-gap">
      <section class="card card-pad" aria-labelledby="opp-rubric">
        <div class="card-head"><div><h2 class="card-title" id="opp-rubric">Scoring rubric &amp; weights</h2><p class="card-sub">${esc(rubric.scale || 'Each dimension is scored 1 (low) to 5 (high).')} ${esc(rubric.weighted_index || '')}</p></div></div>
        <div class="table-wrap"><table class="data"><thead><tr><th>Dimension</th><th class="num">Weight</th><th>How it is scored</th></tr></thead><tbody>${rubricRows}</tbody></table></div>
        <p class="hint mt-12">The weighted index is a transparent prioritisation aid. It is not a market size, forecast or causal estimate. Change the weights only by editing <code>engine/config.py</code> and re-running the app.</p>
      </section>
      <section class="card card-pad" aria-labelledby="opp-constraints">
        <div class="card-head"><div><h2 class="card-title" id="opp-constraints">Constraints applied to every hypothesis</h2><p class="card-sub">Directions that are out of bounds for any experiment under this objective.</p></div></div>
        <ul class="constraint-list">${(o.constraints || []).map((c) => `<li><span class="ico" aria-hidden="true">✕</span><span>${esc(c)}</span></li>`).join('')}</ul>
        <div class="callout info mt-16">
          <div class="callout-title">Why so many cards mention “status clarity”</div>
          <p>Under the fixed constraints, a product can change what users see, record and understand — not how payment rails work, not whether people are nudged, and not whether they are paid. Hypotheses that would need a reminder, reward or rail change are therefore flagged or excluded.</p>
        </div>
      </section>
    </div>`;
}
function SHORT_OR(dim) {
  return SCORE_SHORT[dim] || String(dim || '').replace(/_/g, ' ');
}

/* --------------------------------------------------------------------------
   13b. Mode 6 — AI quality evaluation
   -------------------------------------------------------------------------- */
function qualityMetricCard(label, m, note) {
  const metric = m || { pct: 0, correct: 0, n: 0 };
  const ci = metric.ci95 && metric.ci95.low_pct != null
    ? ` 95% Wilson CI ${num(metric.ci95.low_pct).toFixed(1)}% to ${num(metric.ci95.high_pct).toFixed(1)}%.`
    : '';
  return `<div class="q-metric">
    <div class="qm-label">${esc(label)}</div>
    <div class="qm-num">${pct(metric.pct, 1)}</div>
    <div class="qm-frac">${esc(metric.correct)} of ${esc(metric.n)} examples match</div>
    <div class="qm-note">${esc(note)}${esc(ci)}</div>
  </div>`;
}
function qualityRunMeta(cur) {
  const bench = cur.benchmark || {};
  return [
    `<strong>Run #${esc(cur.evaluation_id ?? '—')}</strong>`,
    esc(bench.is_bundled_benchmark ? 'Bundled benchmark' : 'Custom labelled set'),
    esc(fmtDate(cur.saved_at || cur.evaluated_at) || 'time not recorded'),
    esc(engineModeLabel(cur.engine_mode)),
    cur.use_llm ? `LLM refinement on (${esc(cur.llm_predicted_items || 0)} item(s) predicted with LLM)` : 'LLM refinement off',
  ].join(' · ');
}
function confusionMatrixHtml(cm) {
  if (!cm || !cm.labels) return '';
  const labels = cm.labels;
  const names = cm.label_names || {};
  const head = labels.map((k) => `<th class="center" title="${esc(timingInfo(k).label)}">${esc(names[k] || timingInfo(k).short || k)}</th>`).join('');
  const body = labels.map((g) => {
    const row = (cm.rows_gold || {})[g] || {};
    const cells = labels.map((p) => {
      const v = num(row[p]);
      const cls = p === g ? 'diag' : (v > 0 ? 'offdiag' : 'zero');
      return `<td class="num center ${cls}">${v}</td>`;
    }).join('');
    return `<tr><th scope="row">${esc(timingInfo(g).short || g)}</th>${cells}<td class="num strong">${num((cm.row_totals || {})[g])}</td></tr>`;
  }).join('');
  const total = labels.reduce((acc, k) => acc + num((cm.row_totals || {})[k]), 0);
  const foot = labels.map((p) => `<td class="num">${num((cm.col_totals || {})[p])}</td>`).join('');
  return `<div class="table-wrap"><table class="data">
      <thead><tr><th>Human label ↓ / Engine →</th>${head}<th class="num">Total</th></tr></thead>
      <tbody>${body}</tbody>
      <tfoot><tr><th scope="row">Predicted total</th>${foot}<td class="num strong">${total}</td></tr></tfoot>
    </table></div>
    <p class="hint mt-8">${esc(cm.note || 'Rows are human labels; columns are engine predictions.')} Green diagonal cells are agreements; non-zero red cells are timing disagreements.</p>`;
}
function themeMetricsHtml(tm) {
  if (!tm) return '';
  const micro = tm.micro || {};
  const show = (v) => (v == null ? '—' : pct(v, 1));
  const rows = (tm.per_theme || []).map((r) => `<tr>
      <td>${esc(r.label || themeInfo(r.theme).label)}</td>
      <td class="num">${num(r.gold)}</td>
      <td class="num">${num(r.predicted)}</td>
      <td class="num">${num(r.tp)}</td>
      <td class="num">${num(r.fp)}</td>
      <td class="num">${num(r.fn)}</td>
      <td class="num">${r.precision_pct == null ? '—' : pct(r.precision_pct, 0)}</td>
      <td class="num">${r.recall_pct == null ? '—' : pct(r.recall_pct, 0)}</td>
    </tr>`).join('');
  return `<div class="row">
      <span class="chip tone-teal">Micro precision ${show(micro.precision_pct)}</span>
      <span class="chip tone-teal">Micro recall ${show(micro.recall_pct)}</span>
      <span class="chip tone-teal">Micro F1 ${show(micro.f1_pct)}</span>
      <span class="chip chip-plain">Macro Jaccard ${pct(tm.macro_jaccard_pct, 1)}</span>
      <span class="chip chip-plain">Exact theme sets ${num(tm.exact_set_matches)}</span>
    </div>
    <div class="table-wrap mt-12"><table class="data">
      <thead><tr><th>Theme</th><th class="num">Gold</th><th class="num">Predicted</th><th class="num">TP</th><th class="num">FP</th><th class="num">FN</th><th class="num">Precision</th><th class="num">Recall</th></tr></thead>
      <tbody>${rows || '<tr><td colspan="8" class="muted">No theme labels or predictions in this run.</td></tr>'}</tbody>
    </table></div>
    <p class="hint mt-8">${esc(micro.note || '')}</p>`;
}
function breakdownTableHtml(groups) {
  const rows = (groups || []).map((g) => {
    const o = g.outcomes || {};
    return `<tr>
      <td class="strong">${esc(g.label || g.key)}</td>
      <td class="num">${num(g.n)}</td>
      <td class="num">${pct(g.timing && g.timing.pct, 0)}</td>
      <td class="num">${pct(g.evidence_type && g.evidence_type.pct, 0)}</td>
      <td class="num">${pct(g.themes_exact && g.themes_exact.pct, 0)}</td>
      <td class="num">${num(o.agreement)} / ${num(o.partial)} / ${num(o.disagreement)} / ${num(o.error)}</td>
    </tr>`;
  }).join('');
  if (!rows) return '<p class="hint">No examples in this run.</p>';
  return `<div class="table-wrap"><table class="data">
      <thead><tr><th>Group</th><th class="num">n</th><th class="num">Timing</th><th class="num">Evidence type</th><th class="num">Exact themes</th><th class="num">Agree / Partial / Disagree / Error</th></tr></thead>
      <tbody>${rows}</tbody>
    </table></div>`;
}
function qualitySummaryHtml(cur, d) {
  const m = cur.metrics || {};
  const oc = m.outcome_counts || {};
  const op = m.outcome_pct || {};
  const idsBy = {
    agreement: cur.agreements || [],
    partial: cur.partials || [],
    disagreement: cur.disagreements || [],
    error: (cur.errors || []).map((e) => e.id),
  };
  const tiles = OUTCOME_ORDER.map((key) => {
    const meta = OUTCOME_META[key];
    const ids = idsBy[key] || [];
    const shown = ids.slice(0, 16).map((id) => `<span class="chip chip-plain">${esc(id)}</span>`).join('')
      + (ids.length > 16 ? `<span class="chip chip-plain">+${ids.length - 16}</span>` : '');
    return `<div class="outcome-tile tone-${meta.tone}">
        <div class="ot-top"><span class="ot-name">${esc(meta.label)}</span><span class="ot-num">${num(oc[key])}</span></div>
        <div class="ot-desc">${esc(meta.desc)} ${pct(op[key], 0)} of examples.</div>
        <div class="ot-ids">${shown || '<span class="hint">none</span>'}</div>
      </div>`;
  }).join('');

  const quoteNote = (m.wrong_but_quote_is_in_text || {});
  const bench = cur.benchmark || {};
  const caveats = (cur.caveats || []).map((c) => `<li>${esc(c)}</li>`).join('');
  const labelNotes = (bench.label_notes || []).map((c) => `<li>${esc(c)}</li>`).join('');
  const history = (d.history || []).map((h) => {
    const all = h.all_three_fields_exact || {};
    return `<div class="history-row">
        <div class="history-main">
          <strong>#${esc(h.evaluation_id)}</strong>
          ${h.is_bundled_benchmark ? '<span class="chip tone-teal">Bundled benchmark</span>' : '<span class="chip tone-violet">Custom set</span>'}
          ${h.evaluation_id === cur.evaluation_id ? '<span class="chip chip-plain">Displayed</span>' : ''}
          <span>${esc(engineModeLabel(h.engine_mode))}${h.use_llm ? ' + LLM refinement' : ''}</span>
        </div>
        <div class="history-nums">${esc(fmtDate(h.evaluated_at))} · all three ${num(all.correct)}/${num(all.n)} · timing ${pct((h.timing_accuracy || {}).pct, 1)} · evidence ${pct((h.evidence_type_accuracy || {}).pct, 1)}</div>
      </div>`;
  }).join('');

  return `
    <div class="q-metrics">
      ${qualityMetricCard('Timing category', m.timing_accuracy, 'Did the engine place the excerpt on the same side of seven days as the human label?')}
      ${qualityMetricCard('Evidence type', m.evidence_type_accuracy, 'Did the engine assign the same evidence type (first-hand, advice, opinion…)?')}
      ${qualityMetricCard('Exact theme set', m.themes_exact_set_accuracy, 'Did the engine predict exactly the same set of behavioural themes, including none?')}
      ${qualityMetricCard('All three fields exact', m.all_three_fields_exact, 'Full agreement: timing, evidence type and theme set all match.')}
    </div>
    <p class="hint mb-12">Per-field percentages are independent; the “all three fields exact” figure equals the <strong>Agreement</strong> count. An example with any mismatch is scored once, using the order <strong>error → disagreement → partial → agreement</strong>. Wilson intervals are reported because the sample is small.</p>

    <h2 class="card-title mb-8">Outcome breakdown</h2>
    <div class="outcome-tiles mb-16">${tiles}</div>

    <div class="grid cols-2 mb-16">
      <section class="card card-pad" aria-labelledby="q-confusion">
        <div class="card-head"><div><h2 class="card-title" id="q-confusion">Settlement-timing confusion matrix</h2><p class="card-sub">Where timing labels and engine predictions land. Only 5 categories, so the whole matrix fits here.</p></div></div>
        ${confusionMatrixHtml(cur.timing_confusion_matrix)}
        <p class="hint mt-8">${esc(quoteNote.note || '')} Count in this run: <strong>${num(quoteNote.count)}</strong>.</p>
      </section>
      <section class="card card-pad" aria-labelledby="q-themes">
        <div class="card-head"><div><h2 class="card-title" id="q-themes">Theme-level precision &amp; recall</h2><p class="card-sub">Themes are multi-label, so each (example, theme) pair is scored separately (micro), alongside per-theme counts.</p></div></div>
        ${themeMetricsHtml(cur.theme_metrics)}
      </section>
    </div>

    <div class="grid cols-2 mb-16">
      <section class="card card-pad" aria-labelledby="q-difficulty">
        <div class="card-head"><div><h2 class="card-title" id="q-difficulty">By difficulty</h2><p class="card-sub">Clear items test basic cues; ambiguous and adversarial items test the boundaries and decoys.</p></div></div>
        ${breakdownTableHtml(cur.by_difficulty)}
      </section>
      <section class="card card-pad" aria-labelledby="q-etype">
        <div class="card-head"><div><h2 class="card-title" id="q-etype">By human evidence type</h2><p class="card-sub">Grouped by the gold standard evidence type, not the engine prediction.</p></div></div>
        ${breakdownTableHtml(cur.by_evidence_type)}
      </section>
    </div>

    <div class="grid cols-2 mb-16">
      <section class="card card-pad" aria-labelledby="q-caveats">
        <div class="card-head"><div><h2 class="card-title" id="q-caveats">Caveats you must read with these numbers</h2><p class="card-sub">What this evaluation does and does not establish.</p></div></div>
        <ul class="rt-list">${caveats || '<li>No caveats were recorded with this run.</li>'}</ul>
      </section>
      <section class="card card-pad" aria-labelledby="q-benchinfo">
        <div class="card-head"><div><h2 class="card-title" id="q-benchinfo">${esc(bench.title || 'Labelled set')}${bench.version ? ` · v${esc(bench.version)}` : ''}</h2><p class="card-sub">${esc(bench.description || '')}</p></div></div>
        <dl class="kv">
          ${kv('Label source', esc(cur.label_source || '—'))}
          ${kv('Labeler', esc(cur.labeler || '—'))}
          ${kv('Engine mode', esc(engineModeLabel(cur.engine_mode)) + (cur.use_llm ? ' (LLM refinement requested)' : ''))}
          ${kv('Examples', `${num(m.n_examples)} evaluated · ${num(oc.agreement)} exact agreement`)}
        </dl>
        ${bench.timing_definition ? `<p class="hint mt-12"><strong>Timing definition used for labels:</strong> ${esc(bench.timing_definition)}</p>` : ''}
        ${labelNotes ? `<ul class="rt-list mt-12">${labelNotes}</ul>` : ''}
      </section>
    </div>

    <section class="card card-pad" aria-labelledby="q-history">
      <div class="card-head"><div><h2 class="card-title" id="q-history">Saved evaluation runs (${(d.history || []).length})</h2><p class="card-sub">Custom labelled sets never replace the bundled benchmark score shown in Section 8 of the report.</p></div></div>
      <div class="history-list">${history || '<p class="hint">No evaluation runs have been saved yet.</p>'}</div>
    </section>`;
}

function themeListHtml(themes, quotes) {
  const list = themes || [];
  if (!list.length) return '<span class="muted">None</span>';
  return list.map((t) => {
    const q = quotes && Array.isArray(quotes[t]) ? quotes[t] : [];
    const tip = q.length ? ` title="Engine quote(s): ${esc(q.slice(0, 3).join(' | '))}"` : '';
    return `<span class="chip chip-plain chip-wrap"${tip}>${esc(themeInfo(t).label)}</span>`;
  }).join('');
}
function recordCard(rec, open) {
  const gold = rec.gold || {};
  const eng = rec.engine || null;
  const outcome = rec.outcome || 'error';
  const issues = rec.issues || [];
  const fp = rec.false_positive_themes || [];
  const missed = rec.missed_themes || [];
  const issueLabels = { timing_category: 'Timing differs', evidence_type: 'Evidence type differs', themes: 'Theme set differs' };
  const src = rec.source || {};
  const diffLines = [];
  if (!rec.timing_match) diffLines.push({ field: 'Timing', gold: timingChip(gold.timing_category), eng: eng ? timingChip(eng.timing_category) : '<span class="muted">no prediction</span>' });
  if (!rec.evidence_type_match) diffLines.push({ field: 'Evidence type', gold: `<span class="chip tone-slate">${esc(etypeInfo(gold.evidence_type).label)}</span>`, eng: eng ? `<span class="chip tone-slate">${esc(etypeInfo(eng.evidence_type).label)}</span>` : '<span class="muted">no prediction</span>' });
  if (!rec.themes_match) diffLines.push({ field: 'Themes', gold: themeListHtml(gold.themes), eng: eng ? themeListHtml(eng.themes, eng.theme_evidence) : '<span class="muted">no prediction</span>' });

  const goldPanel = `<div class="rec-panel gold">
      <h4>Human label · gold ${ctChip('method')}</h4>
      <div class="rline"><span class="k">Timing</span>${timingChip(gold.timing_category)}<span>${esc(timingInfo(gold.timing_category).label)}</span></div>
      <div class="rline"><span class="k">Evidence type</span><span class="chip tone-slate">${esc(etypeInfo(gold.evidence_type).label)}</span></div>
      <div class="rline"><span class="k">Themes</span><span class="row">${themeListHtml(gold.themes)}</span></div>
      ${gold.timing_rationale ? `<p class="rec-rationale"><strong>Timing rationale:</strong> ${esc(gold.timing_rationale)}</p>` : ''}
      ${gold.evidence_type_rationale ? `<p class="rec-rationale"><strong>Evidence-type rationale:</strong> ${esc(gold.evidence_type_rationale)}</p>` : ''}
      ${gold.theme_rationale ? `<p class="rec-rationale"><strong>Theme rationale:</strong> ${esc(gold.theme_rationale)}</p>` : ''}
      ${gold.notes ? `<p class="rec-rationale"><strong>Labeler notes:</strong> ${esc(gold.notes)}</p>` : ''}
    </div>`;
  const enginePanel = eng ? `<div class="rec-panel engine">
      <h4>Engine output ${ctChip('ai_interpretation')}</h4>
      <div class="rline"><span class="k">Timing</span>${timingChip(eng.timing_category)}<span class="hint">basis: ${esc(basisLabel(eng.timing_basis))}${eng.timing_evidence ? ` · span: “${esc(eng.timing_evidence)}”` : ''}</span></div>
      <div class="rline"><span class="k">Evidence type</span><span class="chip tone-slate">${esc(etypeInfo(eng.evidence_type).label)}</span><span class="hint">basis: ${esc(eng.evidence_type_basis || '—')}</span></div>
      <div class="rline"><span class="k">Themes</span><span class="row">${themeListHtml(eng.themes, eng.theme_evidence)}</span></div>
      ${eng.ai_summary ? `<p class="rec-rationale"><strong>Rule summary:</strong> ${esc(eng.ai_summary)}</p>` : ''}
    </div>` : `<div class="rec-panel engine"><h4>Engine output ${ctChip('ai_interpretation')}</h4>${errorBox('The engine raised an error', rec.error || 'No prediction was produced.')}</div>`;

  return `<details class="rec" data-rec="${esc(rec.id)}"${open ? ' open' : ''}>
    <summary class="rec-summary">
      ${outcomeChip(outcome)}
      <span class="rec-id">${esc(rec.id)}</span>
      <span class="chip chip-plain">${esc(rec.difficulty || 'clear')}</span>
      <span class="rec-preview-wrap">
        <span class="rec-text-preview">${esc(truncate(rec.text, 150))}</span>
        <span class="hint">${eng ? `Engine: ${esc(timingInfo(eng.timing_category).short)} · ${esc(etypeInfo(eng.evidence_type).label)} · ${(eng.themes || []).length} theme(s)` : 'Engine error — no prediction'}</span>
      </span>
      <span class="rec-chev" aria-hidden="true">&#9662;</span>
    </summary>
    <div class="rec-body">
      ${src.platform || src.title || src.url ? `<div class="hint">Source: ${esc([src.platform, src.title].filter(Boolean).join(' · ') || 'not recorded')} ${src.url ? `· ${extLink(src.url, truncate(displayUrl(src.url), 50))}` : ''} ${src.source_type ? `· ${esc(sourceTypeInfo(src.source_type).label)}` : ''}</div>` : ''}
      <div class="rec-excerpt">${esc(rec.text)}</div>
      ${diffLines.length ? `<div class="diff-list">${diffLines.map((d) => `<div class="diff-line"><span class="strong">${esc(d.field)}</span><span class="muted">gold</span>${d.gold}<span aria-hidden="true">vs</span><span class="muted">engine</span>${d.eng}</div>`).join('')}</div>` : ''}
      <div class="rec-cols">${goldPanel}${enginePanel}</div>
      ${(issues.length || fp.length || missed.length || rec.error) ? `<div class="rec-issues">
        <span class="strong">Issues</span>
        ${issues.map((i) => `<span class="chip tone-amber">${esc(issueLabels[i] || i)}</span>`).join('')}
        ${fp.length ? `<span class="chip tone-red">False-positive themes: ${fp.map((t) => esc(themeInfo(t).label)).join(', ')}</span>` : ''}
        ${missed.length ? `<span class="chip tone-amber">Missed themes: ${missed.map((t) => esc(themeInfo(t).label)).join(', ')}</span>` : ''}
        ${rec.error ? `<span class="chip tone-red">Error: ${esc(rec.error)}</span>` : ''}
      </div>` : ''}
    </div>
  </details>`;
}
function displayedEvaluation(d) {
  const latest = (d && d.evaluation) || null;
  const bundled = (d && d.latest_bundled_benchmark) || null;
  if (state.qualityOverride === 'benchmark' && bundled) return bundled;
  return latest || bundled;
}
function qualityExamplesHtml(cur) {
  const records = cur.records || [];
  const filter = state.qualityFilter || 'all';
  const counts = { all: records.length };
  OUTCOME_ORDER.forEach((k) => { counts[k] = records.filter((r) => r.outcome === k).length; });
  const pills = [['all', 'All examples']].concat(OUTCOME_ORDER.map((k) => [k, OUTCOME_META[k].label])).map(([key, label]) => `<button type="button" class="pill-btn${filter === key ? ' active' : ''}" data-action="quality-filter" data-filter="${key}" aria-pressed="${filter === key}">${esc(label)}<span class="cnt">${num(counts[key])}</span></button>`).join('');
  const shown = filter === 'all' ? records : records.filter((r) => r.outcome === filter);
  const cards = shown.map((r) => recordCard(r, state.qualityOpen === r.id)).join('');
  return `<div class="filter-pills" role="group" aria-label="Filter examples by outcome">${pills}</div>
    <p class="hint mb-12">Showing ${shown.length} of ${records.length} example(s). Open any row to compare the human label with the engine output and its quoted evidence.</p>
    <div class="rec-list">${cards || stateBlock('No examples in this category', 'Choose another filter to see the labelled examples.')}</div>`;
}
function refreshQualityExamples() {
  const box = $('#q-examples');
  if (!box || !state.evalData) return;
  const cur = displayedEvaluation(state.evalData);
  if (cur) box.innerHTML = qualityExamplesHtml(cur);
}
function qualityCorrectionsHtml(cur) {
  const corrected = cur.corrected_examples || [];
  const records = cur.records || [];
  const triggered = cur.instruction_trigger_counts || {};
  const issueLabels = { timing_category: 'Timing differs', evidence_type: 'Evidence type differs', themes: 'Theme set differs' };
  const cards = corrected.map((c) => {
    const eng = c.engine || {};
    const gold = c.gold || {};
    const ww = c.what_went_wrong || {};
    const src = c.source || {};
    return `<article class="rt-card">
      <div class="row">${outcomeChip(c.outcome)}<span class="rec-id">${esc(c.id)}</span><span class="chip chip-plain">${esc(c.difficulty || 'clear')}</span><span class="hint">${esc([src.platform, src.title].filter(Boolean).join(' · ') || '')}</span></div>
      <div class="rec-excerpt mt-12">${esc(c.text)}</div>
      <div class="rec-cols mt-12">
        <div class="rec-panel engine">
          <h4>What the engine said ${ctChip('ai_interpretation')}</h4>
          <div class="rline"><span class="k">Timing</span>${timingChip(eng.timing_category)}<span class="hint">basis: ${esc(basisLabel(eng.timing_basis))}${eng.timing_evidence ? ` · span: “${esc(eng.timing_evidence)}”` : ''}</span></div>
          <div class="rline"><span class="k">Evidence type</span><span class="chip tone-slate">${esc(etypeInfo(eng.evidence_type).label)}</span><span class="hint">basis: ${esc(eng.evidence_type_basis || '—')}</span></div>
          <div class="rline"><span class="k">Themes</span><span class="row">${themeListHtml(eng.themes, eng.theme_evidence)}</span></div>
        </div>
        <div class="rec-panel gold">
          <h4>Corrected human label ${ctChip('method')}</h4>
          <div class="rline"><span class="k">Timing</span>${timingChip(gold.timing_category)}<span>${esc(timingInfo(gold.timing_category).label)}</span></div>
          <div class="rline"><span class="k">Evidence type</span><span class="chip tone-slate">${esc(etypeInfo(gold.evidence_type).label)}</span></div>
          <div class="rline"><span class="k">Themes</span><span class="row">${themeListHtml(gold.themes)}</span></div>
          ${gold.timing_rationale ? `<p class="rec-rationale">${esc(gold.timing_rationale)}</p>` : ''}
        </div>
      </div>
      <div class="rec-issues mt-12">
        <span class="strong">What went wrong</span>
        ${(ww.issues || []).map((i) => `<span class="chip tone-amber">${esc(issueLabels[i] || i)}</span>`).join('') || '<span class="hint">see corrected label</span>'}
        ${(ww.false_positive_themes || []).length ? `<span class="chip tone-red">False positives: ${(ww.false_positive_themes || []).map((t) => esc(themeInfo(t).label)).join(', ')}</span>` : ''}
        ${(ww.missed_themes || []).length ? `<span class="chip tone-amber">Missed: ${(ww.missed_themes || []).map((t) => esc(themeInfo(t).label)).join(', ')}</span>` : ''}
      </div>
      ${c.suggested_instruction ? `<div class="callout info mt-12"><div class="callout-title">Suggested instruction</div><p>${esc(c.suggested_instruction)}</p></div>` : ''}
      <p class="hint mt-8">${esc((c.correction && c.correction.note) || '')}</p>
    </article>`;
  }).join('');

  const adversarial = records.filter((r) => r.difficulty === 'adversarial');
  const regression = adversarial.filter((r) => r.outcome === 'agreement');
  const regressionList = regression.map((r) => recordCard(r, false)).join('');
  const instrRows = (cur.instruction_improvements || []).map((it) => `<tr>
      <td class="strong nowrap">${esc(it.id)}</td>
      <td>${esc(it.rule)}<div class="hint mt-8">${esc(it.reason || '')}</div></td>
      <td>${(it.benchmark_examples || []).map((x) => `<span class="chip chip-plain">${esc(x)}</span>`).join(' ') || '<span class="muted">general rule</span>'}</td>
      <td>${it.triggered ? '<span class="chip tone-amber">Triggered in this run</span>' : '<span class="chip tone-green">Not triggered</span>'}<div class="hint mt-8">${esc(it.status || '')}</div></td>
    </tr>`).join('');

  return `
    <div class="callout info mb-16">
      <div class="callout-title">Corrected examples &amp; instruction improvements</div>
      <p>${esc(cur.corrected_examples_note || '')}</p>
    </div>
    ${corrected.length ? `<h2 class="card-title mb-8">Corrected examples (${corrected.length})</h2>
      <div class="rt-cards mb-16">${cards}</div>` : ''}
    ${adversarial.length ? `<section class="card card-pad mb-16" aria-labelledby="q-regression">
      <div class="card-head"><div><h2 class="card-title" id="q-regression">Regression set: adversarial items (${regression.length} of ${adversarial.length} matched)</h2><p class="card-sub">${corrected.length ? 'Adversarial items the engine now labels correctly. They guard the rules that were hardest to get right.' : 'No corrections are outstanding in this run. These adversarial items are the regression set for the rules that were hardest to get right; a fresh unseen sample is still needed for an unbiased score.'}</p></div></div>
      <div class="rec-list">${regressionList || stateBlock('No adversarial item matched in this run', 'Check the Examples & errors tab to see which adversarial items still differ.')}</div>
    </section>` : ''}
    <section class="card card-pad" aria-labelledby="q-instructions">
      <div class="card-head"><div><h2 class="card-title" id="q-instructions">Instruction improvements (${(cur.instruction_improvements || []).length} rules)</h2><p class="card-sub">Prompt and rule guidance derived from mistakes. “Triggered” means at least one example in this run still fails on that field, so the rule stays active.</p></div></div>
      <div class="row mb-12">
        <span class="chip chip-plain">Timing issues <b>${num(triggered.timing_category)}</b></span>
        <span class="chip chip-plain">Evidence-type issues <b>${num(triggered.evidence_type)}</b></span>
        <span class="chip chip-plain">Theme issues <b>${num(triggered.themes)}</b></span>
        <span class="chip chip-plain">Engine errors <b>${num(triggered.engine_errors)}</b></span>
      </div>
      <div class="table-wrap"><table class="data">
        <thead><tr><th>ID</th><th>Rule and reason</th><th>Benchmark examples</th><th>Status in this run</th></tr></thead>
        <tbody>${instrRows || '<tr><td colspan="4" class="muted">No instruction rules were returned with this run.</td></tr>'}</tbody>
      </table></div>
    </section>`;
}

const CUSTOM_TEMPLATE = {
  examples: [
    {
      id: 'T01',
      text: 'I just ask everyone to send me their share on the spot before we leave the restaurant, and nobody minds.',
      source: { url: 'https://example.com/thread/1', platform: 'Example forum', title: 'Splitting dinner with friends', source_type: 'forum_thread' },
      gold: {
        timing_category: 'fast',
        evidence_type: 'first_hand_experience',
        themes: [],
        timing_rationale: 'Paid on the spot = 0 days.',
        evidence_type_rationale: 'The author describes their own practice.',
        theme_rationale: 'A neutral tactic; no problem is stated.',
        difficulty: 'clear',
      },
    },
    {
      id: 'T02',
      text: 'I hate asking my friends for money after I pay for dinner, so I usually wait until the end of the month to bring it up.',
      source: { url: 'https://example.com/thread/2', platform: 'Example forum', title: 'Asking friends to pay you back', source_type: 'forum_thread' },
      gold: {
        timing_category: 'periodic',
        evidence_type: 'first_hand_experience',
        themes: ['social_discomfort'],
        timing_rationale: 'Waiting until the end of the month is a deliberate recurring rhythm.',
        evidence_type_rationale: 'First-person account of the author’s own habit.',
        theme_rationale: '“I hate asking” states social discomfort about requesting repayment.',
        difficulty: 'clear',
      },
    },
  ],
};
function qualityCustomHtml(d) {
  const provider = (d && d.provider) || {};
  const timingKeys = (state.meta && state.meta.timing_categories || []).map((t) => t.key).join(', ');
  const themeKeys = (state.meta && state.meta.themes || []).map((t) => t.key).join(', ');
  const etypeKeys = (state.meta && state.meta.evidence_types || []).map((t) => t.key).join(', ');
  const llmNote = provider.configured
    ? `Use validated LLM refinement (${esc(provider.model || provider.provider || 'configured')})`
    : 'LLM refinement unavailable — no provider configured';
  return `<form id="form-custom" class="card card-pad mb-16" novalidate aria-labelledby="q-custom-title">
      <div class="card-head"><div><h2 class="card-title" id="q-custom-title">Evaluate your own labelled examples</h2><p class="card-sub">Paste a JSON array of up to 100 human-labelled excerpts, or load a file. The engine runs in an isolated in-memory copy, so your evidence corpus is never modified. Results are saved as a custom run and shown here; Section 8 of the report keeps using the bundled benchmark.</p></div></div>
      <div class="form-grid">
        <div class="field"><label for="custom-labeler">Labeler name <span class="opt">optional · stored with the run</span></label><input class="input" id="custom-labeler" type="text" maxlength="120" placeholder="e.g. Research team, round 1" autocomplete="off"></div>
        <div class="field"><span class="field-label"><span>Options</span></span><label class="checkbox"><input type="checkbox" id="custom-llm"${provider.configured ? '' : ' disabled'}><span>${llmNote}</span></label><span class="hint">Only used when a provider is configured; the deterministic analyzer always runs and LLM proposals are validated before use.</span></div>
      </div>
      <div class="field mt-12">
        <label for="custom-json">Examples JSON <span class="opt">array of examples, or an object with an “examples” array</span></label>
        <textarea class="textarea code-block" id="custom-json" rows="14" spellcheck="false" placeholder='[{"text": "…", "source": {"url": "https://…"}, "gold": {"timing_category": "unclear", "evidence_type": "opinion", "themes": []}}]'></textarea>
      </div>
      <div class="file-drop mt-8">
        <label for="custom-file"><strong>Load from a JSON file</strong></label>
        <input type="file" id="custom-file" accept=".json,application/json,text/plain">
        <span>or</span>
        <button type="button" class="btn btn-ghost btn-sm" data-action="load-custom-template">Load 2-example template</button>
      </div>
      <div id="custom-error" class="form-error" hidden></div>
      <div class="form-actions mt-12">
        <button type="submit" class="btn btn-primary">Run custom evaluation</button>
        <button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="report">Open the report</button>
      </div>
      <details class="ingest-example-wrap mt-12">
        <summary>Allowed keys, enum values and the template JSON</summary>
        <ul class="rt-list mt-8">
          <li><strong>Example fields:</strong> <code>text</code> (8+ characters, required), <code>gold</code> or <code>human_labels</code> (required), <code>id</code> (optional; X01, X02… assigned by default), <code>source</code> object with <code>url</code>, <code>platform</code>, <code>title</code>, <code>source_type</code>, <code>published_date</code> (optional; top-level keys are also accepted).</li>
          <li><strong>gold.timing_category:</strong> ${esc(timingKeys)}</li>
          <li><strong>gold.evidence_type:</strong> ${esc(etypeKeys)}</li>
          <li><strong>gold.themes:</strong> a list (may be empty) of ${esc(themeKeys)}</li>
          <li><strong>Optional gold fields:</strong> <code>timing_rationale</code>, <code>evidence_type_rationale</code>, <code>theme_rationale</code>, <code>difficulty</code> (clear, ambiguous, adversarial), <code>notes</code>.</li>
        </ul>
        <pre class="code-block json-example mt-8">${esc(JSON.stringify(CUSTOM_TEMPLATE, null, 2))}</pre>
      </details>
    </form>
    ${qualityCustomSheetHtml(d)}`;
}
function qualityUploadNoteHtml() {
  const up = state.lastCustomUpload;
  if (!up) return '';
  return `<div class="callout ${up.invalid_rows ? 'warn' : 'info'} mb-16">
      <div class="callout-title">Last uploaded file: ${esc(up.filename || 'upload')} — ${esc(num(up.valid_rows))} valid row(s), ${esc(num(up.invalid_rows))} skipped</div>
      ${(up.row_errors || []).length
        ? `<ul class="rt-list mt-8">${up.row_errors.map((e) => `<li><strong>Row ${esc(num(e.row))}:</strong> ${esc(e.error)}</li>`).join('')}</ul>`
        : '<p>All data rows were valid and evaluated together in isolation.</p>'}
    </div>`;
}
function qualityCustomSheetHtml(d) {
  const provider = (d && d.provider) || {};
  const limits = (state.meta && state.meta.limits) || {};
  const maxUpload = num(limits.max_upload_bytes, 1048576);
  const maxMb = Math.max(1, Math.round(maxUpload / (1024 * 1024)));
  const maxRows = num(limits.max_eval_examples, 100);
  const llmNote = provider.configured
    ? `Use validated LLM refinement (${esc(provider.model || provider.provider || 'configured')})`
    : 'LLM refinement unavailable — no provider configured';
  return `<form id="form-custom-sheet" class="card card-pad mb-16" novalidate aria-labelledby="q-custom-sheet-title">
      <div class="card-head"><div><h2 class="card-title" id="q-custom-sheet-title">Or upload an Excel / CSV file of labelled examples</h2><p class="card-sub">One example per row. Required columns: <code>text</code>, <code>timing_category</code> and <code>evidence_type</code>. Optional: <code>id</code>, <code>themes</code> (comma- or semicolon-separated keys), <code>timing_rationale</code>, <code>evidence_type_rationale</code>, <code>theme_rationale</code>, <code>difficulty</code>, <code>notes</code>, <code>source_url</code>, <code>platform</code>, <code>title</code>, <code>source_type</code>. Up to ${maxRows} rows and ${maxMb} MB per file. Invalid rows are skipped with their row numbers; valid rows are evaluated as one custom run in isolation.</p></div></div>
      <div class="file-drop mb-12">
        <label for="custom-sheet-file"><strong>Excel / CSV file</strong></label>
        <input type="file" id="custom-sheet-file" accept=".xlsx,.xlsm,.csv,.tsv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/csv">
        <span class="upload-templates"><span>Template:</span> <a class="btn btn-ghost btn-sm" href="/api/evaluation/template?format=xlsx" download>Excel (.xlsx)</a> <a class="btn btn-ghost btn-sm" href="/api/evaluation/template?format=csv" download>CSV</a></span>
      </div>
      <div class="form-grid">
        <div class="field"><label for="custom-sheet-labeler">Labeler name <span class="opt">optional · stored with the run</span></label><input class="input" id="custom-sheet-labeler" type="text" maxlength="120" placeholder="e.g. Research team, round 1" autocomplete="off"></div>
        <div class="field"><span class="field-label"><span>Options</span></span><label class="checkbox"><input type="checkbox" id="custom-sheet-llm"${provider.configured ? '' : ' disabled'}><span>${llmNote}</span></label><span class="hint">Only used when a provider is configured; the deterministic analyzer always runs.</span></div>
      </div>
      <div id="custom-sheet-error" class="form-error" hidden></div>
      <div class="form-actions">
        <button type="submit" class="btn btn-primary">Evaluate uploaded file</button>
        <span class="hint">Download the template for the exact headers and two example rows.</span>
      </div>
    </form>`;
}
async function renderQuality(token) {
  const d = await ensureEval();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const latest = d.evaluation || null;
  const bundled = d.latest_bundled_benchmark || null;
  const cur = displayedEvaluation(d);
  const head = pageHead({
    mode: 'Mode 6 · AI quality evaluation',
    title: 'How well does the analyzer agree with human labels?',
    lede: 'The engine is scored against human-labelled excerpts on settlement timing, evidence type and behavioural themes. Every mismatch is listed with its rationale, a corrected example and the instruction change it suggests.',
    actions: '<button type="button" class="btn btn-primary" data-action="run-benchmark">Run bundled benchmark</button><button type="button" class="btn btn-ghost" data-action="go-tab" data-tab="report">Section 8 of the report</button>',
  });
  if (!cur) {
    view.innerHTML = `${head}
      <div class="card card-pad mb-16">${stateBlock('No evaluation has been run yet', 'Run the bundled 22-item benchmark to measure agreement with human labels, inspect corrected examples and generate instruction improvements. You can also evaluate your own labelled examples below.', '<button type="button" class="btn btn-primary" data-action="run-benchmark">Run bundled benchmark</button>')}</div>
      ${qualityCustomHtml(d)}`;
    return;
  }
  const isBundled = !!(cur.benchmark && cur.benchmark.is_bundled_benchmark);
  const viewingBenchmark = !!(state.qualityOverride === 'benchmark' && bundled && cur.evaluation_id === bundled.evaluation_id);
  let callout = '';
  if (viewingBenchmark && latest && latest.evaluation_id !== bundled.evaluation_id) {
    callout = `<div class="callout info mb-16">
      <div class="callout-title">You are viewing the latest bundled benchmark run (#${esc(bundled.evaluation_id)})</div>
      <p>The newest saved run is a custom labelled set (#${esc(latest.evaluation_id)}, ${esc((latest.benchmark && latest.benchmark.title) || 'custom set')}). Section 8 of the report always uses the bundled benchmark.</p>
      <button type="button" class="btn btn-ghost btn-sm" data-action="show-latest-eval">Show the latest run instead</button>
    </div>`;
  } else if (!isBundled) {
    callout = `<div class="callout warn mb-16">
      <div class="callout-title">You are viewing a custom labelled set — not the bundled benchmark</div>
      <p>These numbers come from user-supplied labels (run #${esc(cur.evaluation_id)}). They are useful for checking the engine on your own examples, but they are not comparable with the bundled benchmark and never replace its score in the report.</p>
      ${bundled ? `<button type="button" class="btn btn-ghost btn-sm" data-action="show-benchmark-eval">Show the bundled benchmark run (#${esc(bundled.evaluation_id)})</button>` : '<p class="hint">No bundled benchmark run has been saved yet.</p>'}
    </div>`;
  } else {
    callout = `<div class="callout info mb-16">
      <div class="callout-title">Development-set result, not an unbiased test score</div>
      <p>This ${num(cur.metrics && cur.metrics.n_examples)}-item convenience benchmark was inspected while the deterministic rules were being revised. The current agreement is therefore an upper bound; a fresh, unseen, multi-annotator sample is still required before treating it as a general accuracy estimate.</p>
    </div>`;
  }
  const m = cur.metrics || {};
  const tabs = [
    ['summary', 'Summary'],
    ['examples', `Examples & errors (${num(m.n_examples)})`],
    ['corrections', `Corrected examples & instructions (${(cur.corrected_examples || []).length})`],
    ['custom', 'Custom labelled set'],
  ];
  const tab = tabs.some((t) => t[0] === state.qualityTab) ? state.qualityTab : 'summary';
  state.qualityTab = tab;
  let body = '';
  if (tab === 'examples') body = `<div id="q-examples">${qualityExamplesHtml(cur)}</div>`;
  else if (tab === 'corrections') body = qualityCorrectionsHtml(cur);
  else if (tab === 'custom') body = qualityCustomHtml(d);
  else body = qualitySummaryHtml(cur, d);
  view.innerHTML = `${head}
    ${callout}
    ${qualityUploadNoteHtml()}
    <div class="q-run-bar">
      <div class="q-run-meta">${qualityRunMeta(cur)}</div>
      <div class="row"><span class="chip chip-plain chip-wrap">Labeler: ${esc(cur.labeler || 'not recorded')}</span><span class="chip chip-plain">Label source: ${esc(cur.label_source || '—')}</span></div>
    </div>
    <div class="q-subtabs" role="tablist" aria-label="Quality evaluation views">
      ${tabs.map(([key, label]) => `<button type="button" role="tab" aria-selected="${tab === key}" class="subtab${tab === key ? ' active' : ''}" data-action="quality-tab" data-tab="${key}">${esc(label)}</button>`).join('')}
    </div>
    ${body}
    ${tab !== 'custom' ? '<p class="hint mt-16">Have your own labels? <button type="button" class="link-btn" data-action="quality-tab" data-tab="custom">Evaluate a custom labelled set</button> — it runs in isolation and never changes the corpus.</p>' : ''}`;
}
function setQualityTab(tab) {
  const valid = ['summary', 'examples', 'corrections', 'custom'];
  const next = valid.includes(tab) ? tab : 'summary';
  state.qualityTab = next;
  if (next === 'examples') {
    const d = state.evalData;
    const cur = d ? displayedEvaluation(d) : null;
    const records = (cur && cur.records) || [];
    const order = { error: 0, disagreement: 1, partial: 2, agreement: 3 };
    const worst = records.filter((r) => r.outcome !== 'agreement').sort((a, b) => (order[a.outcome] ?? 9) - (order[b.outcome] ?? 9))[0];
    state.qualityOpen = worst ? worst.id : null;
  }
  state.qualityFilter = state.qualityFilter || 'all';
  return paintCurrent({ keepScroll: true });
}
function loadCustomTemplate() {
  const ta = $('#custom-json');
  if (!ta) return;
  ta.value = JSON.stringify(CUSTOM_TEMPLATE, null, 2);
  clearFormError('custom-error');
  ta.focus();
  toast('Template loaded: 2 example labels. Edit the text or run it as is.', 'info');
}
async function runBenchmark(btn) {
  setBusy(btn, true, 'Running 22-item benchmark…');
  try {
    const res = await api('/api/evaluation/benchmark', { method: 'POST', body: { use_llm: false } });
    invalidateAfterEvaluation();
    state.qualityOverride = null;
    state.lastCustomUpload = null;
    state.qualityTab = 'summary';
    state.qualityOpen = null;
    state.qualityFilter = 'all';
    toast(res.message || 'Bundled benchmark evaluated.');
    if (state.tab === 'quality') await paintCurrent({ keepScroll: true });
    else navigate('quality');
  } catch (err) {
    toast(err.message || 'The benchmark could not be run.', 'error');
    setBusy(btn, false);
  }
}
async function submitCustomForm(form) {
  clearFormError('custom-error');
  const raw = ($('#custom-json') && $('#custom-json').value || '').trim();
  if (!raw) {
    showFormError('custom-error', { title: 'Nothing to evaluate', text: 'Paste a JSON array of labelled examples or load the template first.' });
    return;
  }
  let parsed;
  try { parsed = JSON.parse(raw); } catch (err) {
    showFormError('custom-error', { title: 'Invalid JSON', text: (err && err.message) || 'The editor does not contain valid JSON.' });
    return;
  }
  let examples = parsed;
  if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) examples = parsed.examples;
  if (!Array.isArray(examples) || !examples.length) {
    showFormError('custom-error', { title: 'Unexpected shape', text: 'Provide a non-empty JSON array of examples, or an object with an “examples” array.' });
    return;
  }
  const provider = (state.evalData && state.evalData.provider) || {};
  const payload = {
    examples,
    label_source: 'custom',
    labeler: ($('#custom-labeler') && $('#custom-labeler').value || '').trim(),
    use_llm: provider.configured ? !!($('#custom-llm') && $('#custom-llm').checked) : false,
  };
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Evaluating examples…');
  try {
    const res = await api('/api/evaluation/custom', { method: 'POST', body: payload });
    invalidateAfterEvaluation();
    state.qualityOverride = null;
    state.lastCustomUpload = null;
    state.qualityTab = 'summary';
    state.qualityOpen = null;
    state.qualityFilter = 'all';
    toast(res.message || 'Custom labelled set evaluated.', 'ok', 5600);
    await paintCurrent({ after: () => { const tabs = $('.q-subtabs'); if (tabs) tabs.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('custom-error', { title: 'Could not evaluate these examples', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

async function submitCustomSheetForm(form) {
  clearFormError('custom-sheet-error');
  const file = $('#custom-sheet-file') && $('#custom-sheet-file').files && $('#custom-sheet-file').files[0];
  if (!file) {
    showFormError('custom-sheet-error', { title: 'Choose a file first', text: 'Select an .xlsx or .csv file of labelled examples (you can start from the template).' });
    return;
  }
  const limits = (state.meta && state.meta.limits) || {};
  const maxUpload = num(limits.max_upload_bytes, 1048576);
  if (file.size > maxUpload) {
    showFormError('custom-sheet-error', { title: 'File is too large', text: `The file is ${(file.size / (1024 * 1024)).toFixed(2)} MB; the limit is ${Math.max(1, Math.round(maxUpload / (1024 * 1024)))} MB. Split it into smaller files.` });
    return;
  }
  const provider = (state.evalData && state.evalData.provider) || {};
  const btn = form.querySelector('button[type="submit"]');
  setBusy(btn, true, 'Evaluating uploaded rows…');
  try {
    const contentBase64 = await readFileBase64(file);
    const res = await api('/api/evaluation/custom/spreadsheet', {
      method: 'POST',
      body: {
        filename: file.name,
        content_base64: contentBase64,
        label_source: 'custom',
        labeler: ($('#custom-sheet-labeler') && $('#custom-sheet-labeler').value || '').trim(),
        use_llm: provider.configured ? !!($('#custom-sheet-llm') && $('#custom-sheet-llm').checked) : false,
      },
    });
    state.lastCustomUpload = res.upload || null;
    invalidateAfterEvaluation();
    state.qualityOverride = null;
    state.qualityTab = 'summary';
    state.qualityOpen = null;
    state.qualityFilter = 'all';
    const skipped = ((res.upload && res.upload.row_errors) || []).length;
    toast(res.message || 'Uploaded examples evaluated.', skipped ? 'info' : 'ok', skipped ? 7200 : 5200);
    await paintCurrent({ after: () => { const tabs = $('.q-subtabs'); if (tabs) tabs.scrollIntoView({ block: 'start', behavior: 'smooth' }); } });
  } catch (err) {
    showFormError('custom-sheet-error', { title: 'Could not evaluate this file', text: err.message || String(err) });
    setBusy(btn, false);
  }
}

/* --------------------------------------------------------------------------
   14. Mode 7 — research report
   -------------------------------------------------------------------------- */
function linkifyEscaped(escaped) {
  return String(escaped || '').replace(/https?:\/\/[^\s<]+/g, (match) => {
    let url = match;
    let tail = '';
    while (/[),.;:!?]$/.test(url)) {
      tail = url.slice(-1) + tail;
      url = url.slice(0, -1);
    }
    if (!url || url.length < 10) return match;
    return `<a href="${url}" target="_blank" rel="noopener noreferrer">${url}</a>${tail}`;
  });
}
function richInline(text) {
  let s = esc(text);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
  s = s.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  return linkifyEscaped(s);
}
function richText(text) {
  const lines = String(text || '').replace(/\r\n/g, '\n').split('\n');
  const out = [];
  let para = [];
  let list = [];
  const flushPara = () => {
    if (para.length) { out.push(`<p class="rt">${richInline(para.join(' '))}</p>`); para = []; }
  };
  const flushList = () => {
    if (list.length) { out.push(`<ul class="rt-list">${list.map((li) => `<li>${richInline(li)}</li>`).join('')}</ul>`); list = []; }
  };
  for (const raw of lines) {
    const line = raw.trim();
    if (!line) { flushPara(); flushList(); continue; }
    if (/^[-*]\s+/.test(line)) { flushPara(); list.push(line.replace(/^[-*]\s+/, '')); continue; }
    flushList();
    if (/^#{1,4}\s+/.test(line)) {
      flushPara();
      out.push(`<p class="rt"><strong>${richInline(line.replace(/^#{1,4}\s+/, ''))}</strong></p>`);
      continue;
    }
    if (line === '---') { flushPara(); continue; }
    para.push(line);
  }
  flushPara();
  flushList();
  return out.join('');
}
function reportSourceRefs(sources, max = 10) {
  const list = (sources || []).slice(0, max);
  const html = list.map((s) => {
    const href = safeUrl(s.url);
    const title = `${s.id}${s.platform ? ` · ${s.platform}` : ''}${s.title ? ` · ${s.title}` : ''}`;
    const inner = `<span class="sid">${esc(s.id)}</span>${s.url ? `<span class="surl">${esc(truncate(displayUrl(s.url), 32))}</span>` : ''}`;
    if (!href) return `<span class="ref-src" title="${esc(title)}">${inner}</span>`;
    return `<a class="ref-src" href="${esc(href)}" target="_blank" rel="noopener noreferrer" title="${esc(title)}">${inner}</a>`;
  }).join('');
  const more = (sources || []).length - list.length;
  return html + (more > 0 ? `<span class="chip chip-plain">+${more} more</span>` : '');
}
function reportBlockHtml(block) {
  const b = block || {};
  const ct = b.content_type || '';
  if (b.type === 'paragraph') {
    return `<div class="report-block"><p class="rt">${ct ? `${ctChip(ct)} ` : ''}${richInline(b.text || '')}</p></div>`;
  }
  if (b.type === 'bullets') {
    const items = (b.items || []).map((it) => {
      const text = (it && typeof it === 'object') ? it.text : it;
      const ict = (it && typeof it === 'object' && it.content_type) || '';
      return `<li>${ict ? `${ctChip(ict)} ` : ''}${richInline(text || '')}</li>`;
    }).join('');
    return `<div class="report-block">${ct ? `<div class="rt-block-title">${ctChip(ct)}</div>` : ''}<ul class="rt-list">${items}</ul></div>`;
  }
  if (b.type === 'findings') {
    const items = (b.items || []).map((f) => {
      const refs = [];
      if ((f.evidence_ids || []).length) refs.push(`<span class="lbl">Evidence</span>${evIdChips(f.evidence_ids, 14)}`);
      if ((f.sources || []).length) refs.push(`<span class="lbl">Sources</span>${reportSourceRefs(f.sources, 10)}`);
      return `<div class="finding ct-${esc(f.content_type || 'method')}">
        <div class="finding-text">${f.content_type ? `${ctChip(f.content_type)} ` : ''}${richInline(f.text || '')}</div>
        ${refs.length ? `<div class="finding-refs">${refs.join(' ')}</div>` : ''}
      </div>`;
    }).join('');
    return `<div class="report-block"><div class="findings">${items}</div></div>`;
  }
  if (b.type === 'table') {
    const cols = b.columns || [];
    const rows = (b.rows || []).map((r) => {
      const cells = (Array.isArray(r) ? r : [r]).map((v) => {
        if (typeof v === 'number') return `<td class="num">${esc(String(v))}</td>`;
        return `<td>${richInline(v == null ? '' : String(v))}</td>`;
      }).join('');
      return `<tr>${cells}</tr>`;
    }).join('');
    return `<div class="report-block">
      ${(b.title || ct) ? `<div class="rt-block-title">${b.title ? esc(b.title) : ''}${ct ? ctChip(ct) : ''}</div>` : ''}
      <div class="table-wrap"><table class="data">
        <thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead>
        <tbody>${rows || `<tr><td colspan="${Math.max(1, cols.length)}" class="muted">No rows in this table.</td></tr>`}</tbody>
      </table></div>
      ${b.note ? `<p class="report-note">${esc(b.note)}</p>` : ''}
    </div>`;
  }
  if (b.type === 'callout') {
    return `<div class="report-block"><div class="callout ${esc(b.tone || 'info')}">
      <div class="callout-title">${esc(b.title || '')}${ct ? ctChip(ct) : ''}</div>
      <p>${richInline(b.text || '')}</p>
    </div></div>`;
  }
  if (b.type === 'cards') {
    const cards = (b.cards || []).map((c) => {
      const idx = c.weighted_index != null
        ? `<div class="opp-index-box"><span class="idx">${num(c.weighted_index).toFixed(0)}</span><span class="lbl">index / 100</span></div>`
        : (c.theme ? `<span class="chip chip-plain">${esc(themeInfo(c.theme).label)}</span>` : '');
      const refs = [];
      if ((c.evidence_ids || []).length) refs.push(`<span class="lbl">Evidence</span>${evIdChips(c.evidence_ids, 16)}`);
      if ((c.sources || []).length) refs.push(`<span class="lbl">Sources</span>${sourceChips(c.sources, 16)}`);
      return `<article class="rt-card">
        <div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px">
          <div style="min-width:0"><div class="rt-card-title">${esc(c.title || '')}</div>${c.subtitle ? `<div class="rt-card-sub">${esc(c.subtitle)}</div>` : ''}</div>
          ${idx}
        </div>
        <div class="rt-card-body">${richText(c.text || '')}</div>
        ${refs.length ? `<div class="finding-refs">${refs.join(' ')}</div>` : ''}
      </article>`;
    }).join('');
    return `<div class="report-block"><div class="rt-cards">${cards}</div></div>`;
  }
  return '';
}
function setupReportScroll() {
  teardownReportScroll();
  const targets = $$('#view .report-section[data-spy]');
  const links = $$('#view .toc-link');
  if (!targets.length || !links.length) return;
  const onScroll = () => {
    if (state.reportSpyFrame) return;
    state.reportSpyFrame = window.requestAnimationFrame(() => {
      state.reportSpyFrame = null;
      if (state.tab !== 'report') return;
      let current = targets[0];
      for (const t of targets) {
        if (t.getBoundingClientRect().top <= 130) current = t;
      }
      const nearBottom = (window.innerHeight + window.scrollY) >= (document.documentElement.scrollHeight - 4);
      if (nearBottom) current = targets[targets.length - 1];
      for (const l of links) l.classList.toggle('active', !!current && l.dataset.target === current.id);
    });
  };
  state.reportScrollHandler = onScroll;
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}
function scrollToReportSection(id) {
  const el = document.getElementById(id);
  if (!el) return;
  el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  const btn = $('.toc-link[data-target="' + String(id).replace(/"/g, '') + '"]');
  if (btn) btn.focus({ preventScroll: true });
}
async function refreshReport() {
  state.reportDirty = true;
  toast('Regenerating the report from the current corpus…', 'info', 2600);
  await paintCurrent({ keepScroll: true });
  if (state.report && !state.reportDirty) toast('Report regenerated from the current corpus.', 'ok', 2600);
}
async function renderReport(token) {
  const r = await ensureReport();
  if (token !== state.renderToken) return;
  const view = $('#view');
  if (!view) return;
  const meta = r.meta || {};
  const corpus = meta.corpus || {};
  const hs = r.headline_stats || {};
  const engine = meta.engine || {};
  const legend = (r.content_type_legend || []).map((l) => `<div class="legend-card">${ctChip(l.key)}<div>${esc(l.description || '')}</div></div>`).join('');

  const tocParts = [];
  const sections = r.sections || [];
  for (const s of sections) {
    tocParts.push(`<button type="button" class="toc-link" data-action="scroll-to" data-target="sec-${esc(s.id)}"><span class="n">${esc(String(s.number))}</span><span>${esc(s.title)}</span></button>`);
  }
  const appendices = r.appendices || [];
  if (appendices.length) tocParts.push('<hr class="subtle-sep">');
  for (const a of appendices) {
    const letter = String(a.letter || '').toLowerCase();
    tocParts.push(`<button type="button" class="toc-link" data-action="scroll-to" data-target="sec-appendix-${esc(letter)}"><span class="n">${esc(String(a.letter || ''))}</span><span>${esc(a.title || '')}</span></button>`);
  }

  const sectionsHtml = sections.map((s) => `<section class="report-section" id="sec-${esc(s.id)}" data-spy aria-labelledby="h-${esc(s.id)}">
      <h2 id="h-${esc(s.id)}"><span class="sec-num">${esc(String(s.number))}</span><span>${esc(s.title)}</span></h2>
      ${(s.blocks || []).map(reportBlockHtml).join('')}
    </section>`).join('');
  const appendicesHtml = appendices.map((a) => {
    const letter = String(a.letter || '').toLowerCase();
    return `<section class="report-section appendix" id="sec-appendix-${esc(letter)}" data-spy aria-labelledby="h-appendix-${esc(letter)}">
      <h2 id="h-appendix-${esc(letter)}"><span class="sec-num">${esc(String(a.letter || ''))}</span><span>Appendix ${esc(String(a.letter || ''))} — ${esc(a.title || '')}</span></h2>
      ${a.intro ? `<p class="rt">${esc(a.intro)}</p>` : ''}
      ${(a.blocks || []).map(reportBlockHtml).join('')}
    </section>`;
  }).join('');

  const chips = [
    `${num(hs.evidence_total)} evidence items`,
    `${num(hs.source_total)} public sources`,
    `${num(hs.discussion_total)} discussions`,
    `${num(hs.support_units_total)} support units`,
    `Timing clarity ${pct(hs.timing_clarity_pct, 1)}`,
    `Benchmark timing ${pct(hs.benchmark_timing_pct, 0)}`,
  ].map((t) => `<span class="rc">${esc(t)}</span>`).join('');

  view.innerHTML = `
    <section class="report-cover">
      <span class="eyebrow">Mode 7 · Research report · generated ${esc(fmtDate(meta.generated_at) || '—')}</span>
      <h1>${esc(meta.title || 'Shared expenses research report')}</h1>
      <p class="sub">${esc(meta.subtitle || '')}</p>
      <p class="sub"><strong>Objective:</strong> ${esc(meta.objective || '')}</p>
      <div class="report-chips">${chips}<span class="rc">Evaluation run #${esc(String(meta.evaluation_id ?? '—'))}</span></div>
      <div class="row mt-16" style="gap:8px">
        <a class="btn btn-primary" href="/api/report.md?download=1">Download Markdown</a>
        <a class="btn btn-ghost" href="/api/report.md" target="_blank" rel="noopener noreferrer">Open Markdown</a>
        <a class="btn btn-ghost" href="/api/report?download=1">Download JSON</a>
        <button type="button" class="btn btn-ghost" data-action="refresh-report">Regenerate report</button>
        <button type="button" class="btn btn-ghost" data-action="print-report">Print / save as PDF</button>
      </div>
    </section>

    <div class="report-layout">
      <nav class="report-toc" aria-label="Report contents">
        <div class="toc-title">Contents</div>
        <div class="toc-digest">Built live from the loaded corpus: ${num(corpus.evidence_total)} evidence items from ${num(corpus.source_total)} public sources. Section 8 is pinned to the latest bundled benchmark run (#${esc(String(meta.evaluation_id ?? '—'))}).</div>
        ${tocParts.join('')}
      </nav>
      <div class="report-main">
        <div class="rt-legend" aria-label="Content type legend">${legend}</div>
        ${sectionsHtml}
        ${appendicesHtml}
        <p class="hint mt-16">Engine: ${esc(engine.mode_label || 'deterministic analyzer')} · generated ${esc(fmtDate(meta.generated_at) || '—')}${engine.llm_configured ? ' · validated LLM refinement available for newly ingested items' : ' · no LLM provider configured'}. The report is regenerated from the live corpus on each visit; the Markdown and JSON downloads always reflect the current state.</p>
      </div>
    </div>`;
  setupReportScroll();
}

/* --------------------------------------------------------------------------
   15. Actions, delegated events & boot
   -------------------------------------------------------------------------- */
const ACTIONS = {
  'go-tab': (el) => { navigate(el.dataset.tab || 'overview'); },
  'retry-view': () => { paintCurrent(); },
  'retry-boot': () => { boot(); },
  'filter-evidence': (el) => {
    setFilters({
      q: el.dataset.q || '',
      timing: el.dataset.timing || '',
      theme: el.dataset.theme || '',
      segment: el.dataset.segment || '',
      evidence_type: el.dataset.etype || '',
      source_id: el.dataset.source || '',
      human_only: el.dataset.human === '1',
    });
    if (state.tab === 'evidence') {
      syncFilterControls();
      refreshEvidenceResults();
      const bar = $('.filter-bar');
      if (bar) bar.scrollIntoView({ block: 'start', behavior: 'smooth' });
    } else {
      navigate('evidence');
    }
  },
  'reset-filters': () => {
    setFilters({});
    syncFilterControls();
    if (state.tab === 'evidence') refreshEvidenceResults();
    else navigate('evidence');
  },
  'close-drawer': () => { closeDrawer(); },
  'open-evidence': (el) => { openEvidence(el.dataset.id); },
  'reset-review': () => { resetReview(); },
  'ingest-tab': (el) => {
    state.ingestTab = el.dataset.tab || 'comment';
    paintCurrent({ keepScroll: true });
  },
  'batch-sample': () => {
    const ta = $('#batch-json');
    if (!ta) return;
    ta.value = JSON.stringify(BATCH_SAMPLE, null, 2);
    clearFormError('batch-error');
    ta.focus();
  },
  'clear-ingest-result': () => {
    state.lastIngest = null;
    paintCurrent({ keepScroll: true });
  },
  'run-benchmark': (el) => { runBenchmark(el); },
  'quality-tab': (el) => { setQualityTab(el.dataset.tab); },
  'quality-filter': (el) => {
    state.qualityFilter = el.dataset.filter || 'all';
    refreshQualityExamples();
  },
  'show-benchmark-eval': () => {
    state.qualityOverride = 'benchmark';
    state.qualityTab = 'summary';
    paintCurrent({ keepScroll: true });
  },
  'show-latest-eval': () => {
    state.qualityOverride = null;
    state.qualityTab = 'summary';
    paintCurrent({ keepScroll: true });
  },
  'load-custom-template': () => { loadCustomTemplate(); },
  'scroll-to': (el) => { scrollToReportSection(el.dataset.target || ''); },
  'refresh-report': (el) => {
    setBusy(el, true, 'Regenerating…');
    refreshReport();
  },
  'print-report': () => { window.print(); },
};

function handleClick(event) {
  const target = event.target instanceof Element ? event.target : null;
  if (!target) return;
  if (target.classList && target.classList.contains('drawer-overlay')) {
    closeDrawer();
    return;
  }
  const el = target.closest('[data-action]');
  if (!el || el.disabled) return;
  const action = el.dataset.action;
  const fn = ACTIONS[action];
  if (!fn) return;
  if (el.tagName === 'A') event.preventDefault();
  if (el.tagName === 'BUTTON' && el.getAttribute('type') === 'submit') return;
  fn(el, event);
}

function handleSubmit(event) {
  const form = event.target;
  if (!form || !form.id) return;
  if (form.id === 'review-form') { saveReview(event); return; }
  if (form.id === 'form-comment') { event.preventDefault(); submitCommentForm(form); return; }
  if (form.id === 'form-batch') { event.preventDefault(); submitBatchForm(form); return; }
  if (form.id === 'form-sheet') { event.preventDefault(); submitSheetForm(form); return; }
  if (form.id === 'form-url') { event.preventDefault(); submitUrlForm(form); return; }
  if (form.id === 'form-custom') { event.preventDefault(); submitCustomForm(form); return; }
  if (form.id === 'form-custom-sheet') { event.preventDefault(); submitCustomSheetForm(form); return; }
}

function handleChange(event) {
  const el = event.target;
  if (!(el instanceof Element)) return;
  const id = el.id || '';
  const filterMap = { 'f-timing': 'timing', 'f-theme': 'theme', 'f-segment': 'segment', 'f-etype': 'evidence_type', 'f-source': 'source_id' };
  if (filterMap[id]) {
    state.filters[filterMap[id]] = el.value || '';
    if (state.tab === 'evidence') refreshEvidenceResults();
    return;
  }
  if (id === 'f-human') {
    state.filters.human_only = !!el.checked;
    if (state.tab === 'evidence') refreshEvidenceResults();
    return;
  }
  if (id === 'custom-file') {
    const file = el.files && el.files[0];
    if (!file) return;
    if (file.size > 2 * 1024 * 1024) {
      showFormError('custom-error', { title: 'File is too large', text: 'Choose a JSON file under 2 MB, or paste the JSON into the editor.' });
      el.value = '';
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      const ta = $('#custom-json');
      if (ta) {
        ta.value = String(reader.result || '');
        clearFormError('custom-error');
        ta.focus();
        toast(`Loaded ${file.name}. Review the JSON, then run the evaluation.`, 'info');
      }
    };
    reader.onerror = () => showFormError('custom-error', { title: 'Could not read the file', text: 'Try copying the JSON into the editor instead.' });
    reader.readAsText(file);
    el.value = '';
  }
}

function handleInput(event) {
  const el = event.target;
  if (!(el instanceof Element)) return;
  if (el.id === 'f-q') {
    state.filters.q = el.value || '';
    debouncedEvidenceRefresh();
  } else if (el.id === 'in-text') {
    updateTextCounter();
  }
}

function handleKeydown(event) {
  if (event.key === 'Escape' && state.drawerId) {
    event.preventDefault();
    closeDrawer();
    return;
  }
  if (event.key === 'Tab' && state.drawerId) trapDrawerFocus(event);
}

function handleDetailsToggle(event) {
  const d = event.target;
  if (!(d instanceof Element) || !d.matches || !d.matches('details.rec[data-rec]')) return;
  if (d.open) state.qualityOpen = d.dataset.rec || null;
}

function handleHashChange() {
  const raw = String(window.location.hash || '');
  if (raw && !raw.startsWith('#/')) return;
  showTab(tabFromHash());
}

let booting = false;
async function boot() {
  if (booting) return;
  booting = true;
  try {
    await loadMeta();
    renderNav();
    booting = false;
    await showTab(tabFromHash());
  } catch (err) {
    booting = false;
    const view = $('#view');
    if (view) {
      view.innerHTML = `<div class="card card-pad">${stateBlock('The app could not start', (err && err.message) || 'Unexpected error. Is the local server still running?', '<button type="button" class="btn btn-primary" data-action="retry-boot">Try again</button>')}</div>`;
    }
    const side = $('#side-engine');
    if (side) side.textContent = 'Engine unavailable';
  }
}

function init() {
  document.addEventListener('click', handleClick);
  document.addEventListener('submit', handleSubmit);
  document.addEventListener('change', handleChange);
  document.addEventListener('input', handleInput);
  document.addEventListener('keydown', handleKeydown);
  window.addEventListener('hashchange', handleHashChange);
  const view = $('#view');
  if (view) view.addEventListener('toggle', handleDetailsToggle, true);
  boot();
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
else init();
