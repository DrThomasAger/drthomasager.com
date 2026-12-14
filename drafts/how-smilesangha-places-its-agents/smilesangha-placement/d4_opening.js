// Diagram four, a still diagram in SVG. The time from the view opening to its first agents, on a log axis
// of milliseconds. Data in, two measured times, 28 s for the reading by live.clj and 4 ms for the saved
// reading. Marks out, two rows, each with its wait, its markers and their labels, and one axis.
D.opening = el => {
  const c = D.col(), w = D.width(el), small = w < 500
  const m = {top: 26, right: 22, bottom: 34, left: 14}, rowH = 84, h = m.top + 2 * rowH + m.bottom
  const FRESH = 28000, SAVED = 4
  const x = d3.scaleLog([1, 100000], [m.left, w - m.right])
  if (!D.off("round")) x.interpolate(d3.interpolateRound)
  const svg = D.svg(el, w, h)
  // the moments a person names, and labels only for the leading tick of each power of ten
  const named = new Map([[1, "1 ms"], [10, "10 ms"], [100, "100 ms"], [1000, "1 s"], [10000, "10 s"], [100000, "100 s"]])
  const few = x.tickFormat(6, ""), say = d => D.off("named") ? d3.format(",")(d) : (named.get(d) || d3.format(",")(d) + " ms")
  const gx = svg.append("g").attr("transform", `translate(0,${h - m.bottom})`)
    .call(d3.axisBottom(x).ticks(6).tickFormat(D.off("fewticks") ? say : d => few(d) ? say(d) : "").tickSizeOuter(0))
    .call(g => g.select(".domain").remove())
  gx.selectAll(".tick text").attr("fill", c.ink2).attr("font-size", small ? 10 : 12)
  gx.selectAll(".tick line").attr("stroke", c.ink2).attr("y2", d => few(d) ? 6 : 3)
  // a faint line down from each named moment
  svg.append("g").selectAll("line").data([...named.keys()]).join("line").attr("class", "grid").attr("x1", d => x(d)).attr("x2", d => x(d))
    .attr("y1", m.top - 8).attr("y2", h - m.bottom).attr("stroke", c.line)
  const rows = [
    {title: "The first start, with nothing saved", spans: [{from: 1, to: FRESH, fill: c.pastSoft, stroke: c.past, dash: "3,3"}],
      marks: [{at: FRESH, fill: c.past, label: "28 s, the agents appear", anchor: "end"}]},
    {title: "Every later start, from the saved reading", spans: [{from: 1, to: SAVED, fill: c.inside, stroke: c.inside}, {from: SAVED, to: FRESH, fill: c.insideSoft, stroke: c.inside}],
      marks: [{at: SAVED, fill: c.inside, label: "4 ms, the saved agents appear", anchor: "start"}, {at: FRESH, fill: c.past, label: small ? "28 s, fresh" : "28 s, the fresh reading replaces them", anchor: "end"}]}]
  const g = svg.append("g").selectAll("g").data(rows).join("g").attr("transform", (d, i) => `translate(0,${m.top + i * rowH})`)
  g.append("text").attr("x", m.left).attr("y", 10).attr("font-weight", 600).text(d => d.title).call(D.label, c)
  g.selectAll("rect").data(d => d.spans).join("rect").attr("x", d => x(d.from)).attr("width", d => Math.max(1, x(d.to) - x(d.from)))
    .attr("y", 22).attr("height", 16).attr("rx", 3).attr("fill", d => d.fill).attr("stroke", d => d.stroke).attr("stroke-dasharray", d => d.dash || null)
  const mk = g.selectAll("g.mark").data(d => d.marks).join("g").attr("class", "mark").attr("transform", d => `translate(${x(d.at)},30)`)
  mk.append("circle").attr("r", 7).attr("fill", d => d.fill).attr("stroke", c.surface).attr("stroke-width", 2)
  mk.append("text").attr("y", 30).attr("x", d => d.anchor === "end" ? 7 : -7).attr("text-anchor", d => d.anchor).text(d => d.label).call(D.label, c)
  svg.node().times = {FRESH, SAVED, ratio: FRESH / SAVED}
}
