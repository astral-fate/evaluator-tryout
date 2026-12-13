/* Evaluator Tryout: client-side test runner and scorer. No server, no tracking. */
(function () {
  "use strict";
  const ITEMS = window.TRYOUT_ITEMS;
  const QS = ["funded", "complete"];
  const BASE = { base_rate: "Historical base rate", word_count: "Proposal length model", llm: "LLM (Qwen 3.8 27B), raw", llm_recal: "LLM, recalibrated" };
  const STORE = "evaluator-tryout-v1";
  const $ = (id) => document.getElementById(id);

  let state = load() || { alias: "", n: 0, idx: 0, answers: {} };

  function load() { try { return JSON.parse(localStorage.getItem(STORE)); } catch (e) { return null; } }
  function save() { localStorage.setItem(STORE, JSON.stringify(state)); }
  function show(id) { ["intro", "item", "results"].forEach((s) => $(s).classList.toggle("hidden", s !== id)); window.scrollTo(0, 0); }
  function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
  function money(x) { return "$" + Math.round(x).toLocaleString("en-US"); }
  function pct(x) { return Math.round(x * 100) + "%"; }

  /* Minimal, safe markdown: escape first, then headings, lists, bold, italics, links. */
  function md(src) {
    const lines = esc(String(src).replace(/\\([#\-*_>\[\]()+.!`~|])/g, "$1")).split(/\r?\n/);
    let html = "", inList = false;
    const inline = (t) => t
      .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
      .replace(/(^|\W)\*(?!\s)(.+?)\*(?=\W|$)/g, "$1<i>$2</i>")
      .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    for (const raw of lines) {
      const l = raw.trim().replace(/^\*\*(#{1,6})\s*(.*?)\*\*$/, "$1 $2");
      const li = l.match(/^([-*+]|\d+\.)\s+(.*)/);
      if (li) { if (!inList) { html += "<ul>"; inList = true; } html += "<li>" + inline(li[2]) + "</li>"; continue; }
      if (inList) { html += "</ul>"; inList = false; }
      const h = l.match(/^(#{1,6})\s+(.*)/);
      if (h) html += "<h4>" + inline(h[2]) + "</h4>";
      else if (l) html += "<p>" + inline(l) + "</p>";
    }
    return html + (inList ? "</ul>" : "");
  }

  function brier(pred, items) {
    let s = 0, k = 0;
    items.forEach((it) => QS.forEach((q) => { s += Math.pow(pred(it, q) - it.outcomes[q], 2); k++; }));
    return k ? s / k : NaN;
  }

  /* ---------- Intro ---------- */
  function renderIntro() {
    const rows = Object.keys(BASE).map((m) => {
      const b = brier((it, q) => it.baselines[m][q], ITEMS);
      return `<div class="mt-row"><span>${BASE[m]}</span><b>${b.toFixed(3)}</b></div>`;
    });
    $("intro-baselines").innerHTML = rows.join("");
    $("alias").value = state.alias || "";
    const answered = Object.keys(state.answers).length;
    if (state.n && answered && answered < state.n) {
      $("resume-note").innerHTML = `You have a tryout in progress (${answered} of ${state.n} answered). <button class="link" id="resume">Resume it</button>`;
      $("resume").onclick = () => { show("item"); renderItem(); };
    }
    document.querySelectorAll(".start-buttons .btn").forEach((b) => {
      b.onclick = () => {
        state = { alias: $("alias").value.trim(), n: +b.dataset.n, idx: 0, answers: {}, started: new Date().toISOString() };
        save(); show("item"); renderItem();
      };
    });
  }

  /* ---------- Item ---------- */
  function current() { return ITEMS[state.idx]; }
  function renderItem() {
    const it = current();
    $("progress-fill").style.width = (100 * state.idx / state.n) + "%";
    $("counter").textContent = `Proposal ${state.idx + 1} of ${state.n}`;
    $("p-meta").innerHTML = `<span>Posted ${esc(it.created_at)}</span><span>Goal ${money(it.funding_goal)}</span><span>Minimum ${money(it.min_funding)}</span>`;
    $("p-title").textContent = it.title;
    $("p-blurb").textContent = it.blurb;
    $("p-desc").innerHTML = md(it.description || "(no description)");
    $("p-desc").scrollTop = 0;
    const a = state.answers[it.id] || { funded: 50, complete: 25, note: "" };
    setSlider("funded", a.funded); setSlider("complete", a.complete); $("q-note").value = a.note || "";
    $("prev").disabled = state.idx === 0;
    $("next").textContent = state.idx === state.n - 1 ? "See my score" : "Next";
  }
  function setSlider(q, v) { $("q-" + q).value = v; $("o-" + q).textContent = v + "%"; }
  function record() {
    const it = current();
    state.answers[it.id] = { funded: +$("q-funded").value, complete: +$("q-complete").value, note: $("q-note").value.trim() };
    save();
  }
  $("q-funded").oninput = (e) => {
    setSlider("funded", e.target.value);
    if (+$("q-complete").value > +e.target.value) setSlider("complete", e.target.value);
  };
  $("q-complete").oninput = (e) => {
    const v = Math.min(+e.target.value, +$("q-funded").value);
    setSlider("complete", v);
  };
  $("next").onclick = () => {
    record();
    if (state.idx < state.n - 1) { state.idx++; save(); renderItem(); } else finish();
  };
  $("prev").onclick = () => { record(); if (state.idx > 0) { state.idx--; save(); renderItem(); } };
  $("finish-early").onclick = () => { record(); finish(); };

  /* ---------- Results ---------- */
  function finish() {
    state.finished = new Date().toISOString(); save();
    show("results"); renderResults();
  }

  function renderResults() {
    const done = ITEMS.filter((it) => state.answers[it.id]);
    const you = (it, q) => state.answers[it.id][q] / 100;
    const bYou = brier(you, done);
    const bs = {}; Object.keys(BASE).forEach((m) => { bs[m] = brier((it, q) => it.baselines[m][q], done); });
    const skill = 1 - bYou / bs.base_rate;
    const best = Math.min(...Object.values(bs));
    const beat = bYou < best;
    const beatCheap = bYou < Math.min(bs.base_rate, bs.word_count, bs.llm);

    $("r-head").textContent = (state.alias ? state.alias + ": " : "") + (beat ? "you beat every baseline, including the recalibrated LLM" : beatCheap ? "you beat the base rate and the raw LLM" : "the baselines are still ahead");
    $("r-lede").textContent = `Scored on ${done.length} proposal${done.length === 1 ? "" : "s"} and ${done.length * 2} forecasts. ` +
      (beat ? "On these proposals your judgement added information that even a recalibrated LLM did not have. That is the signal a funder is looking for. "
            : beatCheap ? "You add judgement beyond the obvious shortcuts; the recalibrated LLM is the next bar. "
            : "That is the usual first result. The point of a tryout is to see where your calls went wrong, then try a fresh set.") +
      (done.length < 12 ? " With fewer than 12 proposals the score is noisy; treat it as a first signal, not a verdict." : "");

    $("score-row").innerHTML = [
      tile("Your Brier score", bYou.toFixed(3), "lower is better · 0 is perfect"),
      tile("Skill vs base rate", (skill >= 0 ? "+" : "") + Math.round(skill * 100) + "%", "error reduction vs always guessing 46% / 22%"),
      tile("Proposals scored", String(done.length), `${state.n} in this tryout`),
    ].join("");

    const all = [["You", bYou, true]].concat(Object.keys(BASE).map((m) => [BASE[m], bs[m], false]));
    const max = Math.max(...all.map((r) => r[1]), 0.3);
    $("compare").innerHTML = all.sort((a, b) => a[1] - b[1]).map(([n, v, me]) =>
      `<div class="cmp-row${me ? " me" : ""}"><span class="cmp-name">${esc(n)}</span><div class="cmp-track"><div class="cmp-fill" style="width:${(100 * v / max).toFixed(1)}%"></div></div><b>${v.toFixed(3)}</b></div>`).join("");

    // Calibration bins
    const bins = [[0, 0.2], [0.2, 0.4], [0.4, 0.6], [0.6, 0.8], [0.8, 1.01]];
    const pts = []; done.forEach((it) => QS.forEach((q) => pts.push([you(it, q), it.outcomes[q]])));
    $("calib").innerHTML = `<div class="cal-head"><span>You said</span><span>Forecasts</span><span>Happened</span><span></span></div>` + bins.map(([lo, hi]) => {
      const inb = pts.filter(([p]) => p >= lo && p < hi);
      if (!inb.length) return `<div class="cal-row empty"><span>${Math.round(lo * 100)}–${Math.min(100, Math.round(hi * 100))}%</span><span>0</span><span>–</span><span></span></div>`;
      const mean = inb.reduce((s, x) => s + x[0], 0) / inb.length, obs = inb.reduce((s, x) => s + x[1], 0) / inb.length;
      const gap = obs - mean, verdict = Math.abs(gap) < 0.15 ? "well calibrated" : gap > 0 ? "too cautious" : "too confident";
      return `<div class="cal-row"><span>${Math.round(lo * 100)}–${Math.min(100, Math.round(hi * 100))}% (avg ${pct(mean)})</span><span>${inb.length}</span><span>${pct(obs)}</span><span class="v ${verdict.replace(/ /g, "-")}">${verdict}</span></div>`;
    }).join("");

    $("reveal").innerHTML = done.map((it) => {
      const a = state.answers[it.id];
      const chip = (q, label) => `<span class="chip ${it.outcomes[q] ? "yes" : "no"}">${label}: ${it.outcomes[q] ? "yes" : "no"}</span>`;
      return `<div class="rv">
        <div class="rv-title"><a href="https://manifund.org/projects/${encodeURIComponent(it.slug)}" target="_blank" rel="noopener">${esc(it.title)}</a></div>
        <div class="rv-chips">${chip("funded", "Funded")}${chip("complete", "Completed")}<span class="raised">raised ${money(it.raised_usd)} of ${money(it.funding_goal)}</span></div>
        <div class="rv-grid"><span></span><span>Funded</span><span>Completed</span>
          <span>You</span><span>${a.funded}%</span><span>${a.complete}%</span>
          <span>LLM</span><span>${pct(it.baselines.llm.funded)}</span><span>${pct(it.baselines.llm.complete)}</span></div>
        ${a.note ? `<div class="rv-note">“${esc(a.note)}”</div>` : ""}
      </div>`;
    }).join("");

    const card = {
      tryout: "Evaluator Tryout v1 (Manifund 2023–2025, AI safety and governance)",
      alias: state.alias || null, started: state.started, finished: state.finished,
      n_proposals: done.length, n_forecasts: done.length * 2,
      brier: +bYou.toFixed(4), skill_vs_base_rate: +skill.toFixed(4),
      baselines_same_items: Object.fromEntries(Object.entries(bs).map(([k, v]) => [k, +v.toFixed(4)])),
      forecasts: done.map((it) => ({ manifund_slug: it.slug, funded: state.answers[it.id].funded / 100, complete: state.answers[it.id].complete / 100, note: state.answers[it.id].note || null, outcome: it.outcomes })),
    };
    $("download").onclick = () => {
      const blob = new Blob([JSON.stringify(card, null, 1)], { type: "application/json" });
      const a = document.createElement("a"); a.href = URL.createObjectURL(blob);
      a.download = "calibration-card" + (state.alias ? "-" + state.alias.replace(/\W+/g, "_") : "") + ".json"; a.click();
    };
    $("copy").onclick = () => {
      const txt = `Evaluator Tryout result${state.alias ? " for " + state.alias : ""}: Brier ${bYou.toFixed(3)} on ${done.length} past Manifund proposals (${done.length * 2} forecasts), skill ${(skill * 100).toFixed(0)}% vs base rate. Same items: base rate ${bs.base_rate.toFixed(3)}, length model ${bs.word_count.toFixed(3)}, raw LLM ${bs.llm.toFixed(3)}, recalibrated LLM ${bs.llm_recal.toFixed(3)}.`;
      navigator.clipboard.writeText(txt).then(() => { $("copy").textContent = "Copied"; setTimeout(() => { $("copy").textContent = "Copy summary for a funder"; }, 1500); });
    };
    $("restart").onclick = () => { localStorage.removeItem(STORE); state = { alias: "", n: 0, idx: 0, answers: {} }; renderIntro(); show("intro"); };
  }

  function tile(label, value, sub) { return `<div class="tile"><div class="t-label">${label}</div><div class="t-value">${value}</div><div class="t-sub">${sub}</div></div>`; }

  renderIntro();
  if (state.finished && Object.keys(state.answers).length) { show("results"); renderResults(); }
})();
