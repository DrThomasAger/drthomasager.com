// Diagram two, an interactive diagram on a canvas. The same agents at one spot of one lot, placed the
// earlier way and the present way, with the lot's width, its height, the count of agents and the spot
// under the reader's hand. Data in, a count, a lot and a spot. Marks out, for each of the two panels one
// lot, its neighbour, the spot, the block, and one circle, face and name tag for each agent.
D.grid = el => {
  const c = D.col(), P = Place, s = {n: 8, w: 182, h: 197, spot: "cushion"}
  const font = (px, weight = 400) => `${weight} ${px}px Inter, sans-serif`
  // the two name tags the capture shows, given to the agents in turn
  const names = ["the whole Smile Client", "the whole Smile Client", "picture check", "the whole Smile Client"]
  const ui = d3.select(el).append("div").style("font", font(13)).style("color", c.ink2).style("margin", "0 0 10px")
  const row = ui.append("div").style("display", "flex").style("flex-wrap", "wrap").style("gap", "6px 18px").style("align-items", "center")
  const slider = (label, key, lo, hi) => { const l = row.append("label").style("display", "flex").style("align-items", "center").style("gap", "6px")
    l.append("span").text(label)
    const out = l.append("b").style("color", c.ink).style("min-width", "2.2em").text(s[key])
    l.insert("input", "b").attr("type", "range").attr("min", lo).attr("max", hi).attr("value", s[key]).attr("aria-label", label).style("width", "110px").style("accent-color", c.spot)
      .on("input", e => (s[key] = +e.target.value, out.text(s[key]), draw()))
    return {set: v => (s[key] = v, l.select("input").property("value", v), out.text(v))} }
  const sl = {n: slider("agents", "n", 0, 12), w: slider("lot width", "w", 120, 440), h: slider("lot height", "h", 120, 320)}
  const row2 = ui.append("div").style("display", "flex").style("flex-wrap", "wrap").style("gap", "6px").style("margin-top", "8px")
  const pill = (text, fn) => row2.append("button").attr("type", "button").text(text).style("font", font(12.5, 500)).style("padding", "5px 11px").style("border-radius", "999px")
    .style("border", `1px solid ${c.line}`).style("background", c.paper).style("color", c.ink).style("cursor", "pointer").on("click", fn)
  const spotPills = Object.keys(P.SPOTS).map(k => pill(k, () => (s.spot = k, draw())).attr("data-spot", k))
  pill("the capture, 182 by 197", () => (sl.n.set(8), sl.w.set(182), sl.h.set(197), s.spot = "cushion", draw())).attr("data-preset", "capture")
  pill("a lot 308 wide", () => (sl.n.set(8), sl.w.set(308), sl.h.set(197), s.spot = "cushion", draw())).attr("data-preset", "wide")
  const canvas = d3.select(el).append("canvas").style("display", "block").style("width", "100%").node(), ctx = canvas.getContext("2d")
  const say = d3.select(el).append("div").attr("class", "readout").style("font", font(13.5)).style("color", c.ink).style("margin-top", "10px").style("line-height", 1.5)

  const draw = () => {
    spotPills.forEach(p => p.style("background", p.attr("data-spot") === s.spot ? c.spotSoft : c.paper).style("border-color", p.attr("data-spot") === s.spot ? c.spot : c.line))
    const z = {x: 0, y: 0, w: s.w, h: s.h}, spot = P.SPOTS[s.spot], A = P.before(z, spot, s.n), B = P.after(z, spot, s.n)
    // one frame round the lot, its neighbour and every figure of both panels, so the two share one scale
    const all = [...A.pts, ...B.pts], pad = 46
    const x0 = Math.min(-14, ...all.map(p => p[0] - pad)), x1 = Math.max(s.w + 96, ...all.map(p => p[0] + pad))
    const y0 = Math.min(-12, ...all.map(p => p[1] - 18)), y1 = Math.max(s.h + 12, ...all.map(p => p[1] + 32))
    // the canvas's own width on the page, so one unit of the drawing is one CSS pixel and the words stay crisp
    const W = Math.round(canvas.clientWidth) || D.width(el), side = W >= 600, pw = side ? (W - 18) / 2 : W, k = Math.min(1.3, pw / (x1 - x0)), head = 26
    const ph = (y1 - y0) * k + head, H = Math.ceil(side ? ph : ph * 2 + 14)
    const dpr = D.off("dpr") ? 1 : (devicePixelRatio || 1)
    canvas.width = W * dpr, canvas.height = H * dpr, canvas.style.height = "auto", canvas.style.aspectRatio = `${W} / ${H}`
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.clearRect(0, 0, W, H)
    ctx.font = font(10)
    const tagW = Math.max(...names.map(n => ctx.measureText(P.tag(n)).width))
    // the leftover width of a panel is shared at both sides, so the drawing sits in its middle
    const left = D.off("centre") ? 0 : (pw - (x1 - x0) * k) / 2
    const panel = (L, ox, oy, title, isAfter) => {
      ctx.save()
      ctx.fillStyle = c.ink, ctx.font = font(13, 600), ctx.textAlign = "left", ctx.fillText(title, ox + 2, oy + 14)
      ctx.beginPath(), ctx.rect(ox, oy + head, pw, ph - head), ctx.clip()
      ctx.translate(ox + left - x0 * k, oy + head - y0 * k), ctx.scale(k, k)
      // the lot, and the lot beside it 10 px away
      ctx.fillStyle = c.lotSoft, ctx.fillRect(0, 0, s.w, s.h), ctx.strokeStyle = c.lot, ctx.lineWidth = 1.5, ctx.strokeRect(0, 0, s.w, s.h)
      ctx.fillStyle = c.spotSoft, ctx.globalAlpha = 0.6, ctx.fillRect(s.w + 10, 0, s.w, s.h), ctx.globalAlpha = 1
      ctx.strokeStyle = c.line, ctx.lineWidth = 1, ctx.strokeRect(s.w + 10, 0, s.w, s.h)
      ctx.fillStyle = c.ink, ctx.font = font(12), ctx.fillText("Smile Alpha agents", 6, 15)
      // the spot with its furniture piece, and for the present way the block and the room it is kept in
      const [sx, sy] = L.spot
      ctx.strokeStyle = c.ink2, ctx.strokeRect(sx - 22, sy + 14, 44, 8)
      if (isAfter) { ctx.setLineDash([2, 3]), ctx.strokeStyle = c.ink2, ctx.strokeRect(10, 40, s.w - 20, s.h - 60)
        ctx.setLineDash([5, 4]), ctx.strokeStyle = c.spot, ctx.lineWidth = 1.5
        ctx.strokeRect(L.centre[0] - L.block[0] / 2, L.centre[1] - L.block[1] / 2, L.block[0], L.block[1]), ctx.setLineDash([]) }
      ctx.strokeStyle = c.spot, ctx.lineWidth = 2, ctx.beginPath(), ctx.moveTo(sx - 6, sy), ctx.lineTo(sx + 6, sy), ctx.moveTo(sx, sy - 6), ctx.lineTo(sx, sy + 6), ctx.stroke()
      // every circle of one colour in one drawing pass
      const ring = (pts, colour) => { ctx.fillStyle = c.paper, ctx.strokeStyle = colour, ctx.lineWidth = 1.6
        if (D.off("onepass")) pts.forEach(([x, y]) => (ctx.beginPath(), ctx.arc(x, y, P.R, 0, 2 * Math.PI), ctx.fill(), ctx.stroke()))
        else (ctx.beginPath(), pts.forEach(([x, y]) => (ctx.moveTo(x + P.R, y), ctx.arc(x, y, P.R, 0, 2 * Math.PI))), ctx.fill(), ctx.stroke()) }
      ring(L.pts.filter(p => P.inside(z, p)), c.inside), ring(L.pts.filter(p => !P.inside(z, p)), c.past)
      ctx.textAlign = "center"
      L.pts.forEach(([x, y], i) => { ctx.fillStyle = c.ink, ctx.font = font(9), ctx.fillText("(u:", x, y + 3)
        ctx.fillStyle = c.ink2, ctx.font = font(10), ctx.fillText(P.tag(names[i % names.length]), x, y + 24) })
      ctx.restore()
    }
    panel(A, 0, 0, "Before, one line 44 px apart", false)
    panel(B, side ? pw + 18 : 0, side ? 0 : ph + 14, "Now, rows 96 px apart and 44 px deep", true)
    const inA = P.insideCount(z, A.pts), inB = P.insideCount(z, B.pts), pairsA = P.tagPairs(A.pts, tagW), pairsB = P.tagPairs(B.pts, tagW)
    const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`
    say.html(`<b>Now</b>, ${plural(B.cols, "column")} and ${plural(B.rows, "row")}, a block ${B.block[0]} by ${B.block[1]} px in a room ${Math.round(B.room[0])} by ${Math.round(B.room[1])} px. `
      + `<span style="color:${inB === s.n ? c.inside : c.past};font-weight:600">${inB} of ${s.n} figures wholly inside the lot</span>, ${plural(pairsB, "pair")} of name tags over each other.<br>`
      + `<b>Before</b>, <span style="color:${inA === s.n ? c.inside : c.past};font-weight:600">${inA} of ${s.n} inside</span>, ${plural(pairsA, "pair")} of name tags over each other.`)
    canvas._probe = {state: {...s}, cols: B.cols, rows: B.rows, insideBefore: inA, insideNow: inB, pairsBefore: pairsA, pairsNow: pairsB,
      backing: canvas.width / W, sideGapDifference: Math.abs(2 * left - (pw - (x1 - x0) * k)), tagW, scale: k}
  }
  canvas._set = v => (Object.entries(v).forEach(([key, val]) => sl[key] ? sl[key].set(val) : (s[key] = val)), draw(), canvas._probe)
  addEventListener("resize", () => el.isConnected && draw())
  draw()
  // drawn once more when the page's typefaces have arrived, so the canvas's words are set in Inter
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => el.isConnected && draw())
}
