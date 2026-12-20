// Rongorongo Lab: every number comes from data/*.json (built by site/build.py from results/).

const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x) => `${Math.round(x * 100)}%`;
const fmt = (x, d = 0) => Number(x).toLocaleString("en-GB", { maximumFractionDigits: d, minimumFractionDigits: d }).replace(/^-/, "−");
const GAP = "<gap>";
const SCOPE_TEXT = { "different tablets": "different tablets", "parallel texts": "copies of the same text", "same tablet": "the same tablet" };
const SCOPE_NOTE = { "different tablets": ", not only on copies of one text", "parallel texts": ", which are copies of the same text", "same tablet": ", repeated within that tablet" };
const DIR_TEXT = { horizontal: "along the lines", vertical: "between lines", vertical_found_horizontally: "between lines, also found along a line" };

const state = {
  version: "clean", corpus: "all_tablets",
  dir: "horizontal", len: "all", scope: "different tablets", sort: "long", q: "", limit: 60,
  selected: null, tablet: "A", tabVersion: "clean", showRuns: true,
};
let LAB = null;
const cache = {};

/* ---------- data ---------- */

function list(names) {
  if (names.length < 2) return names.join("");
  return `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`;
}

function prep(d) {
  const sides = {};
  for (const lid of Object.keys(d.lines)) {
    const m = lid.match(/^([A-Z])([a-z])(\d+)$/);
    (sides[m[1] + m[2]] ||= []).push([+m[3], lid]);
  }
  d.sideSeq = {};
  d.flat = {};
  for (const [side, arr] of Object.entries(sides)) {
    arr.sort((a, b) => a[0] - b[0]);
    const seq = [];
    for (const [, lid] of arr) d.lines[lid].forEach((_, i) => seq.push([lid, i]));
    seq.forEach(([lid, i], j) => { d.flat[`${lid}:${i}`] = [side, j]; });
    d.sideSeq[side] = seq;
  }
  d.vxh = d.vertical_found_horizontally.map((x) => {
    const all = [...x.vertical_at, ...x.horizontal_at];
    const tabs = [...new Set(all.map((a) => a[0]))].sort();
    return { n: x.n, glyphs: x.glyphs, count: all.length, at: x.vertical_at, hat: x.horizontal_at, tablets: tabs,
             scope: tabs.length === 1 ? "same tablet" : "different tablets" };
  });
  return d;
}

function loadSeq(v) {
  cache[v] ||= fetch(`data/sequences-${v}.json`).then((r) => r.json()).then(prep);
  return cache[v];
}

function hPos(d, at, n) {
  const f = d.flat[at];
  if (!f) return [];
  return d.sideSeq[f[0]].slice(f[1], f[1] + n).map(([lid, i]) => `${lid}:${i}`);
}

function vPos(d, at, n) {
  const out = [at];
  let cur = at;
  for (let k = 1; k < n && cur; k++) { cur = d.vertical_links[cur]; if (cur) out.push(cur); }
  return out;
}

const glyph = (g) => (g === GAP ? '<span class="gap" title="damaged or unreadable">?</span>' : esc(g));
const tabName = (t) => `${t} (${LAB.tablets[t] || ""})`;
const lineLabel = (at) => { const [lid, i] = at.split(":"); return `line ${lid}, sign ${+i + 1}`; };

/* ---------- hero ---------- */

async function hero() {
  const d = await loadSeq("clean");
  const line = "Aa1";
  const covered = new Set();
  for (const x of d.horizontal) {
    if (!x.maximal || x.n < 3) continue;
    for (const at of x.at) for (const p of hPos(d, at, x.n)) if (p.startsWith(`${line}:`)) covered.add(+p.split(":")[1]);
  }
  let html = "", open = false, k = 0;
  d.lines[line].forEach((g, i) => {
    const c = covered.has(i);
    if (c && !open) { html += `<mark style="--i:${k++}">`; open = true; }
    if (!c && open) { html += "</mark> "; open = false; }
    html += `<span class="s">${glyph(g)}</span> `;
  });
  if (open) html += "</mark>";
  $("#ribbon").innerHTML = html;
}

/* ---------- summary and answers ---------- */

function shortAnswer() {
  const r = LAB.recurrence.versions.clean.all_tablets;
  const cross = r.top_cross_tablet[0];
  $("#short").innerHTML = `<b>The language comparison is inconclusive.</b> A Polynesian lean shows up in
    some versions of the transcription and disappears in others, so it is not reliable. The clearest fact is that the
    tablets repeat runs of signs far more often than chance. Copies of the same text share runs of up to
    ${r.horizontal.longest} signs, and tablets that are not copies share runs of up to ${cross.n}.${LAB.h4 ? ` Single signs
    also come back close together far more than chance. The repetition measures in H4 do not single out a language family. The cause remains open.` : ""}`;
}

