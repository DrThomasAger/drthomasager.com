// The placement arithmetic of the SmileSangha world as pure functions, numbers in and numbers out.
// after() carries the arithmetic of D:\Claude\Projects\Smile\Smile Client\views\sangha.js, lines 84 to 88, value for value.
// lots() carries its layout, lines 52 to 54. before() is drawn from one sentence, since the earlier arithmetic was
// replaced before the file's first commit (90c498791), "agents at one spot were offset 44 pixels apart from the spot
// with no regard for the lot's edges".
// Loaded by the page as window.Place and by node as module.exports, so each function is evaluated at a REPL.
;(root => {
  const SPOTS = {desk: [.25, .35], shelf: [.75, .3], bench: [.25, .75], table: [.6, .7], cushion: [.85, .8]}
  const DOES = {desk: "writing", shelf: "reading", bench: "testing", table: "talking", cushion: "resting"}
  const GW = 96, GH = 44, R = 11
  const range = n => Array.from({length: n}, (_, i) => i)

  // one lot for each project, on a grid whose column count follows the canvas's own proportion
  const lots = (n, W, H) => {
    const count = Math.max(1, n), cols = Math.ceil(Math.sqrt(count * W / Math.max(1, H))), rows = Math.ceil(count / cols)
    const pad = 10, zw = (W - pad) / cols, zh = (H - pad) / rows
    return range(n).map(i => ({x: pad + (i % cols) * zw, y: pad + Math.floor(i / cols) * zh, w: zw - pad, h: zh - pad}))
  }

  // rows 96 apart and 44 deep, the block centred on the spot and its centre then moved back inside the lot
  // centre false leaves the block at the left of its room, clamp false leaves its centre on the spot
  const after = (z, [sx, sy], n, {centre = true, clamp = true} = {}) => {
    const cols = Math.max(1, Math.min(n, Math.floor((z.w - 20) / GW))), rows = Math.ceil(n / cols)
    const spot = [z.x + sx * z.w, z.y + sy * z.h]
    const lo = [z.x + 10 + cols * GW / 2, z.y + 40 + rows * GH / 2], hi = [z.x + z.w - 10 - cols * GW / 2, z.y + z.h - 20 - rows * GH / 2]
    const cx0 = !centre ? lo[0] : clamp ? Math.min(Math.max(lo[0], spot[0]), hi[0]) : spot[0]
    const cy0 = clamp ? Math.min(Math.max(lo[1], spot[1]), hi[1]) : spot[1]
    const pts = range(n).map(i => [cx0 + (i % cols - (cols - 1) / 2) * GW, cy0 + (Math.floor(i / cols) - (rows - 1) / 2) * GH])
    return {cols, rows, spot, centre: [cx0, cy0], pts, block: [cols * GW, rows * GH], room: [z.w - 20, z.h - 60],
      fitsWide: cols * GW <= z.w - 20, fitsTall: rows * GH <= z.h - 60}
  }

  // one line through the spot, 44 apart, the lot's edges unread
  const before = (z, [sx, sy], n) => {
    const spot = [z.x + sx * z.w, z.y + sy * z.h]
    return {cols: n, rows: 1, spot, centre: spot, pts: range(n).map(i => [spot[0] + (i - (n - 1) / 2) * 44, spot[1]]), block: [n * 44, GH]}
  }

  // a figure is inside when its whole circle of radius 11 lies within the lot
  const inside = (z, [x, y]) => x - R >= z.x && x + R <= z.x + z.w && y - R >= z.y && y + R <= z.y + z.h
  const insideCount = (z, pts) => pts.filter(p => inside(z, p)).length
  // two name tags print over each other when their boxes, tagW wide and 12 tall, cross
  const tagPairs = (pts, tagW) => { let k = 0
    pts.forEach((a, i) => pts.slice(i + 1).forEach(b => { if (Math.abs(a[0] - b[0]) < tagW && Math.abs(a[1] - b[1]) < 12) k++ }))
    return k }
  // a name tag as sangha.js writes it, 14 characters and an ellipsis once the name passes 15
  const tag = s => s.length > 15 ? s.slice(0, 14) + "…" : s

  const api = {SPOTS, DOES, GW, GH, R, lots, after, before, inside, insideCount, tagPairs, tag}
  if (typeof module !== "undefined" && module.exports) module.exports = api
  else root.Place = api
})(typeof window !== "undefined" ? window : globalThis)
