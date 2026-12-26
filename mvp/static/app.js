/* ClearBy — client app (vanilla JS, no dependencies).
 *
 * Security notes:
 *  - Every piece of server or user data is rendered with textContent /
 *    document.createTextNode via the h() helper. innerHTML is never used.
 *  - CSP forbids inline scripts and inline styles; this file is loaded from
 *    /app.js and only uses classes, never style attributes.
 *  - Notes, answers and cards live in page memory only. Nothing is saved in
 *    localStorage/sessionStorage/cookies, and the only outbound requests go
 *    to the same-origin /api/* endpoints.
 */
(function () {
  "use strict";

  var MAX_CHARS = 8000;
  var MIN_CHARS = 20;

  var FALLBACK_NORMS = [
    { key: "none", label: "No norm yet — just show balances", hint: "Use this when the group has no agreed clearing point." },
    { key: "same_day", label: "Same day", hint: "Groups that settle on the spot, or before the day ends." },
    { key: "this_week", label: "This week (by Sunday)", hint: "Weekly clearing — e.g. a shared house that settles at week end." },
    { key: "within_7", label: "Within 7 days of today", hint: "A one-week checkpoint after the note." },
    { key: "month_end", label: "Month-end", hint: "Groups that clear everything at the end of the month." },
    { key: "salary_day", label: "Salary day (1st of the month)", hint: "Groups that settle when the next salary arrives (on the 1st)." },
    { key: "custom", label: "A specific date (e.g. end of trip)", hint: "Pick the date the group expects to clear up." }
  ];

  var STATUS_LABELS = {
    draft: "Draft — open questions",
    ready: "Confirmed — nothing left open",
    empty: "Nothing to balance yet",
    unverified: "Not verified — no balances shown"
  };

  var state = {
    meta: null,
    card: null,
    snapshot: null,
    busy: false,
    promptLoaded: false,
    questionInputs: [],
    applyMessageEl: null,
    copyMessageEl: null,
    summaryBoxEl: null
  };

  var els = {};
  var placeholderTemplate = null;

  // ------------------------------------------------------------------ helpers
  function $(id) { return document.getElementById(id); }

  function clear(el) {
    while (el && el.firstChild) el.removeChild(el.firstChild);
  }

  function append(el, children) {
    for (var i = 0; i < children.length; i++) {
      var child = children[i];
      if (child === null || child === undefined || child === false) continue;
      if (Array.isArray(child)) {
        append(el, child);
      } else if (child instanceof Node) {
        el.appendChild(child);
      } else {
        el.appendChild(document.createTextNode(String(child)));
      }
    }
  }

  /* h("p", {class: "x", text: "hello"}, child1, child2) — attrs are optional. */
  function h(tag, attrs) {
    var el = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (key) {
        var value = attrs[key];
        if (value === null || value === undefined || value === false) return;
        if (key === "class") el.className = value;
        else if (key === "text") el.textContent = value;
        else if (key.indexOf("on") === 0 && typeof value === "function") el.addEventListener(key.slice(2), value);
        else if (value === true) el.setAttribute(key, "");
        else el.setAttribute(key, String(value));
      });
    }
    if (arguments.length > 2) append(el, Array.prototype.slice.call(arguments, 2));
    return el;
  }

  function plural(count, one, many) {
    return count === 1 ? one : (many || one + "s");
  }

  function modeLabel(mode) {
    if (!mode) return "Unknown reader";
    if (mode.is_llm) return "Live LLM · " + (mode.model || mode.label || "model");
    return mode.label || "Demo parser (offline, not an LLM)";
  }

  function formatCount(value) {
    try { return Number(value).toLocaleString("en-IN"); } catch (err) { return String(value); }
  }

  // ------------------------------------------------------------------ startup
  function init() {
    els.modePill = $("modePill");
    els.form = $("noteForm");
    els.noteInput = $("noteInput");
    els.noteCounter = $("noteCounter");
    els.normSelect = $("normSelect");
    els.normHelp = $("normHelp");
    els.customDateField = $("customDateField");
    els.customDate = $("customDate");
    els.formMessage = $("formMessage");
    els.buildBtn = $("buildBtn");
    els.clearBtn = $("clearBtn");
    els.sampleButtons = $("sampleButtons");
    els.resultArea = $("resultArea");
    els.resultStatus = $("resultStatus");
    els.resultCard = $("resultCard");
    els.promptDetails = $("promptDetails");
    els.promptMeta = $("promptMeta");
    els.promptText = $("promptText");
    els.privacyList = $("privacyList");
    els.footerDisclaimers = $("footerDisclaimers");
    els.footerMeta = $("footerMeta");

    placeholderTemplate = $("placeholderCard").cloneNode(true);

    els.form.addEventListener("submit", function (event) {
      event.preventDefault();
      onBuild();
    });
    els.clearBtn.addEventListener("click", function () { resetAll(true); });
    els.noteInput.addEventListener("input", function () {
      updateCounter();
      hideFormMessage();
    });
    els.normSelect.addEventListener("change", function () {
      syncNorm();
      hideFormMessage();
    });
    els.promptDetails.addEventListener("toggle", function () {
      if (els.promptDetails.open) loadPrompt();
    });

    populateNorms(FALLBACK_NORMS, "this_week");
    updateCounter();
    loadMeta();
  }

  // ------------------------------------------------------------------ meta
  function loadMeta() {
    fetch("/api/meta", { headers: { "Accept": "application/json" } })
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (meta) {
        if (!meta || !meta.ok) throw new Error("bad payload");
        state.meta = meta;
        applyMeta(meta);
      })
      .catch(function () {
        els.modePill.textContent = "Reader status unavailable";
        els.modePill.className = "mode-pill mode-unknown";
        els.modePill.title = "Could not reach the ClearBy server. Reload the page to try again.";
      });
  }

  function applyMeta(meta) {
    var provider = meta.provider || {};
    if (provider.is_llm) {
      els.modePill.textContent = "Live LLM · " + (provider.model || "model");
      els.modePill.className = "mode-pill mode-live";
      els.modePill.title = "The note is sent to " + (provider.label || "the configured LLM provider") + " (model " + (provider.model || "") + ") to be read into structured JSON, then checked by deterministic code.";
      els.noteInput.placeholder = "Paste your group note here — any wording works. For example: A paid 1,200 for dinner, all except D; B gave A 500 via gpay.";
    } else {
      els.modePill.textContent = provider.label || "Demo parser (offline, not an LLM)";
      els.modePill.className = "mode-pill mode-demo";
      els.modePill.title = provider.reason || "No LLM key is configured; the offline rule-based parser is active.";
      els.noteInput.placeholder = meta.demo_format_hint || "A paid 1,200 for dinner — all except D";
    }

    populateNorms(Array.isArray(meta.norms) && meta.norms.length ? meta.norms : FALLBACK_NORMS, meta.default_norm || "this_week");
    populateSamples(Array.isArray(meta.samples) ? meta.samples : []);

    if (Array.isArray(meta.disclaimers) && meta.disclaimers.length) {
      clear(els.footerDisclaimers);
      meta.disclaimers.forEach(function (text) {
        els.footerDisclaimers.appendChild(h("li", { text: text }));
      });
    }
    if (Array.isArray(meta.privacy) && meta.privacy.length) {
      clear(els.privacyList);
      meta.privacy.forEach(function (text) {
        els.privacyList.appendChild(h("li", { text: text }));
      });
    }
    if (meta.app && meta.prompt) {
      els.footerMeta.textContent = "Prototype v" + meta.app.version + " · no accounts · no database · notes not stored · Prompt " + meta.prompt.version + " · SHA-256 " + String(meta.prompt.sha256 || "").slice(0, 12) + "…";
    }
  }

  function populateNorms(norms, defaultNorm) {
    clear(els.normSelect);
    norms.forEach(function (norm) {
      els.normSelect.appendChild(h("option", { value: norm.key, text: norm.label }));
    });
    var hasDefault = norms.some(function (norm) { return norm.key === defaultNorm; });
    els.normSelect.value = hasDefault ? defaultNorm : norms[0].key;
    syncNorm();
  }

  function syncNorm() {
    var key = els.normSelect.value;
    els.customDateField.hidden = key !== "custom";
    var norms = (state.meta && state.meta.norms) || FALLBACK_NORMS;
    var norm = null;
    for (var i = 0; i < norms.length; i++) { if (norms[i].key === key) { norm = norms[i]; break; } }
    var hint = norm && norm.hint ? norm.hint + " " : "";
    if (key === "none") {
      els.normHelp.textContent = hint + "Balances are still shown, but no clear-by date is set. Nothing is scheduled or sent.";
    } else {
      els.normHelp.textContent = hint + "This becomes the “clear by” date on the card — the group’s own checkpoint, not an automatic deadline. Nothing is scheduled or sent.";
    }
  }

  function populateSamples(samples) {
    clear(els.sampleButtons);
    if (!samples.length) {
      els.sampleButtons.hidden = true;
      return;
    }
    els.sampleButtons.hidden = false;
    samples.forEach(function (sample) {
      var btn = h("button", {
        type: "button",
        class: "sample-btn",
        title: sample.blurb || sample.title,
        "aria-label": "Load sample: " + sample.title
      },
        h("span", { class: "sample-title", text: sample.title }),
        h("span", { class: "sample-blurb", text: sample.blurb || "" })
      );
      btn.addEventListener("click", function () { applySample(sample); });
      els.sampleButtons.appendChild(btn);
    });
  }

  function applySample(sample) {
    if (state.busy) return;
    els.noteInput.value = sample.note || "";
    updateCounter();
    els.normSelect.value = sample.norm || els.normSelect.value;
    syncNorm();
    hideFormMessage();
    setResultStatus("Loaded the sample “" + sample.title + "”. Select “Build clarity card” to read it.", false);
    els.buildBtn.focus();
  }

  // ------------------------------------------------------------------ form
  function updateCounter() {
    var length = els.noteInput.value.length;
    els.noteCounter.textContent = formatCount(length) + " / " + formatCount(MAX_CHARS) + " characters";
    els.noteCounter.classList.toggle("near-limit", length > MAX_CHARS - 500);
  }

  function showFormMessage(message) {
    els.formMessage.textContent = message;
    els.formMessage.hidden = false;
  }

  function hideFormMessage() {
    if (!els.formMessage.hidden) {
      els.formMessage.hidden = true;
      els.formMessage.textContent = "";
    }
  }

  function setResultStatus(text, isError) {
    els.resultStatus.textContent = text || "";
    els.resultStatus.classList.toggle("is-error", !!isError);
  }

  function setBusy(busy, kind) {
    state.busy = busy;
    els.resultArea.setAttribute("aria-busy", busy ? "true" : "false");
    els.buildBtn.disabled = busy;
    els.buildBtn.textContent = busy && kind === "build" ? "Building clarity card…" : "Build clarity card";
    var i;
    var sampleBtns = els.sampleButtons.querySelectorAll("button");
    for (i = 0; i < sampleBtns.length; i++) sampleBtns[i].disabled = busy;
    var cardBtns = els.resultCard.querySelectorAll("button");
    for (i = 0; i < cardBtns.length; i++) cardBtns[i].disabled = busy;
  }

  function postJson(path, body) {
    return fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json" },
      body: JSON.stringify(body)
    }).then(function (response) {
      return response.json().then(
        function (data) { return data; },
        function () {
          return { ok: false, error: "bad_response", message: "The server returned an unexpected response (HTTP " + response.status + "). Nothing was stored.", networkError: true };
        }
      );
    }, function () {
      return { ok: false, error: "network_error", message: "Could not reach the ClearBy server. Check your connection and try again. Nothing was stored or sent.", networkError: true };
    });
  }

  function onBuild() {
    if (state.busy) return;
    hideFormMessage();
    var note = els.noteInput.value;
    if (note.trim().length < MIN_CHARS) {
      showFormMessage("Add a little more detail — a note needs at least " + MIN_CHARS + " characters, for example who paid and how much.");
      els.noteInput.focus();
      return;
    }
    var norm = els.normSelect.value || "this_week";
    var custom = els.customDate.value || "";
    if (norm === "custom" && !custom) {
      showFormMessage("Pick the clear-by date your group expects to settle up.");
      els.customDate.focus();
      return;
    }
    var payload = { note: note, norm: norm };
    if (norm === "custom") payload.custom_date = custom;
    var snapshot = { note: note, norm: norm, custom: norm === "custom" ? custom : null };

    setBusy(true, "build");
    setResultStatus("Reading the note and building the clarity card…", false);
    postJson("/api/extract", payload).then(function (data) {
      setBusy(false);
      handleCardResponse(data, snapshot, false);
    });
  }

  function onApply() {
    if (state.busy || !state.card || !state.snapshot) return;
    if (state.applyMessageEl) {
      state.applyMessageEl.hidden = true;
      state.applyMessageEl.textContent = "";
    }
    var answers = [];
    state.questionInputs.forEach(function (entry) {
      var typed = entry.other.value.trim();
      var checked = null;
      entry.radios.forEach(function (radio) { if (radio.checked) checked = radio; });
      var answer = typed || (checked ? checked.value : "");
      if (answer) answers.push({ question_id: entry.id, question: entry.question, answer: answer });
    });
    if (!answers.length) {
      if (state.applyMessageEl) {
        state.applyMessageEl.textContent = "Pick an option or type an answer first.";
        state.applyMessageEl.hidden = false;
      }
      setResultStatus("Pick an option or type an answer first.", true);
      if (state.questionInputs.length) {
        var first = state.questionInputs[0];
        (first.radios[0] || first.other).focus();
      }
      return;
    }
    var payload = {
      note: state.snapshot.note,
      norm: state.snapshot.norm,
      previous: state.card.extraction,
      answers: answers
    };
    if (state.snapshot.norm === "custom" && state.snapshot.custom) payload.custom_date = state.snapshot.custom;

    setBusy(true, "apply");
    setResultStatus("Applying your answers and updating the card…", false);
    postJson("/api/apply-answers", payload).then(function (data) {
      setBusy(false);
      handleCardResponse(data, state.snapshot, true);
    });
  }

  function errorHint(code) {
    if (code === "pii_detected") return "Remove the private detail from the note or answer and try again. Nothing was stored or sent.";
    if (code === "provider_error") return "No balances were shown and nothing was stored. Try again in a moment.";
    if (code === "note_too_short" || code === "note_too_long" || code === "bad_clearing_date" || code === "bad_clearing_norm") {
      return "Adjust the form and try again. Nothing was stored or sent.";
    }
    if (code === "network_error" || code === "bad_response") return "Nothing was stored. Check your connection and try again.";
    return "Nothing was stored or sent.";
  }

  // ------------------------------------------------------------------ responses
  function handleCardResponse(data, snapshot, isApply) {
    if (data && data.status === "unverified" && data.ok === false) {
      if (!isApply) {
        state.card = null;
        state.snapshot = null;
      }
      renderUnverifiedCard(data, isApply);
      return;
    }
    if (!data || data.ok !== true) {
      var code = (data && data.error) || "server_error";
      var title;
      if (data && (code === "network_error" || code === "bad_response")) title = "Could not reach ClearBy";
      else if (code === "provider_error") title = "The LLM provider could not be reached";
      else if (code === "pii_detected") title = "Private information was found — that note wasn’t used";
      else title = "That note couldn’t be used";
      var message = (data && data.message) || "Something went wrong while building the card. Nothing was stored.";
      renderErrorCard(title, message, errorHint(code), isApply);
      return;
    }
    state.card = data;
    state.snapshot = snapshot;
    renderCard(data);
  }

  function focusHeading(el) {
    if (!el) return;
    try { el.focus({ preventScroll: false }); } catch (err) { el.focus(); }
  }

  function renderErrorCard(title, message, hint, isApply) {
    state.questionInputs = [];
    state.applyMessageEl = null;
    state.copyMessageEl = null;
    state.summaryBoxEl = null;
    clear(els.resultCard);
    var actions = [];
    if (isApply && state.card) {
      actions.push(h("button", {
        type: "button", class: "btn btn-primary", text: "Back to the previous card",
        onclick: function () {
          renderCard(state.card);
          setResultStatus("Back to the previous card. Nothing was changed.", false);
        }
      }));
    }
    actions.push(h("button", {
      type: "button", class: "btn btn-ghost", text: "Back to the note",
      onclick: function () { els.noteInput.focus(); }
    }));
    var heading = h("h2", { class: "card-title", id: "errorTitle", tabindex: "-1", text: title });
    var card = h("article", { class: "panel card card-alert", "aria-labelledby": "errorTitle" },
      heading,
      h("p", { class: "alert-message", text: message }),
      h("p", { class: "alert-hint", text: hint }),
      h("div", { class: "card-actions" }, actions)
    );
    els.resultCard.appendChild(card);
    setResultStatus(title + ": " + message, true);
    focusHeading(heading);
  }

  function renderUnverifiedCard(data, isApply) {
    state.questionInputs = [];
    state.applyMessageEl = null;
    state.copyMessageEl = null;
    state.summaryBoxEl = null;
    clear(els.resultCard);
    var title = "No balances shown — the AI reply didn’t pass ClearBy’s checks";
    var reasons = Array.isArray(data.reasons) ? data.reasons : [];
    var actions = [];
    if (isApply && state.card) {
      actions.push(h("button", {
        type: "button", class: "btn btn-primary", text: "Back to the previous card",
        onclick: function () {
          renderCard(state.card);
          setResultStatus("Back to the previous card. Nothing was changed.", false);
        }
      }));
    }
    actions.push(h("button", {
      type: "button", class: "btn btn-ghost", text: "Edit the note",
      onclick: function () { els.noteInput.focus(); }
    }));
    var heading = h("h2", { class: "card-title", id: "unverifiedTitle", tabindex: "-1", text: title });
    var card = h("article", { class: "panel card card-alert", "aria-labelledby": "unverifiedTitle" },
      heading,
      h("p", { class: "alert-message", text: data.message || "The reply failed validation, so no card was shown." }),
      reasons.length ? h("p", { class: "alert-hint", text: "What failed (" + reasons.length + " shown):" }) : null,
      reasons.length ? h("ul", { class: "reasons" }, reasons.map(function (reason) { return h("li", { text: reason }); })) : null,
      h("p", { class: "alert-hint", text: "Reader: " + modeLabel(data.mode) + ". Nothing was guessed: a card is only shown when every line passes the checks." }),
      h("div", { class: "card-actions" }, actions)
    );
    els.resultCard.appendChild(card);
    setResultStatus(title + ". " + (data.message || ""), true);
    focusHeading(heading);
  }

  // ------------------------------------------------------------------ card
  function splitText(split) {
    if (!split) return "Split not stated";
    if (split.type === "equal") {
      var among = split.among || [];
      return "Split equally among " + among.length + ": " + among.join(", ");
    }
    if (split.type === "shares") {
      var weights = split.weights || {};
      return "Split by shares — " + Object.keys(weights).map(function (m) { return m + " " + weights[m]; }).join(", ");
    }
    return "Split by exact amounts";
  }

  function section(title) {
    var body = Array.prototype.slice.call(arguments, 1);
    return h.apply(null, ["section", { class: "card-section" }, h("h3", { text: title })].concat(body));
  }

  function renderCard(card) {
    state.questionInputs = [];
    state.applyMessageEl = null;
    state.copyMessageEl = null;
    state.summaryBoxEl = null;
    clear(els.resultCard);

    var isLlm = !!(card.mode && card.mode.is_llm);
    var extraction = card.extraction || {};
    var ledger = card.ledger || { balances: [], transfers: [], lines: [], payments: [], pending_items: [], totals: {}, checks: [] };
    var clearing = card.clearing || {};
    var questions = card.questions || [];
    var members = extraction.members || [];

    var root = h("article", { class: "panel card", "aria-labelledby": "cardTitle" });

    // ---- header -----------------------------------------------------------
    var statusClass = "badge badge-" + (card.status || "draft");
    var statusLabel = STATUS_LABELS[card.status] || card.status;
    var head = h("div", { class: "card-head" },
      h("div", { class: "card-head-left" },
        h("h2", { class: "card-title", id: "cardTitle", tabindex: "-1", text: "Clarity card" }),
        h("span", { class: statusClass, text: statusLabel })
      ),
      h("span", { class: "badge " + (isLlm ? "badge-mode-live" : "badge-mode-demo"), text: modeLabel(card.mode) })
    );
    root.appendChild(head);

    // ---- clearing banner --------------------------------------------------
    var clearingKind = clearing.date ? (clearing.within_7_days ? "soon" : "later") : "none";
    var banner = h("div", { class: "clearing clearing-" + clearingKind },
      h("p", { class: "clearing-kicker", text: clearing.date ? "Clear by" : "Clearing norm" }),
      h("p", { class: "clearing-headline", text: clearing.headline || "No clearing norm selected" }),
      clearing.explanation ? h("p", { class: "clearing-exp", text: clearing.explanation }) : null,
      clearing.note ? h("p", { class: "clearing-note", text: clearing.note }) : null
    );
    root.appendChild(banner);

    var body = h("div", { class: "card-body" });
    root.appendChild(body);

    // ---- what the note says ----------------------------------------------
    var totals = ledger.totals || {};
    var totalsNode = null;
    if (card.status !== "empty") {
      var items = [
        ["Expenses stated", totals.expenses_paise ? totals.expenses_display : "—"],
        ["Counted in balances", totals.expenses_included_paise ? totals.expenses_included_display : "—"],
        ["Payments recorded", totals.payments_paise ? totals.payments_display : "—"],
        ["Still to clear", ledger.transfers && ledger.transfers.length ? totals.owed_display : "₹0.00"]
      ];
      totalsNode = h("div", { class: "totals" }, items.map(function (pair) {
        return h("div", { class: "total" }, h("p", { class: "total-label", text: pair[0] }), h("p", { class: "total-value", text: pair[1] }));
      }));
    }
    body.appendChild(section("What the note says",
      h("p", { class: "section-lede", text: extraction.notes || "The note was read into the lines below." }),
      members.length ? h("ul", { class: "member-chips", "aria-label": "People found in the note" }, members.map(function (m) {
        return h("li", { class: "chip chip-member", text: m });
      })) : null,
      totalsNode,
      (ledger.pending_items && ledger.pending_items.length)
        ? h("p", { class: "hint", text: ledger.pending_items.length + " " + plural(ledger.pending_items.length, "line is", "lines are") + " waiting for an answer and " + (ledger.pending_items.length === 1 ? "is" : "are") + " not counted yet." })
        : null
    ));

    // ---- open questions ---------------------------------------------------
    if (questions.length) {
      var questionNodes = questions.map(function (q, index) {
        var radioName = "answer-" + q.id;
        var radios = [];
        var options = (q.options || []).map(function (option, optionIndex) {
          var inputId = radioName + "-" + optionIndex;
          var input = h("input", { type: "radio", name: radioName, value: option, id: inputId });
          radios.push(input);
          return h("label", { class: "radio", for: inputId }, input, h("span", { text: option }));
        });
        var otherId = radioName + "-other";
        var other = h("input", {
          type: "text", class: "other-input", id: otherId, maxlength: "200", autocomplete: "off",
          placeholder: "Type a short answer, e.g. A, B and D", "aria-label": "Something else for question " + (index + 1)
        });
        state.questionInputs.push({ id: q.id, question: q.question, radios: radios, other: other });
        return h("fieldset", { class: "question" },
          h("legend", { class: "question-legend", text: "Q" + (index + 1) + ". " + q.question }),
          q.why ? h("p", { class: "question-why", text: q.why }) : null,
          h("div", { class: "radio-list" }, options),
          h("label", { class: "other-label", for: otherId, text: "Something else" }),
          other
        );
      });
      var applyMessage = h("p", { class: "apply-message", role: "alert", hidden: true });
      state.applyMessageEl = applyMessage;
      var applyRow = h("div", { class: "apply-row" },
        h("button", { type: "button", class: "btn btn-primary", text: "Apply answers", onclick: onApply }),
        applyMessage
      );
      body.appendChild(h("section", { class: "card-section" },
        h("h3", { text: questions.length + " open " + plural(questions.length, "question") }),
        h("p", { class: "question-hint", text: isLlm
          ? "Answer only what you know. Anything left blank stays open, and the card stays a draft until it is answered."
          : "Answer only what you know. The demo parser applies the listed options; a typed answer needs a live LLM, so it is kept as an open question here." }),
        h("div", { class: "questions" }, questionNodes),
        applyRow
      ));
    }

    // ---- empty state ------------------------------------------------------
    if (card.status === "empty") {
      body.appendChild(h("section", { class: "card-section" },
        h("div", { class: "empty-box" },
          h("p", { text: card.empty_message || "No shared expense with a stated amount was found in this note." }),
          !isLlm && card.mode && card.mode.reason ? h("p", { class: "hint", text: card.mode.reason }) : null,
          (state.meta && state.meta.demo_format_hint && !isLlm) ? h("p", { class: "hint", text: "Demo format: " + state.meta.demo_format_hint }) : null
        )
      ));
    }

    // ---- balances ---------------------------------------------------------
    if (card.status !== "empty") {
      var balanceRows = (ledger.balances || []).map(function (b) {
        var detail = ["Paid " + b.paid_display, "Share " + b.share_display];
        if (b.sent_paise) detail.push("Sent " + b.sent_display);
        if (b.received_paise) detail.push("Received " + b.received_display);
        var statusText = b.glyph + " " + b.status_label;
        var amountText = b.net_paise === 0 ? b.net_display : b.net_signed;
        return h("li", { class: "balance-row balance-" + b.status },
          h("div", null,
            h("span", { class: "balance-member", text: b.member }),
            h("span", { class: "balance-status", text: statusText })
          ),
          h("span", { class: "balance-amount", text: amountText }),
          h("span", { class: "balance-detail", text: detail.join(" · ") })
        );
      });
      var transfers = ledger.transfers || [];
      var transferList = transfers.length
        ? h("ul", { class: "transfer-list" }, transfers.map(function (t) {
            return h("li", { class: "transfer-item" },
              h("span", { class: "transfer-route", text: t.from + " → " + t.to }),
              h("span", { class: "transfer-amount", text: t.display })
            );
          }))
        : null;
      var nettingNote = transfers.length
        ? "Suggested netting only — one way to clear every balance with fewer payments. ClearBy does not move money, send requests, schedule reminders or contact anyone."
        : "No transfers are suggested — either everyone is settled up or nothing has been counted yet. ClearBy does not move money, send requests, schedule reminders or contact anyone.";
      body.appendChild(section("Balances",
        h("p", { class: "section-lede", text: "Each balance is paid − share + money already sent − money already received, calculated in whole paise." }),
        balanceRows.length ? h("ul", { class: "balance-list" }, balanceRows) : h("p", { text: "No members were found in this note." }),
        h("h4", { text: "Suggested netting" }),
        transferList,
        h("p", { class: "netting-note", text: nettingNote })
      ));
    }

    // ---- expenses ---------------------------------------------------------
    var lines = ledger.lines || [];
    if (lines.length) {
      var lineNodes = lines.map(function (line) {
        var pending = !line.included;
        var badges = [h("span", { class: "tag tag-ok", text: "Quote verified ✓" })];
        if (line.question_ids && line.question_ids.length) badges.push(h("span", { class: "tag tag-warn", text: "Needs answer" }));
        if (line.assumed) badges.push(h("span", { class: "tag tag-info", text: "Assumed split" }));
        if (pending) badges.push(h("span", { class: "tag tag-warn", text: "Not counted yet" }));
        badges.push(h("span", { class: "tag tag-plain", text: "Confidence: " + line.confidence }));
        var sharesNode = (line.included && line.shares && line.shares.length)
          ? h("ul", { class: "shares", "aria-label": "Shares for " + line.description }, line.shares.map(function (share) {
              return h("li", { class: "share-item" }, h("b", { text: share.member }), " " + share.display);
            }))
          : null;
        return h("li", { class: "line" + (pending ? " is-pending" : "") + (line.assumed ? " is-assumed" : "") },
          h("div", { class: "line-head" },
            h("span", { class: "line-desc", text: line.description }),
            h("span", { class: "line-amount", text: line.display })
          ),
          h("p", { class: "line-meta", text: "Paid by " + (line.paid_by || "not stated") + " · " + splitText(line.split) + (line.included ? " · Counted" : "") }),
          sharesNode,
          pending && line.pending_reason ? h("p", { class: "pending-note", text: line.pending_reason }) : null,
          h("blockquote", { class: "quote" },
            h("span", { class: "quote-label", text: "From your note" }),
            h("span", { text: line.quote })
          ),
          h("div", { class: "line-badges" }, badges)
        );
      });
      body.appendChild(section("Expenses", h("ul", { class: "lines" }, lineNodes)));
    }

    // ---- payments ---------------------------------------------------------
    var payments = ledger.payments || [];
    if (payments.length) {
      var paymentNodes = payments.map(function (p) {
        return h("li", { class: "payment" },
          h("div", null,
            h("span", { class: "payment-route", text: p.from + " → " + p.to }),
            h("span", { class: "payment-amount", text: p.display })
          ),
          h("blockquote", { class: "quote" },
            h("span", { class: "quote-label", text: "From your note" }),
            h("span", { text: p.quote })
          ),
          h("div", { class: "line-badges" }, h("span", { class: "tag tag-ok", text: "Quote verified ✓" }))
        );
      });
      body.appendChild(section("Payments already made",
        h("p", { class: "section-lede", text: "Money members have already given back is applied before the final balance." }),
        h("ul", { class: "payments" }, paymentNodes)
      ));
    }

    // ---- not counted ------------------------------------------------------
    var notCounted = extraction.not_counted || [];
    if (notCounted.length) {
      var notCountedNodes = notCounted.map(function (entry) {
        return h("li", { class: "notcounted-item" },
          h("p", { class: "notcounted-reason", text: entry.reason }),
          h("blockquote", { class: "quote" },
            h("span", { class: "quote-label", text: "Left out" }),
            h("span", { text: entry.quote })
          )
        );
      });
      body.appendChild(section("Left out on purpose",
        h("p", { class: "section-lede", text: "These lines were deliberately not counted. They are listed here so nothing disappears silently." }),
        h("ul", { class: "notcounted" }, notCountedNodes)
      ));
    }

    // ---- assumptions ------------------------------------------------------
    var assumptions = extraction.assumptions || [];
    if (assumptions.length) {
      body.appendChild(section("Provisional assumptions",
        h("ul", { class: "assumptions" }, assumptions.map(function (text) { return h("li", { text: text }); }))
      ));
    }

    // ---- warnings ---------------------------------------------------------
    var warnings = extraction.warnings || [];
    if (warnings.length) {
      body.appendChild(h("section", { class: "card-section" },
        h("div", { class: "warning-box" },
          h("h3", { text: "Warnings" }),
          h("ul", { class: "warning-list" }, warnings.map(function (text) { return h("li", { text: text }); }))
        )
      ));
    }

    // ---- checks -----------------------------------------------------------
    var checks = ledger.checks || [];
    if (checks.length) {
      body.appendChild(section("Audit checks",
        h("ul", { class: "checks" }, checks.map(function (check) {
          return h("li", { class: "check " + (check.ok ? "check-ok" : "check-bad") },
            h("span", { class: "check-icon", "aria-hidden": "true", text: check.ok ? "✓" : "✕" }),
            h("span", { class: "check-label", text: check.label + (check.ok ? " — passed" : " — failed") }),
            h("span", { class: "check-detail", text: check.detail })
          );
        }))
      ));
    }

    root.appendChild(body);

    // ---- footer -----------------------------------------------------------
    var meta = card.meta || {};
    var metaParts = ["Reader: " + modeLabel(card.mode)];
    if (meta.prompt_version) metaParts.push("prompt " + meta.prompt_version);
    if (isLlm && meta.attempts) metaParts.push(meta.attempts + " attempt" + (meta.attempts === 1 ? "" : "s") + (meta.repaired ? " (one repair)" : ""));
    if (typeof meta.latency_ms === "number") metaParts.push(meta.latency_ms + " ms");
    if (card.generated_at) metaParts.push("generated " + card.generated_at);

    var copyMessage = h("p", { class: "copy-message", role: "status", hidden: true });
    state.copyMessageEl = copyMessage;
    var summaryBox = h("div", { class: "summary-box", hidden: true });
    state.summaryBoxEl = summaryBox;

    var foot = h("div", { class: "card-foot" },
      h("p", { class: "card-meta", text: metaParts.join(" · ") }),
      h("div", { class: "card-actions" },
        h("button", { type: "button", class: "btn btn-secondary", text: "Copy neutral summary", onclick: onCopy }),
        h("button", { type: "button", class: "btn btn-ghost", text: "Start over", onclick: function () { resetAll(true); } })
      ),
      copyMessage,
      summaryBox,
      h("p", { class: "card-disclaimer", text: "Nothing on this card was sent to anyone. “Clear by” is your group’s own checkpoint, not a deadline ClearBy enforces." })
    );
    root.appendChild(foot);

    els.resultCard.appendChild(root);
    announceCard(card);
    focusHeading(root.querySelector(".card-title"));
  }

  function announceCard(card) {
    var msg;
    if (card.status === "ready") {
      msg = "Clarity card ready — nothing is left open.";
    } else if (card.status === "draft") {
      var count = (card.questions || []).length;
      msg = count
        ? "Draft card ready — " + count + " open " + plural(count, "question") + " to answer. The balance below is provisional until then."
        : "Draft card ready — one or more lines are waiting for a payer and are not counted yet.";
    } else {
      msg = "Nothing to balance in this note yet.";
    }
    var sent = card.answers_sent || 0;
    if (sent > 0) {
      var applied = card.answers_applied || 0;
      if (card.mode && card.mode.is_llm) {
        msg = "Answers applied. " + msg;
      } else if (applied === 0) {
        msg = "That typed answer didn’t match one of the listed options, so nothing changed. See the warnings on the card.";
      } else if (applied < sent) {
        msg = applied + " of " + sent + " answers applied; the rest didn’t match a listed option. " + msg;
      } else {
        msg = "Answer applied. " + msg;
      }
    }
    setResultStatus(msg, false);
  }

  // ------------------------------------------------------------------ summary / copy
  function buildSummary(card) {
    var ledger = card.ledger || {};
    var lines = [];
    lines.push("ClearBy clarity card — for your own records. ClearBy never sends this to anyone.");
    lines.push("Status: " + (STATUS_LABELS[card.status] || card.status));
    lines.push("Reader: " + modeLabel(card.mode) + (card.mode && card.mode.is_llm && card.mode.model ? " (model " + card.mode.model + ")" : ""));
    var clearing = card.clearing || {};
    if (clearing.date) {
      lines.push("Clear by: " + clearing.date_display + " (" + clearing.norm_label + ")");
    } else {
      lines.push("Clear by: no clearing norm chosen");
    }
    lines.push("");
    lines.push("What the note says: " + ((card.extraction && card.extraction.notes) || ""));

    if (card.status === "empty") {
      lines.push("");
      lines.push("Balances: none — nothing was counted from this note.");
    } else {
      lines.push("");
      lines.push("Balances (each: paid − share + sent − received, in whole paise):");
      (ledger.balances || []).forEach(function (b) {
        var line = "- " + b.member + ": " + b.status_label + (b.net_paise === 0 ? "" : " " + b.net_display);
        line += " [paid " + b.paid_display + ", share " + b.share_display;
        if (b.sent_paise) line += ", sent " + b.sent_display;
        if (b.received_paise) line += ", received " + b.received_display;
        line += "]";
        lines.push(line);
      });
      var transfers = ledger.transfers || [];
      lines.push("");
      if (transfers.length) {
        lines.push("Suggested netting — one option only; nothing has been sent, requested or scheduled:");
        transfers.forEach(function (t) { lines.push("- " + t.from + " → " + t.to + ": " + t.display); });
      } else {
        lines.push("Suggested netting: none needed.");
      }
    }

    var questions = card.questions || [];
    if (questions.length) {
      lines.push("");
      lines.push("Open questions (balance is provisional until answered):");
      questions.forEach(function (q) { lines.push("- " + q.question); });
    }
    var assumptions = (card.extraction && card.extraction.assumptions) || [];
    if (assumptions.length) {
      lines.push("");
      lines.push("Provisional assumptions:");
      assumptions.forEach(function (text) { lines.push("- " + text); });
    }
    var notCounted = (card.extraction && card.extraction.not_counted) || [];
    if (notCounted.length) {
      lines.push("");
      lines.push("Left out on purpose:");
      notCounted.forEach(function (entry) { lines.push("- " + entry.reason); });
    }
    var warnings = (card.extraction && card.extraction.warnings) || [];
    if (warnings.length) {
      lines.push("");
      lines.push("Warnings:");
      warnings.forEach(function (text) { lines.push("- " + text); });
    }
    lines.push("");
    lines.push("ClearBy does not move money, send requests, schedule reminders or contact anyone.");
    return lines.join("\n");
  }

  function showSummaryBox(text) {
    if (!state.summaryBoxEl) return null;
    clear(state.summaryBoxEl);
    var labelId = "summaryLabel";
    var textarea = h("textarea", {
      class: "summary-text", id: "summaryText", readonly: true, rows: "10", spellcheck: "false",
      "aria-labelledby": labelId
    });
    textarea.value = text;
    state.summaryBoxEl.appendChild(h("label", { id: labelId, for: "summaryText", text: "Neutral summary — for your own records; ClearBy never sends it" }));
    state.summaryBoxEl.appendChild(textarea);
    state.summaryBoxEl.hidden = false;
    return textarea;
  }

  function setCopyMessage(text, isError) {
    if (!state.copyMessageEl) return;
    state.copyMessageEl.textContent = text;
    state.copyMessageEl.classList.toggle("is-error", !!isError);
    state.copyMessageEl.hidden = false;
  }

  function onCopy() {
    if (!state.card || state.busy) return;
    var text = buildSummary(state.card);
    var done = function (ok) {
      if (ok) {
        setCopyMessage("Copied — for your own records only. ClearBy never sends it.", false);
        setResultStatus("Summary copied — for your own records only. ClearBy never sends it.", false);
      } else {
        var textarea = showSummaryBox(text);
        setCopyMessage("Your browser blocked copying automatically. The summary is shown below — select it and copy it yourself.", true);
        setResultStatus("Copy blocked by the browser. The summary is shown below for you to copy.", true);
        if (textarea) { textarea.focus(); textarea.select(); }
      }
    };
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { fallbackCopy(text, done); });
    } else {
      fallbackCopy(text, done);
    }
  }

  function fallbackCopy(text, done) {
    var ok = false;
    try {
      var textarea = showSummaryBox(text);
      if (textarea) {
        textarea.focus();
        textarea.select();
        ok = document.execCommand("copy");
      }
    } catch (err) {
      ok = false;
    }
    done(!!ok);
  }

  // ------------------------------------------------------------------ reset / prompt
  function resetAll(clearForm) {
    if (state.busy) return;
    if (clearForm) {
      els.noteInput.value = "";
      els.customDate.value = "";
      updateCounter();
      hideFormMessage();
    }
    state.card = null;
    state.snapshot = null;
    state.questionInputs = [];
    state.applyMessageEl = null;
    state.copyMessageEl = null;
    state.summaryBoxEl = null;
    clear(els.resultCard);
    els.resultCard.appendChild(placeholderTemplate.cloneNode(true));
    setResultStatus("", false);
    if (clearForm) els.noteInput.focus();
  }

  function loadPrompt() {
    if (state.promptLoaded) return;
    els.promptMeta.textContent = "Loading the system prompt…";
    fetch("/api/prompt", { headers: { "Accept": "application/json" } })
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        if (!data || !data.ok || typeof data.system_prompt !== "string") throw new Error("bad payload");
        state.promptLoaded = true;
        els.promptText.textContent = data.system_prompt;
        var prefix = state.meta && state.meta.provider && !state.meta.provider.is_llm
          ? "The offline demo parser is active, so this prompt is not being sent to any model right now. "
          : "";
        els.promptMeta.textContent = prefix + "Prompt version " + data.version + " · SHA-256 " + data.sha256 + " · " +
          formatCount(data.system_prompt.length) + " characters. This is the exact system message; your note, the clearing norm, the schema and any answers travel in the user message.";
      })
      .catch(function () {
        els.promptMeta.textContent = "Could not load the prompt right now. Open /api/prompt directly to see it.";
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