function answers() {
  const A = LAB.claude.testA.versions, cd = LAB.codex_deltas;
  const maxSA = Math.max(...Object.values(A).map((v) => v.group_share.south_american));
  const blendWins = Object.values(cd).flatMap((u) => Object.values(u)).filter((x) => x.blend_gain > 0 && x.blend_p < 0.05).length;
  const blendTotal = Object.values(cd).flatMap((u) => Object.values(u)).length;
  const r = LAB.recurrence.versions;
  const cross = r.clean.all_tablets.top_cross_tablet[0].n;
  const tb = LAB.claude.benchmark.testB;
  const lolos = Object.values(tb).flatMap((c) => [c.zgain_group_ok_lolo?.mean, c.zgain_groupmean_ok_lolo?.mean]).filter((x) => x != null);
  const noRepSA = A.clean.without_repetition;
  const rows = [
    ["Does it look like a South American language?", "No reliable match in these tests.",
     `Claude's Test A gave South American languages ${pct(maxSA)} of the vote in all three transcriptions. With the
      repetition measures left out, the clean transcription gave them ${pct(noRepSA.south_american)}, but the control
      languages got more (${pct(noRepSA.control)}) and the other two transcriptions do not repeat it.
      Codex's letter-level test did put South American languages closer than Polynesian ones, but the control
      languages (Finnish, Basque, Turkish, Japanese) were just as close, so that is not a South American signal.`,
     "Found by Claude and by Codex, separately."],
    ["Does it look Polynesian?", "Sometimes, not reliably.",
     `Claude's Test A votes Polynesian (${pct(A.raw.group_share.polynesian)}, ${pct(A.clean.group_share.polynesian)} and
      ${pct(A.simple.group_share.polynesian)} in the raw, clean and simple transcriptions). But the tablets look less like
      a language than any real language sample does, and without the repetition measures the vote changes from one
      transcription to the next. Codex leans Polynesian in the clean and simple transcriptions, not in the raw one.${LAB.h4 ? `
      Test H4 then found that the repetition measures behind Claude's vote do not point to any language family
      (<a href="#why">see below</a>).` : ""}`,
     "Found by Claude and by Codex, separately. Both call it inconclusive."],
    ["Is it a mix of both?", "No evidence.",
     `Codex's mixture model fitted better than a single language family in ${blendWins} of ${blendTotal} comparisons.
      Claude's own mixture test (Test C) is not built yet.`,
     "Found by Codex. Not yet checked by Claude."],
    ["What stands out?", "Repetition.",
     `Runs of four or more signs come back far more often than in shuffled text, in every transcription, even with
      copied texts left out. Tablets that are not copies of each other share runs of up to ${cross} signs. The estimated vertical alignments show no consistent excess over chance.${LAB.h4 ? ' <a href="#why">See how Claude tested the calendar and genre explanations.</a>' : ''}`,
     "Found by Claude. Not yet checked by Codex."],
    ["Can the decipherment test tell language families apart?", "Not yet.",
     `On languages it was not built from, Claude's Test B picked the right family between ${pct(Math.min(...lolos))}
      and ${pct(Math.max(...lolos))} of the time, depending on the setup, where guessing gives 33%. So its Rongorongo
      result is not used as evidence.`,
     "Found by Claude."],
  ];
  $("#answer-list").innerHTML = rows.map(([q, a, why, who]) => `
    <div class="answer"><div class="q">${q}</div><div class="a">${a}</div>
      <div class="why">${why}<span class="who">${who}</span></div></div>`).join("");
}

/* ---------- duel ---------- */

function duel() {
  const s = LAB.scoreboard;
  const total = s.duels.survived + s.duels.broken + s.duels.disputed;
  const mid = total === 0
    ? "No completed duels are recorded in this snapshot."
    : `${total} duel${total === 1 ? "" : "s"}: ${s.duels.survived} survived, ${s.duels.broken} broken, ${s.duels.disputed} waiting for a human.`;
  $("#score").innerHTML = `
    <div class="side claude"><span class="pts">${s.points.claude}</span><span class="name">Claude</span><span class="role">Lead researcher</span></div>
    <p class="mid">${mid}</p>
    <div class="side right codex"><span class="pts">${s.points.codex}</span><span class="name">Codex</span><span class="role">Engineer and reviewer</span></div>`;

  const A = LAB.claude.testA.versions, B = LAB.claude.benchmark.testA.distorted.group_ok_lolo;
  const row = (v, g) => `<tr><td>${v}</td><td>${pct(g.polynesian)}</td><td>${pct(g.south_american)}</td><td>${pct(g.control)}</td></tr>`;
  const head = `<tr><th>Transcription</th><th>Polynesian</th><th>South American</th><th>Control</th></tr>`;
  const cl = `
    <div class="col claude">
      <h4><span class="agent claude"><span>Claude</span></span></h4>
      <p>Test A measures 15 patterns (how often signs repeat, how predictable the next sign is) in samples of the
        tablets and finds the most similar known languages. Each sample votes.</p>
      <table class="nums"><caption>Share of the vote</caption>${head}${["raw", "clean", "simple"].map((v) => row(v, A[v].group_share)).join("")}</table>
      <table class="nums"><caption>Same, without the four repetition measures</caption>${head}${["raw", "clean", "simple"].map((v) => row(v, A[v].without_repetition)).join("")}</table>
      <p>Validation: on disguised languages it had never seen, it named the right family ${pct(B.mean)} of the time
        (95% range ${pct(B.ci95[0])} to ${pct(B.ci95[1])}).</p>
    </div>`;
  const cd = LAB.codex_deltas.syllable || {};
  const U = LAB.codex?.units?.syllable;
  const drow = (v) => cd[v] ? `<tr><td>${v}</td><td>${cd[v].delta > 0 ? "+" : ""}${fmt(cd[v].delta, 2)}</td><td>${fmt(cd[v].ci95[0], 2)} to ${fmt(cd[v].ci95[1], 2)}</td></tr>` : "";
  const cx = LAB.codex ? `
    <div class="col codex">
      <h4><span class="agent codex"><span>Codex</span></span></h4>
      <p>Cuts the text into syllable-like pieces and compares a profile of how they recur with Polynesian and South
        American reference groups. Above zero means closer to Polynesian, below zero closer to South American.</p>
      <table class="nums"><caption>Difference in distance, with 95% range</caption>
        <tr><th>Transcription</th><th>Difference</th><th>95% range</th></tr>${["raw", "clean", "simple"].map(drow).join("")}</table>
      <p>Verdict: <span class="verdict">${esc(U.verdict.status)}</span> ${esc(U.verdict.reasons.join(" "))}</p>
      <p>Validation: on languages left out of its references, it named the right family ${pct(+U.benchmark.unseen)} of
        the time (balanced across families).</p>
    </div>` : `<div class="col codex"><h4>Codex</h4><p>Codex's results are not available in this build.</p></div>`;
  $("#sides").innerHTML = cl + cx + `<div class="agree"><p><b>Where they agree:</b> neither finds a South American
    signal, and both see a Polynesian lean that depends on the transcription. Both call the main question open.</p></div>`;

  const ma = LAB.codex?.metric_audit, la = LAB.codex?.loader_audit;
  let html = "";
  if (ma) {
    const maxErr = Math.max(...Object.values(ma.maxAbsError));
    html += `<div class="catch"><div class="what">The two calculations agree</div><div><p>Codex recomputed all 15 of
      Claude's Test A measures with its own code on ${ma.samples} samples. They agree: the largest difference is
      ${maxErr.toExponential(1)}, which is rounding noise.</p></div></div>`;
  }
  if (la) {
    const diffs = la.raw.differences;
    html += `<div class="catch"><div class="what">${diffs.length} reading differences</div><div><p>Codex read the raw
      transcription with its own reader and found ${diffs.length} places, out of ${fmt(la.raw.positions)}, where Claude's
      reader does something different: damaged or uncertain signs that Claude keeps and Codex treats as gaps, and sign
      numbers Claude does not pad to three digits. The clean and simple transcriptions match exactly. This is an open
      point against Claude for the next duel.</p>
      <details><summary>Show the ${diffs.length} places</summary><ul>${diffs.map((x) =>
        `<li>Line ${esc(x.line)}, sign ${x.position}: Claude reads <code>${esc(x.sibling)}</code>, Codex reads ${x.studio ? `<code>${esc(x.studio)}</code>` : "a gap"}</li>`).join("")}</ul></details>
      </div></div>`;
  }
  $("#catches").innerHTML = html || "<p>No checks recorded yet.</p>";
}

