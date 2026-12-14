// The three figures that need no Paper.js, run in jsdom with D3, as they are and with each instruction taken out,
// so a thrown error or a wrong count is found while no browser may start. It reads no layout, since jsdom draws nothing.
// Run with node, after npm install -g jsdom d3. The canvas context is a stand-in whose text is 5.2 px a character.
const fs = require("node:fs"), path = require("node:path"), {execSync} = require("node:child_process")
const root = execSync("npm root -g").toString().trim(), {JSDOM} = require(path.join(root, "jsdom"))
const here = __dirname, src = f => fs.readFileSync(path.join(here, f), "utf8"), d3src = fs.readFileSync(path.join(root, "d3", "dist", "d3.min.js"), "utf8")
const run = (without, width) => {
  const dom = new JSDOM(`<!doctype html><body><div id="a"></div><div id="b"></div><div id="c"></div></body>`, {runScripts: "outside-only", url: "https://example.org/?shot&without=" + without})
  const w = dom.window
  w.matchMedia = () => ({matches: false})
  const calls = {}
  w.HTMLCanvasElement.prototype.getContext = () => new Proxy({}, {get: (t, k) => k === "measureText" ? s => ({width: s.length * 5.2}) : k in t ? t[k] : (...a) => (calls[k] = (calls[k] || 0) + 1, undefined), set: (t, k, v) => (t[k] = v, true)})
  for (const id of ["a", "b", "c"]) Object.defineProperty(w.document.getElementById(id), "clientWidth", {value: width})
  w.eval(d3src)
  for (const f of ["place.js", "common.js", "d1_spots.js", "d2_grid.js", "d4_opening.js"]) w.eval(src(f))
  const $ = id => w.document.getElementById(id)
  w.D.spots($("a")), w.D.grid($("b")), w.D.opening($("c"))
  const cv = $("b").querySelector("canvas"), pick = ({cols, rows, insideNow, insideBefore, pairsNow, pairsBefore, sideGapDifference}) => ({cols, rows, insideNow, insideBefore, pairsNow, pairsBefore, sideGapDifference: +sideGapDifference.toFixed(1)})
  const count = (id, sel) => $(id).querySelectorAll(sel).length
  return {without, width,
    spots: {texts: count("a", "svg text"), circles: count("a", "svg circle"), rects: count("a", "svg rect"), axisLines: count("a", "svg .domain"), tickWords: [...$("a").querySelectorAll(".tick text")].map(t => t.textContent).join(" ")},
    opening: {texts: count("c", "svg text"), rects: count("c", "svg rect"), circles: count("c", "svg circle"), ticks: count("c", "svg .tick"),
      tickWords: [...$("c").querySelectorAll(".tick text")].map(t => t.textContent).filter(Boolean).join(" | "), rectX: [...$("c").querySelectorAll("svg rect")].map(r => r.getAttribute("x")).join(" ")},
    grid: {capture: pick(cv._probe), wide: pick(cv._set({n: 8, w: 308, h: 197, spot: "cushion"})), small: pick(cv._set({n: 2, w: 120, h: 197, spot: "desk"})),
      none: pick(cv._set({n: 0, w: 182, h: 197, spot: "table"})), readout: $("b").querySelector(".readout").textContent, canvasCalls: Object.keys(calls).length, arcs: calls.arc, fills: calls.fill}}
}
for (const [without, width] of [["", 760], ["", 390], ["fewticks", 760], ["named", 760], ["round", 760], ["halo", 760], ["orient", 760], ["axisline", 760], ["dpr", 760], ["onepass", 760], ["centre", 760]])
  console.log(JSON.stringify(run(without, width)))
