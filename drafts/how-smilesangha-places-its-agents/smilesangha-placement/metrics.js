// The measures of stage three, run inside the page by measure.clj through Playwright, fitted from
// D:\Claude\Projects\SmileScape\post\diagrams\metrics.js. Every function answers numbers.
window.Measure = (() => {
  const rgb = s => { const m = (s || "").match(/rgba?\(([^)]+)\)/)
    if (!m) return null
    const [r, g, b, a = 1] = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number)
    return a === 0 ? null : [r, g, b] }
  const lum = ([r, g, b]) => { const f = c => (c /= 255) <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b) }
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p)
    return (x + 0.05) / (y + 0.05) }
  const fig = () => document.querySelector(".slot")
  const bg = () => rgb(getComputedStyle(fig()).backgroundColor) || rgb(getComputedStyle(document.body).backgroundColor)
  const box = e => e.getBoundingClientRect()

  // a label overlaps when its box crosses another label's box, or a small mark outside its own group, by more than 3 px each way
  const labels = () => {
    const texts = [...fig().querySelectorAll("svg text")].filter(t => t.getBBox().width > 0 && t.textContent.trim())
    const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 3
    const marks = [...fig().querySelectorAll("svg circle, svg rect:not(.lot)")].filter(mk => box(mk).width < 80)
    const frame = box(fig().querySelector("svg"))
    let overlaps = 0, cut = 0
    texts.forEach((t, i) => { const a = box(t)
      if (texts.some((u, j) => j !== i && hit(a, box(u))) || marks.some(mk => mk.parentNode !== t.parentNode && hit(a, box(mk)))) overlaps++
      if (a.left < frame.left - 0.5 || a.right > frame.right + 0.5) cut++ })
    return {labels: texts.length, overlaps, cut} }

  // each mark against the surface beneath the diagram, each text against the filled mark under its middle or that surface
  const contrast = () => {
    const back = bg()
    let marks = 0, marksLow = 0, texts = 0, textsLow = 0, lowest = 99
    fig().querySelectorAll("svg circle, svg rect:not(.lot), svg line:not(.grid)").forEach(e => {
      const cs = getComputedStyle(e)
      const c = cs.stroke !== "none" && +cs.strokeOpacity >= 0.5 ? rgb(cs.stroke) : rgb(cs.fill)
      if (!c) return
      marks++
      if (ratio(c, back) < 3) marksLow++ })
    fig().querySelectorAll("svg text").forEach(e => {
      const c = rgb(getComputedStyle(e).fill)
      if (!c || !e.textContent.trim()) return
      const b = box(e), under = document.elementsFromPoint((b.left + b.right) / 2, (b.top + b.bottom) / 2)
        .find(u => u !== e && /^(rect|circle)$/.test(u.tagName) && rgb(getComputedStyle(u).fill) && +getComputedStyle(u).fillOpacity > 0.9)
      const r = ratio(c, under ? rgb(getComputedStyle(under).fill) : back)
      texts++, lowest = Math.min(lowest, r)
      if (r < 4.5) textsLow++ })
    return {marks, marksLow, texts, textsLow, lowestText: +lowest.toFixed(2)} }

  const weight = () => {
    const c = fig().querySelector("canvas")
    return {dom: fig().querySelectorAll("*").length, paperItems: c && c._scope ? c._scope.project.getItems({}).length : 0} }

  // milliseconds from data in to the last mark, the median of 11 draws
  const firstDraw = (key, runs = 11) => {
    const times = []
    for (let i = 0; i < runs; i++) {
      const div = document.createElement("div")
      div.style.width = fig().clientWidth + "px"
      document.body.appendChild(div)
      const t = performance.now()
      D[key](div)
      times.push(performance.now() - t)
      div.querySelectorAll("canvas").forEach(c => c._scope && c._scope.remove())
      div.remove() }
    times.sort((a, b) => a - b)
    return {medianMs: +times[Math.floor(runs / 2)].toFixed(2)} }

  const motion = (ms = 4000) => new Promise(done => {
    const gaps = []
    let last = performance.now(), start = last
    const tick = now => { gaps.push(now - last); last = now
      if (now - start < ms) requestAnimationFrame(tick)
      else done({fps: +(gaps.length / ((now - start) / 1000)).toFixed(1), slowestFrameMs: +Math.max(...gaps.slice(1)).toFixed(1)}) }
    requestAnimationFrame(tick) })

  // the share of rect and line places on whole pixels
  const pixels = () => { const v = [...fig().querySelectorAll("svg rect")].flatMap(r => [+r.getAttribute("x"), +r.getAttribute("y")])
      .concat([...fig().querySelectorAll("svg line.grid")].flatMap(l => [+l.getAttribute("x1"), +l.getAttribute("y2")]))
    return {wholePixelPlaces: +(v.filter(n => Number.isInteger(n)).length / v.length).toFixed(2)} }
  // how many axis ticks carry words, and whether the axis keeps its own line
  const axis = () => ({tickWords: [...fig().querySelectorAll("svg .tick text")].filter(t => t.textContent.trim()).length,
    ticks: fig().querySelectorAll("svg .tick").length, axisLines: fig().querySelectorAll("svg .domain").length,
    wordsWithAUnit: [...fig().querySelectorAll("svg .tick text")].filter(t => /[a-z%]/i.test(t.textContent)).length})

  // diagram two. The canvas's own pixels for each CSS pixel, the gap left and right of a small drawing in its panel,
  // one redraw as the median of 11, and what the placement gives for the capture's lot and for a lot 308 wide
  const grid = () => { const cv = fig().querySelector("canvas"), small = cv._set({n: 2, w: 120, h: 197, spot: "desk"}), gap = +small.sideGapDifference.toFixed(1)
    const times = []
    for (let i = 0; i < 11; i++) { const t = performance.now()
      cv._set({n: 12, w: 182 + i, h: 197, spot: "cushion"})
      times.push(performance.now() - t) }
    times.sort((a, b) => a - b)
    const wide = cv._set({n: 8, w: 308, h: 197, spot: "cushion"}), cap = cv._set({n: 8, w: 182, h: 197, spot: "cushion"})
    return {canvasPixelsPerCssPixel: +cap.backing.toFixed(2), sideGapDifferencePx: gap, redrawMedianMs: +times[5].toFixed(2),
      captureInsideNow: cap.insideNow, captureInsideBefore: cap.insideBefore, capturePairsBefore: cap.pairsBefore, capturePairsNow: cap.pairsNow,
      wideInsideNow: wide.insideNow, wideColumns: wide.cols, wideRows: wide.rows} }
  // diagram three. The largest move of one figure in one frame over the time watched, and the figures wholly inside the lot once settled
  const walk = () => { const p = fig().querySelector("canvas")._probe
    return {largestStepPx: +p.maxStep().toFixed(1), insideWide: p.insideAt(1), insideNarrow: p.insideAt(2), insideBefore: p.insideAt(0)} }
  // the share of a Paper.js drawing's own width that its canvas shows
  const shown = () => { const cv = fig().querySelector("canvas")
    return {drawingWidthShown: +Math.min(1, cv.clientWidth / cv._zoom / cv._drawing[0]).toFixed(2), canvasCssWidth: cv.clientWidth, drawingWidth: cv._drawing[0]} }
  return {labels, contrast, weight, firstDraw, motion, pixels, axis, grid, walk, shown}
})()