/* ---------- charts ---------- */

function chartSVG(rows, yMax, title) {
  const W = 520, H = 280, L = 46, R = 6, T = 12, Bm = 44;
  const pw = W - L - R, ph = H - T - Bm;
  const band = pw / rows.length;
  const ly = (v) => Math.log10(1 + v);
  const top = ly(yMax) + 0.12;
  const y = (v) => T + ph - (ly(v) / top) * ph;
  const ticks = [0, 1, 10, 100, 1000, 10000, 100000].filter((t) => ly(t) <= top);
  const cx = (i) => L + band * i + band / 2;
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(title)}">`;
  s += `<g class="grid">${ticks.map((t) => `<line x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}"/>`).join("")}</g>`;
  s += `<g class="axis">${ticks.map((t) => `<text x="${L - 8}" y="${y(t) + 4}" text-anchor="end">${fmt(t)}</text>`).join("")}`;
  s += `<text x="${L + pw / 2}" y="${H - 6}" text-anchor="middle">signs in a row</text></g>`;
  rows.forEach((r, i) => {
    const cw = Math.min(30, band * 0.62);
    const lo = y(r.null_ci95[0]), hi = y(r.null_ci95[1]);
    s += `<rect class="col-hi" x="${L + band * i}" y="${T}" width="${band}" height="${ph}"/>`;
    s += `<rect x="${cx(i) - cw / 2}" y="${Math.min(hi, lo - 6)}" width="${cw}" height="${Math.max(6, lo - hi)}" rx="3" fill="var(--chance)"/>`;
    s += `<line x1="${cx(i) - cw / 2}" x2="${cx(i) + cw / 2}" y1="${y(r.null_mean)}" y2="${y(r.null_mean)}" stroke="#7E837B" stroke-width="2"/>`;
    s += `<text class="lab" x="${cx(i)}" y="${T + ph + 18}" text-anchor="middle">${r.n}</text>`;
  });
  s += `<polyline points="${rows.map((r, i) => `${cx(i)},${y(r.observed)}`).join(" ")}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-linejoin="round"/>`;
  rows.forEach((r, i) => {
    s += `<circle cx="${cx(i)}" cy="${y(r.observed)}" r="5.5" fill="var(--ink)" stroke="var(--sheet)" stroke-width="2"/>`;
  });
  rows.forEach((r, i) => {
    s += `<rect class="hit" data-i="${i}" x="${L + band * i}" y="${T}" width="${band}" height="${ph + 24}"/>`;
  });
  return s + "</svg>";
}

function tipText(r) {
  const [lo, hi] = r.null_ci95;
  return `<b>${r.n} signs in a row</b><br>Found: ${fmt(r.observed)} different runs<br>Chance: ${fmt(r.null_mean, 1)}
    (95% of shuffles: ${fmt(lo)} to ${fmt(hi)})<br>p = ${fmt(r.p, 3)}`;
}

function bindTips(el, rows) {
  const tip = $("#tip");
  el.querySelectorAll(".hit").forEach((h) => {
    const r = rows[+h.dataset.i];
    const show = (e) => {
      el.querySelectorAll(".col-hi.on").forEach((c) => c.classList.remove("on"));
      el.querySelectorAll(".col-hi")[+h.dataset.i].classList.add("on");
      tip.innerHTML = tipText(r); tip.hidden = false;
      const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8);
      tip.style.left = `${x}px`; tip.style.top = `${e.clientY + 14}px`;
    };
    h.addEventListener("mousemove", show);
    h.addEventListener("mouseleave", () => { tip.hidden = true; el.querySelectorAll(".col-hi.on").forEach((c) => c.classList.remove("on")); });
  });
}

