// Diagram three, a moving diagram drawn by Paper.js frame by frame. Eight figures walk from the earlier
// line to the present rows, then the lot narrows from 308 to 182 px and they walk again, each step the
// client's own, a share of the way left that depends on the time since the last frame (sangha.js, line 131).
// Data in, three states of one lot. Marks out, the lot, the room, the block, the spot, and for each
// figure one circle, one face and one name tag.
D.walk = el => {
  // the drawing is at least 484 px wide in its own units, so the earlier line fits, and the canvas scales to the column
  const c = D.col(), P = Place, w = Math.max(484, D.width(el)), top = 196, lotH = 197, h = top + lotH + 44, n = 8
  const scope = D.paper(el, w, h), {Point, Size, Rectangle, Shape, Path, PointText, Group} = scope
  const ox = Math.min(Math.round((w - 308) / 2), w - 460), spot = P.SPOTS.cushion
  const names = ["the whole Smile Client", "the whole Smile Client", "picture check", "the whole Smile Client"]
  const states = [
    {say: "Before, one line through the spot, 44 px apart", lotW: 308, before: true},
    {say: "Now, in a lot 308 px wide, three columns and three rows", lotW: 308},
    {say: "Now, in a lot 182 px wide, one column of eight", lotW: 182}]
  // the block's centre is the spot, kept between a low and a high corner, the low corner applied first
  const layout = st => { const z = {x: ox, y: top, w: st.lotW, h: lotH}
    if (st.before) return {z, ...P.before(z, spot, n)}
    const L = P.after(z, spot, n), half = new Point(L.block).divide(2), at = new Point(L.spot)
    const lo = new Point(z.x + 10, z.y + 40).add(half), hi = new Point(z.x + z.w - 10, z.y + z.h - 20).subtract(half)
    const centre = D.off("clamp") ? at : Point.min(Point.max(lo, at), hi)
    return {z, ...L, centre: [centre.x, centre.y], pts: L.pts.map((_, i) => [centre.x + (i % L.cols - (L.cols - 1) / 2) * P.GW, centre.y + (Math.floor(i / L.cols) - (L.rows - 1) / 2) * P.GH])} }
  const lays = states.map(layout)
  const lot = new Shape.Rectangle({point: [ox, top], size: [308, lotH], fillColor: c.lotSoft, strokeColor: c.lot, strokeWidth: 1.5})
  const room = new Shape.Rectangle({point: [ox + 10, top + 40], size: [288, lotH - 60], strokeColor: c.ink2, dashArray: [2, 3]})
  const block = new Shape.Rectangle({point: [0, 0], size: [10, 10], strokeColor: c.spot, strokeWidth: 1.5, dashArray: [5, 4]})
  const cross = new Group([new Path.Line({from: [-6, 0], to: [6, 0]}), new Path.Line({from: [0, -6], to: [0, 6]})])
  cross.strokeColor = c.spot, cross.strokeWidth = 2
  new PointText({point: [ox + 6, top + 15], content: "Smile Alpha agents", fillColor: c.ink, fontFamily: "Inter", fontSize: 12})
  const title = new PointText({point: [w / 2, 16], justification: "center", fillColor: c.ink, fontFamily: "Inter", fontWeight: 600, fontSize: w < 500 ? 12 : 14})
  // Paper.js's circle primitive for a mark that only moves, its words written by Paper.js itself and centred on their point
  const figs = lays[0].pts.map(([x, y], i) => {
    const ring = D.off("shape") ? new Path.Circle({center: [0, 0], radius: P.R}) : new Shape.Circle({center: [0, 0], radius: P.R})
    ring.fillColor = c.paper, ring.strokeWidth = 1.6
    const face = new PointText({point: [0, 3], content: "(u:", justification: "center", fillColor: c.ink, fontFamily: "Inter", fontSize: 9})
    const tag = new PointText({point: [0, 24], content: P.tag(names[i % names.length]), justification: "center", fillColor: c.ink2, fontFamily: "Inter", fontSize: 10})
    // the group is placed by the circle's own centre, so the tag's width leaves the figure where it is
    const g = new Group({children: [ring, face, tag], applyMatrix: false})
    g.pivot = new Point(0, 0), g.position = new Point(x, y)
    return {g, ring, x, y, tx: x, ty: y, phase: i * 0.7} })
  let at = D.shot || D.still ? 1 : 0, since = 0, lotW = states[at].lotW, maxStep = 0
  const show = () => { const L = lays[at]
    title.content = states[at].say
    figs.forEach((f, i) => (f.tx = L.pts[i][0], f.ty = L.pts[i][1]))
    cross.position = new Point(L.spot)
    block.visible = room.visible = !states[at].before
    block.size = new Size(L.block), block.position = new Point(L.centre) }
  const fit = () => { lot.size = new Size(lotW, lotH), lot.position = new Point(ox + lotW / 2, top + lotH / 2)
    room.size = new Size(Math.max(1, lotW - 20), lotH - 60), room.position = new Point(ox + lotW / 2, top + 40 + (lotH - 60) / 2) }
  const paint = () => figs.forEach(f => (f.g.position = new Point(f.x, f.y + (f.bob || 0)), f.ring.strokeColor = P.inside({x: ox, y: top, w: lotW, h: lotH}, [f.x, f.y]) ? c.inside : c.past))
  show()
  if (D.shot || D.still) figs.forEach(f => (f.x = f.tx, f.y = f.ty))
  fit(), paint()
  const step = e => {
    const dt = Math.min(64, e.delta * 1000), k = D.off("ease") ? 1 : 1 - Math.pow(0.997, dt)
    since += e.delta
    if (since > 4.4) since = 0, at = (at + 1) % states.length, show()
    lotW += (states[at].lotW - lotW) * (D.off("ease") ? 1 : k), fit()
    figs.forEach(f => { const dx = (f.tx - f.x) * k, dy = (f.ty - f.y) * k
      maxStep = Math.max(maxStep, Math.hypot(dx, dy))
      f.x += dx, f.y += dy, f.phase += dt / 400
      f.bob = Math.hypot(f.tx - f.x, f.ty - f.y) > 2 ? Math.sin(f.phase * 6) * 2 : Math.sin(f.phase) * 0.8 })
    paint() }
  if (!D.shot && !D.still) scope.view.onFrame = step
  scope.view.onMouseDown = () => (since = 0, at = (at + 1) % states.length, show(), (D.shot || D.still) && (lotW = states[at].lotW, figs.forEach(f => (f.x = f.tx, f.y = f.ty)), fit(), paint()))
  const canvas = scope.view.element
  canvas.style.cursor = "pointer"
  // a still drawing is drawn once more when the page's typefaces have arrived, so its words are set in Inter
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => (scope.view._needsUpdate = true, scope.view.update()))
  canvas._probe = {figs, lays, maxStep: () => maxStep, state: () => at,
    insideAt: i => P.insideCount(lays[i].z, lays[i].pts),
    settle: i => (at = i, since = 0, show(), lotW = states[i].lotW, figs.forEach(f => (f.x = f.tx, f.y = f.ty)), fit(), paint(), scope.view.update())}
}
