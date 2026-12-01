// How long the SmileSangha view's main side takes to answer from a saved reading. Run with node.
// It loads D:\Claude\Projects\Smile\Smile Client\views\sangha.main.js unchanged, gives it a work folder of its
// own with a saved reading of 12 open instances (the count in the capture), and times the first answer,
// from loading the module to the answer in hand, and then the answer alone as the median of 11.
// The agents and the bus messages are read from their real folders, as the view reads them. Nothing is written
// outside the work folder given as the first argument.
const fs = require("node:fs"), path = require("node:path")
const work = process.argv[2]
if (!work) throw new Error("give a work folder")
fs.mkdirSync(work, {recursive: true})
const flowers = ["Lotus", "Jasmine", "Marigold", "Magnolia", "Peony", "Camellia", "Orchid", "Iris", "Dahlia", "Poppy", "Aster", "Violet"]
const instances = flowers.map((f, i) => ({id: `garden-${i + 11}`, open: true, folder: `D:\\Claude\\Projects\\${f} Garden`, model: "a kind model", harness: "claude code",
  replying: i % 2 === 0, updated: Date.now(), turns: 11 + i, "last-prompt": "Please water the " + f.toLowerCase() + " bed", "last-reply": "The " + f.toLowerCase() + " bed is watered and blooming"}))
fs.writeFileSync(path.join(work, "sangha last.json"), JSON.stringify({at: Date.now(), live: {instances}}))
const size = fs.statSync(path.join(work, "sangha last.json")).size

const first = () => { let handler
  const ipcMain = {handle: (name, fn) => (handler = fn)}
  const file = "D:\\Claude\\Projects\\Smile\\Smile Client\\views\\sangha.main.js"
  delete require.cache[require.resolve(file)]
  const t0 = performance.now()
  require(file)({ipcMain, bb: () => new Promise(() => {}), WORK: work})
  return handler().then(r => ({ms: performance.now() - t0, handler, r})) }

;(async () => {
  const a = await first()
  const firsts = [a.ms]
  for (let i = 0; i < 10; i++) firsts.push((await first()).ms)
  const again = []
  for (let i = 0; i < 11; i++) { const t = performance.now(); await a.handler(); again.push(performance.now() - t) }
  const median = v => [...v].sort((x, y) => x - y)[Math.floor(v.length / 2)]
  console.log(JSON.stringify({savedFileBytes: size, instancesAnswered: a.r.instances.length, agentsAnswered: a.r.agents.length, messagesAnswered: a.r.messages.length,
    veryFirstAnswerMs: +firsts[0].toFixed(2), firstAnswerMedianOf11Ms: +median(firsts).toFixed(2), answerAloneMedianOf11Ms: +median(again).toFixed(2)}))
})()