function charts() {
  const r = LAB.recurrence.versions[state.version][state.corpus];
  const cap = 12;
  const H = r.horizontal.vs_null.filter((x) => x.n <= cap);
  const V = r.vertical.vs_null.filter((x) => x.n <= cap);
  const yMax = Math.max(...H.map((x) => Math.max(x.observed, x.null_ci95[1])), ...V.map((x) => Math.max(x.observed, x.null_ci95[1])));
  const legend = `<div class="legend"><span><i class="sw obs"></i>Found in the tablets</span><span><i class="sw chance"></i>What chance gives (middle 95% of 200 shuffles; line = average)</span></div>`;
  $("#charts").innerHTML = `
    <div class="chart" id="ch-h"><h4>Along the lines</h4><p class="sub">Different runs that occur in two or more places (log scale)</p>${chartSVG(H, yMax, "Repeated runs along the lines, found versus chance")}</div>
    <div class="chart" id="ch-v"><h4>Between lines (estimated)</h4><p class="sub">Same scale. Up-and-down neighbours are estimated from positions.</p>${chartSVG(V, yMax, "Repeated runs between lines, found versus chance")}</div>
    <div style="grid-column:1/-1">${legend}</div>`;
  bindTips($("#ch-h"), H);
  bindTips($("#ch-v"), V);
  const longer = r.horizontal.longest > cap ? ` Runs along the lines go on up to ${r.horizontal.longest} signs; the table lists every length.` : "";
  $("#chart-note").textContent = `${fmt(r.tokens)} signs in this set. Where a dark dot sits above the grey zone, the tablets repeat that length more often than chance allows.${longer}`;
  const vb = Object.fromEntries(r.vertical.vs_null.map((x) => [x.n, x]));
  const rowsT = r.horizontal.vs_null.map((x) => {
    const v = vb[x.n];
    return `<tr><td>${x.n}</td><td>${fmt(x.observed)}</td><td>${fmt(x.null_mean, 1)}</td><td>${fmt(x.p, 3)}</td>
      <td>${v ? fmt(v.observed) : "-"}</td><td>${v ? fmt(v.null_mean, 1) : "-"}</td><td>${v ? fmt(v.p, 3) : "-"}</td></tr>`;
  }).join("");
  $("#chart-table").innerHTML = `<table class="nums"><tr><th>Signs in a row</th><th>Along lines: found</th><th>chance</th><th>p</th>
    <th>Between lines: found</th><th>chance</th><th>p</th></tr>${rowsT}</table>`;
}

/* ---------- run finder ---------- */

function items(d) {
  if (state.dir === "vertical_found_horizontally") return d.vxh;
  return d[state.dir];
}

function matches(x) {
  if (state.len !== "all" && (state.len === "7" ? x.n < 7 : x.n !== +state.len)) return false;
  if (state.scope !== "any" && x.scope !== state.scope) return false;
  if (state.q) {
    const q = state.q.trim();
    if (!x.glyphs.some((g) => g === q || (g.startsWith(q) && !/\d/.test(g[q.length] || "")))) return false;
  }
  return true;
}

async function runs() {
  const d = await loadSeq(state.version);
  const all = items(d).filter(matches);
  all.sort(state.sort === "long" ? (a, b) => b.n - a.n || b.count - a.count : (a, b) => b.count - a.count || b.n - a.n);
  const shown = all.slice(0, state.limit);
  const sel = state.selected;
  const rows = shown.map((x, i) => {
    const on = sel && sel.item === x;
    const meta = state.dir === "vertical_found_horizontally"
      ? `${x.at.length} place${x.at.length > 1 ? "s" : ""} between lines, ${x.hat.length} along a line, on tablets ${list(x.tablets)}`
      : `On ${x.tablets.length > 1 ? "tablets" : "tablet"} ${list(x.tablets)}${SCOPE_NOTE[x.scope]}`;
    return `<button class="run" data-i="${i}" aria-pressed="${on}"><span class="signs">${x.glyphs.map(esc).join("-")}</span>
      <span class="times">${x.count} places</span><span class="meta">${x.n} signs. ${meta}.</span></button>`;
  }).join("");
  const note = state.version === "raw" ? " Raw keeps every detail, so fewer runs match exactly." : "";
  $("#runs").innerHTML = `<p class="count">${fmt(all.length)} run${all.length === 1 ? "" : "s"} in the ${state.version}
    transcription, ${DIR_TEXT[state.dir]}.${note}</p>${rows || '<p class="hint">Nothing matches these filters.</p>'}
    ${all.length > state.limit ? `<button class="more" id="more">Show ${Math.min(60, all.length - state.limit)} more</button>` : ""}`;
  $("#runs").querySelectorAll(".run").forEach((b) => b.addEventListener("click", () => {
    state.selected = { item: shown[+b.dataset.i], dir: state.dir, version: state.version };
    runs(); places(); tabletView();
  }));
  $("#more")?.addEventListener("click", () => { state.limit += 60; runs(); });
}

