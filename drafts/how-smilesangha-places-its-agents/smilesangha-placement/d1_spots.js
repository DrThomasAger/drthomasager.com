// Diagram one, a still diagram in SVG. One lot and its five spots, each at a fixed share of the lot's
// width and height, read from SPOTS in sangha.js, line 21. Data in, Place.SPOTS. Marks out, one lot,
// five guides down, five guides across, five dots, five furniture pieces, ten labels, two axes.
D.spots = el => {
  const c = D.col(), w = D.width(el), small = w < 500
  const m = {top: 34, right: 18, bottom: 18, left: small ? 40 : 48}
  const h = Math.round(Math.max(250, (w - m.left - m.right) * 0.56)) + m.top + m.bottom
  const x = d3.scaleLinear([0, 1], [m.left, w - m.right]), y = d3.scaleLinear([0, 1], [m.top, h - m.bottom])
  if (!D.off("round")) x.interpolate(d3.interpolateRound), y.interpolate(d3.interpolateRound)
  const svg = D.svg(el, w, h)
  svg.append("rect").attr("class", "lot").attr("x", x(0)).attr("y", y(0)).attr("width", x(1) - x(0)).attr("height", y(1) - y(0))
    .attr("fill", c.lotSoft).attr("stroke", c.lot).attr("stroke-width", 1.5)
  // the axes are written in shares of the lot, their own line taken away so the lot's edge is the axis
  const pct = d3.format(".0%"), xs = [...new Set(Object.values(Place.SPOTS).map(d => d[0]))], ys = [...new Set(Object.values(Place.SPOTS).map(d => d[1]))]
  const gx = svg.append("g").attr("transform", `translate(0,${m.top})`), gy = svg.append("g").attr("transform", `translate(${m.left},0)`)
  if (D.off("axisline")) gx.call(d3.axisTop(x)), gy.call(d3.axisLeft(y))
  else gx.call(d3.axisTop(x).tickValues(small ? [0.25, 0.6, 0.85] : xs).tickFormat(pct).tickSizeOuter(0)).call(g => g.select(".domain").remove()),
    gy.call(d3.axisLeft(y).tickValues(small ? [0.3, 0.75] : ys).tickFormat(pct).tickSizeOuter(0)).call(g => g.select(".domain").remove())
  svg.selectAll(".tick text").attr("fill", c.ink2).attr("font-size", small ? 10 : 12)
  svg.selectAll(".tick line").attr("stroke", c.ink2)
  const spots = Object.entries(Place.SPOTS).map(([name, [sx, sy]]) => ({name, sx, sy, does: Place.DOES[name]}))
  // a faint guide from each edge to the spot, so the share is read straight off the axis
  const g = svg.append("g").selectAll("g").data(spots).join("g")
  g.append("line").attr("class", "grid").attr("x1", d => x(d.sx)).attr("x2", d => x(d.sx)).attr("y1", y(0)).attr("y2", d => y(d.sy))
    .attr("stroke", c.spot).attr("stroke-opacity", 0.35).attr("stroke-dasharray", "2,3")
  g.append("line").attr("class", "grid").attr("x1", x(0)).attr("x2", d => x(d.sx)).attr("y1", d => y(d.sy)).attr("y2", d => y(d.sy))
    .attr("stroke", c.spot).attr("stroke-opacity", 0.35).attr("stroke-dasharray", "2,3")
  // the furniture piece the client draws 14 px under the spot, 44 by 8
  g.append("rect").attr("x", d => x(d.sx) - 22).attr("y", d => y(d.sy) + 14).attr("width", 44).attr("height", 8)
    .attr("fill", "none").attr("stroke", c.ink2).attr("stroke-width", 1)
  g.append("circle").attr("cx", d => x(d.sx)).attr("cy", d => y(d.sy)).attr("r", 5).attr("fill", c.spot)
  // each label on the side of its dot that has room, as the connected scatterplot orients its labels
  const side = D.off("orient") ? {} : {shelf: "left", table: "top", cushion: "top"}
  const put = (t, d, line) => { const o = side[d.name] || "right", lh = small ? 13 : 15
    if (o === "right") t.attr("x", x(d.sx) + 10).attr("y", y(d.sy) - 6 + line * lh - lh).attr("text-anchor", "start")
    if (o === "left") t.attr("x", x(d.sx) - 10).attr("y", y(d.sy) - 6 + line * lh - lh).attr("text-anchor", "end")
    if (o === "top") t.attr("x", x(d.sx)).attr("y", y(d.sy) - 12 - (1 - line) * lh).attr("text-anchor", "middle") }
  g.append("text").attr("font-weight", 600).text(d => d.name).each(function(d) { put(d3.select(this), d, 0) }).call(D.label, c, c.lotSoft)
  g.append("text").text(d => small ? `${pct(d.sx)}, ${pct(d.sy)}` : `${pct(d.sx)} across, ${pct(d.sy)} down`).each(function(d) { put(d3.select(this), d, 1) }).call(D.label, c, c.lotSoft)
  svg.node().spots = spots
}
