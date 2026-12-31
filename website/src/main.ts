import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Neighbour { row: number; label: string; same: boolean }
interface Case {
  row: number; true: string; pred: string; error: boolean; certainty: number; same_class: number;
  archetype: string; neighbours: Neighbour[]; pct_neighbour: number; pct_certainty: number;
}
interface Bar { archetype: string; errors: number; rows: number }

const PREFS_KEY = "archetype-bench-prefs";
const SAVED_ROW = 67;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const fmt = (n: number) => n.toLocaleString("en-US");
const pct = (p: number) => `${Math.round(p * 100)}%`;
const SVG = "http://www.w3.org/2000/svg";

function pins(c: Case, shown = 5, size = 28): SVGSVGElement {
  const gap = size * 0.45;
  const svg = document.createElementNS(SVG, "svg");
  const w = 5 * size + 4 * gap;
  svg.setAttribute("viewBox", `0 0 ${w} ${size}`);
  svg.setAttribute("width", String(w));
  svg.setAttribute("height", String(size));
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${c.same_class} of 5 neighbours share the class ${c.true}`);
  c.neighbours.forEach((n, i) => {
    const circ = document.createElementNS(SVG, "circle");
    circ.setAttribute("cx", String(i * (size + gap) + size / 2));
    circ.setAttribute("cy", String(size / 2));
    circ.setAttribute("r", String(size / 2 - 2));
    circ.setAttribute("class", i < shown ? (n.same ? "pin same" : "pin other") : "pin empty");
    svg.appendChild(circ);
  });
  return svg;
}

function errTag(c: Case): HTMLElement {
  const t = document.createElement("span");
  t.className = c.error ? "tag tag-error" : "tag";
  t.textContent = c.error ? "training error" : "correct";
  return t;
}

function verdictText(c: Case): string {
  const outcome = c.error ? `labelled ${c.true}, predicted ${c.pred}: a training error` : `labelled ${c.true}, predicted correctly`;
  return `${outcome}. ${c.same_class} of 5 neighbours share its class, so the paper's rule calls it ${c.archetype}. Softmax certainty ${c.certainty}.`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const bars = data.archetype_errors as Bar[];
  const byRow = new Map(cases.map((c) => [c.row, c]));
  const prefs = readPrefs(PREFS_KEY, { row: SAVED_ROW, compare: 0 });
  let current = byRow.get(Number(prefs.row)) ?? byRow.get(SAVED_ROW)!;
  let compare = byRow.get(Number(prefs.compare)) ?? cases.find((c) => !c.error && c.archetype === "safe")!;

  const saved = byRow.get(SAVED_ROW)!;
  const cohortRows = data.claims.find((c) => c.id === "C1")!.display_values[0];
  $("#saved-title").replaceChildren(`Row ${saved.row}, ${saved.true} `, errTag(saved));
  $("#saved-pins").replaceChildren(pins(saved, 5, 40));
  $("#saved-text").textContent = `Labelled ${saved.true}, predicted ${saved.pred}. All ${saved.same_class} neighbours are ${saved.true} images, so the paper's rule calls it safe and its neighbour count ties it with the least error-like rows. Its certainty of ${saved.certainty} rates it more error-like than ${pct(saved.pct_certainty)} of the ${cohortRows} cohort rows.`;
  $("#case-rule").textContent = `${cases.length} cohort rows. ${data.case_rule as string}`;

  const list = $("#case-list");
  list.replaceChildren(...cases.map((c) => {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.row = String(c.row);
    b.className = "case-btn";
    const id = document.createElement("span"); id.className = "mono"; id.textContent = `Row ${c.row}`;
    const lab = document.createElement("span"); lab.textContent = `${c.true}, ${c.archetype}${c.error ? ", error" : ""}`;
    b.append(id, pins(c, 5, 14), lab);
    b.addEventListener("click", () => select(c));
    li.appendChild(b);
    return li;
  }));

  const sel = $<HTMLSelectElement>("#compare");
  sel.replaceChildren(...cases.map((c) => new Option(`Row ${c.row}: ${c.true}, ${c.archetype}${c.error ? ", error" : ""}`, String(c.row))));
  sel.addEventListener("change", () => { compare = byRow.get(Number(sel.value))!; drawCompare(); save(); });

  const chart = $("#chart");
  const max = Math.max(...bars.map((b) => b.errors / b.rows));
  const table = document.createElement("div");
  table.className = "bars";
  bars.forEach((b) => {
    const row = document.createElement("div");
    row.className = "bar-row";
    row.dataset.archetype = b.archetype;
    const name = document.createElement("span"); name.className = "bar-name"; name.textContent = b.archetype;
    const track = document.createElement("span"); track.className = "bar-track";
    const fill = document.createElement("span"); fill.className = "bar-fill";
    fill.style.width = `${(100 * b.errors) / b.rows / max}%`;
    track.appendChild(fill);
    const val = document.createElement("span"); val.className = "bar-val mono"; val.textContent = `${fmt(b.errors)} of ${fmt(b.rows)}`;
    row.append(name, track, val);
    table.appendChild(row);
  });
  chart.replaceChildren(table);

  $("#claim-list").replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const id = document.createElement("span"); id.className = "mono"; id.textContent = c.id;
    li.append(id, ` ${c.text}`);
    return li;
  }));

  let shown = 5;
  const playstate = $("#playstate");
  const play = new Playback(6, 600, (i) => { shown = i; drawPins(); }, (s) => { playstate.textContent = s; });
  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { play.reset(); play.play(); });
  pauseBtn.addEventListener("click", () => play.pause());

  function drawPins(): void { $("#evidence-pins").replaceChildren(pins(current, shown, 40)); }

  function drawCompare(): void {
    sel.value = String(compare.row);
    const out = $("#compare-out");
    const head = ["Measure", `Row ${current.row}`, `Row ${compare.row}`];
    const rows: [string, (c: Case) => string][] = [
      ["Outcome", (c) => (c.error ? `error (${c.pred})` : "correct")],
      ["Archetype", (c) => c.archetype],
      ["Same-class neighbours", (c) => `${c.same_class} of 5`],
      ["Certainty", (c) => String(c.certainty)],
      ["Neighbour count rates it more error-like than", (c) => `${pct(c.pct_neighbour)} of cohort rows`],
      ["Certainty rates it more error-like than", (c) => `${pct(c.pct_certainty)} of cohort rows`],
    ];
    const t = document.createElement("table");
    const cap = document.createElement("caption"); cap.textContent = `Row ${current.row} beside row ${compare.row}`;
    const thead = document.createElement("tr");
    head.forEach((h) => { const th = document.createElement("th"); th.textContent = h; th.scope = "col"; thead.appendChild(th); });
    t.append(cap, thead);
    rows.forEach(([label, f]) => {
      const tr = document.createElement("tr");
      const th = document.createElement("th"); th.scope = "row"; th.textContent = label;
      const a = document.createElement("td"); a.textContent = f(current);
      const b = document.createElement("td"); b.textContent = f(compare);
      tr.append(th, a, b);
      t.appendChild(tr);
    });
    out.replaceChildren(t);
  }

  function select(c: Case): void {
    current = c;
    shown = 5;
    play.pause();
    list.querySelectorAll<HTMLButtonElement>("button").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.row) === c.row)));
    $("#evidence-title").replaceChildren(`Row ${c.row}, ${c.true} `, errTag(c));
    drawPins();
    $("#neighbour-list").replaceChildren(...c.neighbours.map((n, i) => {
      const li = document.createElement("li");
      li.textContent = `Neighbour ${i + 1}: row ${n.row}, ${n.label}${n.same ? "" : " (another class)"}`;
      return li;
    }));
    const facts = $("#evidence-facts");
    const pairs: [string, string][] = [
      ["Outcome", verdictText(c)],
      ["Neighbour count ranking", `more error-like than ${pct(c.pct_neighbour)} of cohort rows`],
      ["Certainty ranking", `more error-like than ${pct(c.pct_certainty)} of cohort rows`],
    ];
    facts.replaceChildren(...pairs.flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
    document.querySelectorAll<HTMLElement>(".bar-row").forEach((r) => r.classList.toggle("is-current", r.dataset.archetype === c.archetype));
    drawCompare();
    save();
  }

  function save(): void { writePrefs(PREFS_KEY, { row: current.row, compare: compare.row }); }

  $("#open-saved").addEventListener("click", () => {
    select(saved);
    $("#bench").scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
    list.querySelector<HTMLButtonElement>(`[data-row="${saved.row}"]`)?.focus();
  });
  $("#export").addEventListener("click", () => {
    downloadJson(`archetype-case-row-${current.row}.json`, { selection_rule: data.case_rule, case: current, compare }, data, ["C1", "C2", "C5", "C6"]);
  });

  select(current);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || !Array.isArray(data.archetype_errors)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