function ctxHTML(d, at, n) {
  const f = d.flat[at];
  if (!f) return "";
  const seq = d.sideSeq[f[0]];
  const from = Math.max(0, f[1] - 6), to = Math.min(seq.length, f[1] + n + 6);
  let s = from > 0 ? "… " : "", prev = null;
  for (let k = from; k < to; k++) {
    const [lid, i] = seq[k];
    if (prev && prev !== lid) s += `<span class="br" title="the text continues on the next line">/ ${esc(lid)}</span> `;
    prev = lid;
    const g = glyph(d.lines[lid][i]);
    const inRun = k >= f[1] && k < f[1] + n;
    if (inRun && k === f[1]) s += "<mark>";
    s += g;
    s += inRun && k === f[1] + n - 1 ? "</mark> " : " ";
  }
  if (to < f[1] + n) s += "</mark>";
  return s + (to < seq.length ? "…" : "");
}

function chainHTML(d, at, n) {
  return vPos(d, at, n).map((p) => {
    const [lid, i] = p.split(":");
    return `<span>line ${esc(lid)}, sign ${+i + 1}: <b>${glyph(d.lines[lid][+i])}</b></span>`;
  }).join("");
}

async function places() {
  const sel = state.selected;
  if (!sel) return;
  const d = await loadSeq(sel.version);
  const x = sel.item;
  const blocks = [];
  const one = (at, kind) => {
    const tab = at[0];
    const body = kind === "v" ? `<div class="chain">${chainHTML(d, at, x.n)}</div>` : `<div class="ctx">${ctxHTML(d, at, x.n)}</div>`;
    return `<div class="place"><div class="where">Tablet ${esc(tabName(tab))}, ${esc(lineLabel(at))}${kind === "v" ? ", reading downwards" : ""}
      <a href="#tablets" data-tab="${tab}">see the tablet</a></div>${body}</div>`;
  };
  if (sel.dir === "horizontal") x.at.forEach((at) => blocks.push(one(at, "h")));
  else if (sel.dir === "vertical") x.at.forEach((at) => blocks.push(one(at, "v")));
  else { x.at.forEach((at) => blocks.push(one(at, "v"))); x.hat.forEach((at) => blocks.push(one(at, "h"))); }
  $("#places").innerHTML = `<h4>${x.glyphs.map(esc).join("-")}</h4>
    <p class="sum">${x.n} signs, ${x.count} places, ${DIR_TEXT[sel.dir]}, ${sel.version} transcription.</p>${blocks.join("")}`;
  $("#places").querySelectorAll("[data-tab]").forEach((a) => a.addEventListener("click", () => {
    state.tablet = a.dataset.tab; state.tabVersion = sel.version; tablets();
  }));
}

/* ---------- tablets ---------- */

function tablets() {
  $("#tablet-pick").innerHTML = Object.entries(LAB.tablets).map(([t, name]) =>
    `<button role="tab" aria-selected="${t === state.tablet}" data-t="${t}">${t} <span>${esc(name)}</span></button>`).join("");
  $("#tablet-pick").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => { state.tablet = b.dataset.t; tablets(); }));
  tabletView();
}

async function tabletView() {
  const t = state.tablet;
  const d = await loadSeq(state.tabVersion);
  const covered = new Set();
  if (state.showRuns) {
    for (const x of d.horizontal) {
      if (!x.maximal || x.n < 3 || x.scope !== "different tablets") continue;
      for (const at of x.at) if (at[0] === t) hPos(d, at, x.n).forEach((p) => covered.add(p));
    }
  }
  const sel = state.selected;
  const chosen = new Set();
  if (sel && sel.version === state.tabVersion) {
    const x = sel.item;
    const add = (at, f) => { if (at[0] === t) f(d, at, x.n).forEach((p) => chosen.add(p)); };
    if (sel.dir === "horizontal") x.at.forEach((at) => add(at, hPos));
    else if (sel.dir === "vertical") x.at.forEach((at) => add(at, vPos));
    else { x.at.forEach((at) => add(at, vPos)); x.hat.forEach((at) => add(at, hPos)); }
  }
  const mark = chosen.size ? chosen : covered;
  const photos = (LAB.photos[t] || []).map((p) => `
    <figure><img loading="lazy" alt="${esc(p.title)} (${p.kind})" src="https://commons.wikimedia.org/wiki/Special:FilePath/${encodeURIComponent(p.file)}?width=1000">
      <figcaption>${esc(p.title)}, ${p.kind}. ${esc(p.artist)}. <a href="${esc(p.license_url)}" rel="license noopener" target="_blank">${esc(p.license)}</a>,
      <a href="${esc(p.page)}" target="_blank" rel="noopener">Wikimedia Commons</a>.</figcaption></figure>`).join("");
  const bySide = {};
  for (const lid of Object.keys(d.lines)) if (lid[0] === t) (bySide[lid.slice(0, 2)] ||= []).push(lid);
  const sideName = { a: "Side a", b: "Side b", r: "Recto", v: "Verso" };
  const lines = Object.entries(bySide).map(([side, lids]) => {
    lids.sort((a, b) => +a.slice(2) - +b.slice(2));
    return `<h4 class="side-h">${sideName[side[1]] || side}</h4>` + lids.map((lid) => {
      let s = "", open = false;
      d.lines[lid].forEach((g, i) => {
        const c = mark.has(`${lid}:${i}`);
        if (c && !open) { s += "<mark>"; open = true; }
        if (!c && open) { s += "</mark> "; open = false; }
        s += `${glyph(g)} `;
      });
      if (open) s += "</mark>";
      return `<div class="tline"><span class="lid">${esc(lid)}</span><span class="gl">${s}</span></div>`;
    }).join("");
  }).join("");
  const what = chosen.size
    ? `Highlighted: the run <span class="code">${sel.item.glyphs.map(esc).join("-")}</span> you chose.`
    : state.showRuns ? "Highlighted: runs of three or more signs that also occur on a tablet that is not a copy of this one." : "";
  $("#tablet-view").innerHTML = `
    <h3>Tablet ${esc(tabName(t))}</h3>
    ${photos ? `<div class="photos">${photos}</div>` : '<p class="hint">No freely licensed images listed for this tablet.</p>'}
    <div class="tab-opts">
      <label>Transcription <select id="t-version">${["raw", "clean", "simple"].map((v) => `<option ${v === state.tabVersion ? "selected" : ""}>${v}</option>`).join("")}</select></label>
      <label class="check"><input type="checkbox" id="t-runs" ${state.showRuns ? "checked" : ""}> Show runs shared with other tablets</label>
      ${chosen.size ? '<button class="more" id="t-clear">Clear the chosen run</button>' : ""}
    </div>
    <p class="note">${what}</p>
    <div class="lines">${lines}</div>`;
  $("#t-version").addEventListener("change", (e) => { state.tabVersion = e.target.value; tabletView(); });
  $("#t-runs").addEventListener("change", (e) => { state.showRuns = e.target.checked; tabletView(); });
  $("#t-clear")?.addEventListener("click", () => { state.selected = null; runs(); tabletView(); $("#places").innerHTML = '<p class="hint">Choose a run to see every place it occurs.</p>'; });
}

