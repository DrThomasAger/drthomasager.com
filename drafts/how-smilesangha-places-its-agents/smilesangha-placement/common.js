// What every diagram of this post shares, fitted from D:\Claude\Projects\SmileScape\post\diagrams\common.js.
// Each hue of the Blog Template carries one meaning through the post. hue-2 rose madder is the lot,
// hue-1 lapis is the spot and the block measured from it, hue-4 sage is a figure wholly inside its lot
// and the saved reading, hue-3 amethyst is a figure past the lot's edge and the fresh reading.
window.D = window.D || {}
D.css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim()
D.col = () => {
  const c = D.css
  return {lot: c("--hue-2"), lotSoft: c("--hue-2-soft"), spot: c("--hue-1"), spotSoft: c("--hue-1-soft"),
    inside: c("--hue-4"), insideSoft: c("--hue-4-soft"), past: c("--hue-3"), pastSoft: c("--hue-3-soft"),
    ink: c("--ink"), ink2: c("--ink-2"), line: c("--rule"), paper: c("--paper"), surface: c("--surface")}
}
D.shot = new URLSearchParams(location.search).has("shot")
D.still = matchMedia("(prefers-reduced-motion: reduce)").matches
D.width = el => Math.max(340, Math.min(760, el.clientWidth || 760))
D.svg = (el, w, h) => d3.select(el).append("svg").attr("viewBox", [0, 0, w, h])
  .style("max-width", "100%").style("height", "auto").style("display", "block")
  .attr("font-family", "Inter, sans-serif").attr("font-size", w < 500 ? 11 : 13)
// stage three takes named instructions out with ?without=a,b, which gives version A
D.without = new Set((new URLSearchParams(location.search).get("without") || "").split(",").filter(Boolean))
D.off = name => D.without.has(name)
// a label with a halo in the colour beneath it, so it reads over any mark
D.label = (sel, c, under) => D.off("halo") ? sel.attr("fill", c.ink) : sel.attr("paint-order", "stroke").attr("stroke", under || c.surface)
  .attr("stroke-width", 4).attr("stroke-linejoin", "round").attr("fill", c.ink)
// a Paper.js scope on its own canvas, so each diagram keeps its own. w and h are the drawing's own units.
// Paper.js keeps a canvas's pixels equal to its size on the page, so the canvas takes the width the page
// gives it, and the view is zoomed until the whole drawing fits that width, its words drawn at their true size.
D.paper = (el, w, h) => {
  const canvas = document.createElement("canvas")
  canvas.style.display = "block", canvas.style.width = "100%"
  el.appendChild(canvas)
  const cw = Math.round(canvas.clientWidth) || w, k = D.off("zoom") ? 1 : cw / w, ch = Math.round(h * k)
  canvas.width = cw, canvas.height = ch, canvas.style.width = cw + "px", canvas.style.height = ch + "px"
  const scope = new paper.PaperScope()
  scope.setup(canvas)
  scope.view.viewSize = new scope.Size(cw, ch), scope.view.zoom = k, scope.view.center = new scope.Point(w / 2, h / 2)
  canvas._scope = scope, canvas._zoom = k, canvas._drawing = [w, h]
  return scope
}
