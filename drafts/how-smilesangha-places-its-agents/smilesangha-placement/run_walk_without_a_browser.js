// The moving figure run in jsdom with Paper.js, its canvas context a stand-in, as drawn and with each instruction
// taken out. Each run is given 900 frames of 16 ms by hand, 14.4 s, a little more than one whole cycle of its three
// states, and answers the largest move of one figure in one frame and the figures wholly inside the lot in each state.
// Run with node, after npm install -g jsdom paper. Nothing is drawn, so this finds thrown errors and wrong numbers only.
const fs = require("node:fs"), path = require("node:path"), {execSync} = require("node:child_process")
const root = execSync("npm root -g").toString().trim(), {JSDOM} = require(path.join(root, "jsdom"))
const here = __dirname, src = f => fs.readFileSync(path.join(here, f), "utf8")
const paperSrc = fs.readFileSync(path.join(root, "paper", "dist", "paper-core.js"), "utf8")
const run = (without, shot) => {
  const dom = new JSDOM(`<!doctype html><body><div id="a"></div></body>`, {runScripts: "outside-only", pretendToBeVisual: true, url: "https://example.org/?without=" + without + (shot ? "&shot" : "")})
  const w = dom.window
  w.matchMedia = () => ({matches: false})
  // Paper.js reads the agent's name to tell a browser from node, and here it is given a browser's
  Object.defineProperty(w.navigator, "userAgent", {value: "Mozilla/5.0 (Windows) Chrome/120.0"})
  const ctx = () => new Proxy({}, {get: (t, k) => k === "measureText" ? s => ({width: s.length * 5.2}) : k === "getImageData" ? () => ({data: [0, 0, 0, 255]}) : k in t ? t[k] : () => undefined, set: (t, k, v) => (t[k] = v, true)})
  w.HTMLCanvasElement.prototype.getContext = ctx
  Object.defineProperty(w.document.getElementById("a"), "clientWidth", {value: 760})
  w.eval(paperSrc)
  for (const f of ["place.js", "common.js", "d3_walk.js"]) w.eval(src(f))
  w.D.walk(w.document.getElementById("a"))
  const cv = w.document.querySelector("canvas"), p = cv._probe, view = cv._scope.view
  const seen = new Set([p.state()])
  if (!shot) for (let i = 0; i < 900; i++) (view.emit("frame", {delta: 0.016, time: i * 0.016, count: i}), seen.add(p.state()))
  const at = p.figs.map(f => [Math.round(f.g.position.x), Math.round(f.g.position.y)])
  return {without, shot, items: cv._scope.project.getItems({}).length, statesSeen: [...seen], largestStepPx: +p.maxStep().toFixed(1),
    inside: [p.insideAt(0), p.insideAt(1), p.insideAt(2)], firstFigure: at[0], lastFigure: at[7], ringClass: p.figs[0].ring.className}
}
for (const [without, shot] of [["", true], ["", false], ["ease", false], ["clamp", false], ["shape", false]]) console.log(JSON.stringify(run(without, shot)))
// jsdom's frame clock keeps node open, so the run ends itself once every line is written
process.exit(0)