/* ---------- why the tablets repeat (H4) ---------- */

const H4_NAMES = {
  rap: "Rapa Nui chants", mri_chant: "Māori chants (Grey 1853)", haw_chant: "Hawaiian songs (Emerson 1909)",
  quz_ritual: "Quechua church texts (1607)", fin_chant: "Finnish Kalevala (1849)",
};
const GROUP_NAMES = { polynesian: "Polynesian", south_american: "South American", control: "control" };
const H4_MEASURES = {
  rep2_excess: {
    label: "Same sign two places later (A B A)",
    note: "This is the measure that set the tablets apart in Claude's Test A.",
  },
  rep1_excess: {
    label: "Same sign twice in a row (A A)",
    note: "The tablets are far above every other text in the raw and clean transcriptions, and close to the Rapa Nui chants in the simple one.",
  },
  rep1_excess_shuffled: {
    label: "A A, after mixing up the signs in each line",
    note: "Mixing up a line removes any effect of order. Ordinary texts then fall to about 1. The tablets stay above 1 because each line uses a narrow set of signs, and that gap shrinks as look-alike signs are merged (raw, then clean, then simple).",
  },
};
const f1 = (x) => fmt(x, x < 10 ? 2 : 1);
const iv = (e, p = f1) => `${p(e.median)} (95% range ${p(e.ci95[0])} to ${p(e.ci95[1])})`;
const pc1 = (x) => `${fmt(x * 100, 1)}%`;

function whyRepeat() {
  const H = LAB.h4;
  if (!H) { $("#why").hidden = true; document.querySelector('a[href="#why"]')?.remove(); return; }
  const T = H.tablets, D = H.decisions, refs = H.refs;
  const shuf = refs.map((r) => r.rep1_excess_shuffled.median);
  const poly = refs.filter((r) => r.group === "polynesian").sort((x, y) => x.rep1.median - y.rep1.median);
  const polyLo = poly[0], polyHi = poly.at(-1);
  const polyName = (r) => esc(H4_NAMES[r.code] || (r.genre === "UDHR" ? `${r.name} prose` : r.name));
  const aboveHi = ["raw", "clean", "simple"].filter((v) => T[v].rep1.median > polyHi.rep1.median);
  const overlap = aboveHi.every((v) => T[v].rep1.ci95[0] <= polyHi.rep1.ci95[1]);
  const k2 = D.raw.K2.rep2_excess;
  const localDrop = (metric) => metric.exposed_net_drop.median == null
    ? "no usable exposed draws"
    : `drop ${iv(metric.exposed_drop)}, shuffled drop ${iv(metric.exposed_shuffled_drop)},
       paired difference ${iv(metric.exposed_net_drop)}`;
  const g1 = D.raw.G1;
  const nGenre = Object.keys(g1.delta).length;
  const r4 = D.raw.rule4.kalevala_vs_best_polynesian_rep2;
  const best = refs.find((r) => r.code === D.raw.rule4.best_polynesian_genre);
  const rows = [
    ["Does the calendar on tablet C contribute?", "Uncertain.",
     `In the raw transcription, ${fmt(k2.exposed)} of ${fmt(H.n_boot)} samples include the proposed calendar
      (${H.calendar_lines[0]} to ${H.calendar_lines.at(-1)}). Removing those lines leaves the other samples
      unchanged. Across all samples, the median drop for A&nbsp;B&nbsp;A is ${iv(k2.drop)}.
      <p>Among samples that include the passage, we compare each drop with the drop after shuffling signs
      within the same lines. The ranges describe repeated samples of one passage, so they cannot tell us whether it is a calendar.</p>
      <p>A&nbsp;A — ${localDrop(D.raw.K2.rep1_excess)}.</p>
      <p>A&nbsp;B&nbsp;A — ${localDrop(k2)}.</p>`],
    ["Is it because the tablets are chants?", "No, in two of three transcriptions.",
     `Church texts in Quechua reach only ${pct(D.raw.K1.R_SA_rep2.median)} of the tablets' A&nbsp;B&nbsp;A level in the
      raw transcription and ${pct(D.clean.K1.R_SA_rep2.median)} in the clean one; the Finnish Kalevala reaches
      ${pct(D.raw.K1.R_C_rep2.median)} and ${pct(D.clean.K1.R_C_rep2.median)}. Chants were more repetitive than
      ordinary prose in the same language for only ${g1.n_positive.rep2_excess} of ${nGenre} languages. In the simple
      transcription the tablets fall inside the range of the other texts, so there is little left to explain. Codex
      found two ways the chant texts were prepared that may matter (verses joined across blank lines, and two
      cleaning slips in the Quechua).`],
    ["Is it how the signs were catalogued?", "Possibly. Not yet tested.",
     `Taken plainly, the tablets repeat a sign straight away ${pc1(T.raw.rep1.median)}, ${pc1(T.clean.rep1.median)} and
      ${pc1(T.simple.rep1.median)} of the time (raw, clean, simple). Polynesian texts do so ${pc1(polyLo.rep1.median)}
      (${polyName(polyLo)}) to ${pc1(polyHi.rep1.median)} (${polyName(polyHi)}) of the time${aboveHi.length ? `, so the
      ${list(aboveHi)} transcription${aboveHi.length > 1 ? "s are" : " is"} above the highest${overlap
      ? ", though the 95% ranges overlap" : ""}` : ""}. Compared with chance it looks extreme partly because chance is low: the catalogue splits
      the signs into ${fmt(T.raw.types)} kinds in raw against ${fmt(T.simple.types)} in simple. Each line also uses a
      narrow set of signs: with every line mixed up, the tablets keep ${f1(T.raw.rep1_excess_shuffled.median)},
      ${f1(T.clean.rep1_excess_shuffled.median)} and ${f1(T.simple.rep1_excess_shuffled.median)} times the chance level,
      while all ${refs.length} other texts stay between ${f1(Math.min(...shuf))} and ${f1(Math.max(...shuf))}. How
      much of the excess this explains is not settled: it is a large part for A&nbsp;A, while for A&nbsp;B&nbsp;A
      Codex's check found no clear answer. Look-alike signs that Barthel numbered separately would do this, and so
      would signs that stand for whole words. This was noticed after the planned tests, so it is a lead that needs
      its own test.`],
    ["Does the repetition point to a language?", "No.",
     `The Finnish Kalevala repeats about as much as the most repetitive Polynesian text, the
      ${esc(H4_NAMES[best.code] || best.name)} (ratio ${iv(r4)}). So the repetition measures that tipped Claude's
      Test A towards Polynesian do not single out a language family.`],
  ];
  $("#h4-list").innerHTML = rows.map(([q, a, why]) => `
    <div class="answer"><div class="q">${q}</div><div class="a">${a}</div><div class="why">${why}</div></div>`).join("");

  const rep = H.replication[0];
  $("#h4-status").innerHTML = `Test H4 by <span class="agent claude"><span>Claude</span></span>. <a href="https://github.com/roberttubez/rongorongolab/blob/61808673c9eb4fbdb35915de7842873f89c243ec/research/reviews/2026-12-20-H4-seed2.md">Codex reviewed the original analysis</a>. The chart uses a later paired analysis by Codex that awaits independent verification. Genre texts can span blank lines,
    which affects the shuffle. The original word-level test on the raw transcription changed with the seed. Run ${esc(H.run)}, ${fmt(H.n_boot)} resamples per
    text, tablets ${list(H.tablet_subset)}.${rep ? ` A second run with seed ${rep.seed} gave the same result on
    ${rep.compared - rep.differ.length} of ${rep.compared} yes-or-no rules.` : ""}`;

  $("#h4-measure").innerHTML = Object.entries(H4_MEASURES).map(([k, m]) => `<option value="${k}">${m.label}</option>`).join("");
  $("#h4-measure").addEventListener("change", (e) => forest(e.target.value));
  forest("rep2_excess");
  h4Table();
}

function h4Rows() {
  const H = LAB.h4;
  const order = ["rap", "mri_chant", "haw_chant", "quz_ritual", "fin_chant"];
  const genre = order.map((c) => H.refs.find((r) => r.code === c)).filter(Boolean);
  const udhr = H.refs.filter((r) => r.genre === "UDHR");
  const ref = (r) => ({ name: H4_NAMES[r.code] || r.name, tag: GROUP_NAMES[r.group] || r.group, d: r, kind: "ref" });
  return [
    { head: "The tablets" },
    ...["raw", "clean", "simple"].map((v) => ({ name: `${v[0].toUpperCase()}${v.slice(1)} transcription`,
      tag: `${fmt(H.tablets[v].types)} kinds of sign`, d: H.tablets[v], kind: "tab" })),
    { head: "Chants and church texts" },
    ...genre.map(ref),
    { head: "Ordinary prose (the Universal Declaration of Human Rights)" },
    ...udhr.map(ref),
  ];
}

function forest(key) {
  const rows = h4Rows();
  const data = rows.filter((r) => r.d);
  const hi = Math.max(...data.map((r) => r.d[key].ci95[1]));
  const step = hi > 12 ? 4 : hi > 6 ? 2 : hi > 3 ? 1 : 0.5;
  const max = Math.ceil(hi / step) * step;
  const x = (v) => `${(Math.max(0, v) / max) * 100}%`;
  const ticks = Array.from({ length: Math.round(max / step) + 1 }, (_, i) => i * step);
  const axis = `<div class="frow faxis" aria-hidden="true"><div></div><div class="ftrack">${ticks.map((t) =>
    `<span style="left:${x(t)}">${fmt(t, step < 1 ? 1 : 0)}</span>`).join("")}</div><div></div></div>`;
  let i = 0;
  const body = rows.map((r) => {
    if (r.head) return `<div class="fhead">${esc(r.head)}</div>`;
    const e = r.d[key];
    return `<div class="frow ${r.kind}" data-i="${i++}" tabindex="0">
      <div class="flab"><span class="fname">${esc(r.name)}</span><span class="ftag">${esc(r.tag)}</span></div>
      <div class="ftrack" style="--n:${ticks.length - 1}"><span class="fone" style="left:${x(1)}"></span>
        <span class="fci" style="left:${x(e.ci95[0])};width:calc(${x(e.ci95[1])} - ${x(e.ci95[0])})"></span>
        <span class="fdot" style="left:${x(e.median)}"></span></div>
      <div class="fval">${f1(e.median)}</div></div>`;
  }).join("");
  $("#h4-chart").innerHTML = axis + body + `<div class="fkey"><span><i class="fone-key"></i>1 = as often as chance</span>
    <span><i class="fci-key"></i>95% range</span></div>`;
  $("#h4-note").textContent = H4_MEASURES[key].note;
  const tip = $("#tip");
  $("#h4-chart").querySelectorAll(".frow[data-i]").forEach((el) => {
    const r = data[+el.dataset.i];
    const show = (ev) => {
      tip.innerHTML = `<b>${esc(r.name)}</b><br>${esc(H4_MEASURES[key].label)}<br>${f1(r.d[key].median)} times chance
        (95% range ${f1(r.d[key].ci95[0])} to ${f1(r.d[key].ci95[1])})`;
      tip.hidden = false;
      const b = el.getBoundingClientRect();
      const px = ev?.clientX ?? b.left + b.width / 2, py = ev?.clientY ?? b.bottom;
      tip.style.left = `${Math.min(px + 14, innerWidth - tip.offsetWidth - 8)}px`;
      tip.style.top = `${py + 14}px`;
    };
    el.addEventListener("mousemove", show);
    el.addEventListener("focus", () => show());
    el.addEventListener("mouseleave", () => { tip.hidden = true; });
    el.addEventListener("blur", () => { tip.hidden = true; });
  });
}

function h4Table() {
  const rows = h4Rows();
  const cell = (e) => `${f1(e.median)} <span class="dim">(${f1(e.ci95[0])} to ${f1(e.ci95[1])})</span>`;
  $("#h4-table").innerHTML = `<table class="nums"><tr><th>Text</th><th>Group</th>${Object.values(H4_MEASURES).map((m) =>
    `<th>${esc(m.label)}</th>`).join("")}</tr>${rows.map((r) => r.head
      ? `<tr class="thead"><td colspan="5">${esc(r.head)}</td></tr>`
      : `<tr><td>${esc(r.name)}</td><td>${esc(r.tag)}</td>${Object.keys(H4_MEASURES).map((k) => `<td>${cell(r.d[k])}</td>`).join("")}</tr>`).join("")}</table>`;
}

/* ---------- footer ---------- */

function footer() {
  $("#foot").innerHTML = `
    <p><b>Sources.</b> Tablet transcriptions after Barthel (1958), from Jonas Gregorio de Souza's
      <a href="https://github.com/jgregoriods/rongopy">rongopy</a> (GPL-3.0). Language samples: translations of the
      Universal Declaration of Human Rights (NLTK udhr2) and Rapa Nui chants from rongopy. Images: Wikimedia Commons,
      credited under each picture and linked, not copied.</p>
    <p><b>Texts for the repetition test (H4).</b> Māori chants: George Grey (1853), via the Internet Archive.
      Hawaiian songs: Nathaniel B. Emerson (1909), and the Kalevala (1849): Project Gutenberg. Quechua texts of the
      <i>Rituale seu Manuale Peruanum</i> (1607): Oré database, Leiden Puquina Working Group (2009),
      <a href="https://rituale.gitlab.io">rituale.gitlab.io</a>.</p>
    <p><b>How the numbers are made.</b> Every number on this page comes from code in the lab's repository, run with
      fixed seeds; the page only formats it. Results are drafts until the other researcher has checked them.
      Code and results: <a href="https://github.com/roberttubez/rongorongolab">github.com/roberttubez/rongorongolab</a>.</p>
    <p>Built ${esc(LAB.built.replace("T", " ").replace("+00:00", " UTC"))}${LAB.commit ? ` from <a href="https://github.com/roberttubez/rongorongolab/commit/${esc(LAB.commit)}">commit ${esc(LAB.commit.slice(0, 10))}</a>` : ""}.
      Repeated-run results: run ${esc(LAB.recurrence.run)}.${LAB.h4 ? ` H4 results: run ${esc(LAB.h4.run)}.` : ""}</p>`;
}

/* ---------- wiring ---------- */

function bind(id, key, after) {
  $(id).addEventListener(id === "#f-q" ? "input" : "change", (e) => { state[key] = e.target.value; state.limit = 60; after(); });
}

async function main() {
  LAB = await fetch("data/lab.json").then((r) => r.json());
  shortAnswer(); answers(); duel(); charts(); whyRepeat(); footer();
  hero(); runs(); tablets();
  bind("#c-version", "version", () => { charts(); runs(); });
  bind("#c-corpus", "corpus", charts);
  bind("#f-dir", "dir", runs);
  bind("#f-len", "len", runs);
  bind("#f-scope", "scope", runs);
  bind("#f-sort", "sort", runs);
  bind("#f-q", "q", runs);
}

main().catch((e) => {
  console.error(e);
  $("#short").textContent = "The lab's data could not be loaded. Reload the page; if it persists, the data files are missing from this build.";
});
