# Stage three results

Measured 2026-11-30T22:40:39.194227600Z in a headful Chromium at two device pixels a CSS pixel, set to Europe/London.

## test1, opening, a still diagram drawn in SVG

- fewticks, A log axis that names a few of its ticks and leaves the others as bare marks
- named, Time on a log scale, ticks at the moments people name
- round, Whole pixels from the scale itself
- halo, Label the line itself, a label with a halo

| measure | B | A-all | A-fewticks | A-halo | A-named | A-round |
|---|---|---|---|---|---|---|
| axisLines | 0 | 0 | 0 | 0 | 0 | 0 |
| contrast-light.lowestText | 6.03 | 6.03 | 6.03 | 6.03 | 6.03 | 6.03 |
| contrast-light.marks | 52 | 52 | 52 | 52 | 52 | 52 |
| contrast-light.marksLow | 3 | 3 | 3 | 3 | 3 | 3 |
| contrast-light.texts | 11 | 51 | 51 | 11 | 11 | 11 |
| contrast-light.textsLow | 0 | 0 | 0 | 0 | 0 | 0 |
| contrast-night.lowestText | 6.79 | 6.79 | 6.79 | 6.79 | 6.79 | 6.79 |
| contrast-night.marks | 52 | 52 | 52 | 52 | 52 | 52 |
| contrast-night.marksLow | 3 | 3 | 3 | 3 | 3 | 3 |
| contrast-night.texts | 11 | 51 | 51 | 11 | 11 | 11 |
| contrast-night.textsLow | 0 | 0 | 0 | 0 | 0 | 0 |
| cut | 0 | 0 | 0 | 0 | 0 | 0 |
| dom | 164 | 164 | 164 | 164 | 164 | 164 |
| labels | 11 | 51 | 51 | 11 | 11 | 11 |
| labels-390.cut | 0 | 0 | 0 | 0 | 0 | 0 |
| labels-390.labels | 11 | 51 | 51 | 11 | 11 | 11 |
| labels-390.overlaps | 0 | 36 | 45 | 0 | 0 | 0 |
| medianMs | 0.5 | 0.6 | 0.5 | 0.6 | 0.6 | 0.7 |
| overlaps | 0 | 30 | 44 | 0 | 0 | 0 |
| paperItems | 0 | 0 | 0 | 0 | 0 | 0 |
| tickWords | 6 | 46 | 46 | 6 | 6 | 6 |
| ticks | 46 | 46 | 46 | 46 | 46 | 46 |
| wholePixelPlaces | 1 | 0.72 | 1 | 1 | 1 | 0.72 |
| wordsWithAUnit | 6 | 0 | 46 | 6 | 0 | 6 |

## test1, spots, a still diagram drawn in SVG

- orient, Each label on the side of its point that has room
- axisline, Round domains, ticks set by width, the axis line taken away
- round, Whole pixels from the scale itself
- halo, Label the line itself, a label with a halo

| measure | B | A-all | A-axisline | A-halo | A-orient | A-round |
|---|---|---|---|---|---|---|
| axisLines | 0 | 2 | 2 | 0 | 0 | 0 |
| contrast-light.lowestText | 6.03 | 6.03 | 6.03 | 6.03 | 6.03 | 6.03 |
| contrast-light.marks | 19 | 32 | 32 | 19 | 19 | 19 |
| contrast-light.marksLow | 0 | 0 | 0 | 0 | 0 | 0 |
| contrast-light.texts | 19 | 32 | 32 | 19 | 19 | 19 |
| contrast-light.textsLow | 0 | 0 | 0 | 0 | 0 | 0 |
| contrast-night.lowestText | 6.79 | 6.79 | 6.79 | 6.79 | 6.79 | 6.79 |
| contrast-night.marks | 19 | 32 | 32 | 19 | 19 | 19 |
| contrast-night.marksLow | 0 | 0 | 0 | 0 | 0 | 0 |
| contrast-night.texts | 19 | 32 | 32 | 19 | 19 | 19 |
| contrast-night.textsLow | 0 | 0 | 0 | 0 | 0 | 0 |
| cut | 0 | 1 | 0 | 0 | 1 | 0 |
| dom | 67 | 108 | 108 | 67 | 67 | 67 |
| labels | 19 | 32 | 32 | 19 | 19 | 19 |
| labels-390.cut | 0 | 1 | 0 | 0 | 1 | 0 |
| labels-390.labels | 15 | 32 | 32 | 15 | 15 | 15 |
| labels-390.overlaps | 0 | 0 | 0 | 0 | 0 | 0 |
| medianMs | 0.4 | 0.5 | 0.6 | 0.3 | 0.3 | 0.3 |
| overlaps | 0 | 0 | 0 | 0 | 0 | 0 |
| paperItems | 0 | 0 | 0 | 0 | 0 | 0 |
| tickWords | 9 | 22 | 22 | 9 | 9 | 9 |
| ticks | 9 | 22 | 22 | 9 | 9 | 9 |
| wholePixelPlaces | 1 | 0.22 | 1 | 1 | 1 | 0.22 |
| wordsWithAUnit | 9 | 0 | 0 | 9 | 9 | 9 |

## test2, grid, an interactive diagram on a canvas, 24 figures in two panels

- dpr, One drawing pass, sharp on every screen, the canvas sized by the device's pixels
- onepass, One drawing pass, sharp on every screen, every circle of a colour in one pass
- centre, A grid of as many columns as its room allows, the leftover width shared at both sides

| measure | B | A-all | A-centre | A-dpr | A-onepass |
|---|---|---|---|---|---|
| canvasPixelsPerCssPixel | 2 | 1 | 2 | 1 | 2 |
| captureInsideBefore | 3 | 3 | 3 | 3 | 3 |
| captureInsideNow | 4 | 4 | 4 | 4 | 4 |
| capturePairsBefore | 7 | 7 | 7 | 7 | 7 |
| capturePairsNow | 0 | 0 | 0 | 0 | 0 |
| dom | 29 | 29 | 29 | 29 | 29 |
| medianMs | 1.5 | 0.9 | 1.4 | 1 | 1.6 |
| paperItems | 0 | 0 | 0 | 0 | 0 |
| redrawMedianMs | 0.5 | 0.5 | 0.4 | 0.4 | 0.5 |
| sideGapDifferencePx | 0 | 12.8 | 12.8 | 0 | 0 |
| wideColumns | 3 | 3 | 3 | 3 | 3 |
| wideInsideNow | 8 | 8 | 8 | 8 | 8 |
| wideRows | 3 | 3 | 3 | 3 | 3 |

## test3, walk, a moving diagram, Paper.js frame by frame

- ease, A mark that eases toward its target each frame
- clamp, A moving mark kept wholly in view by clamping its centre between its radius and the view less it
- shape, A Shape for a mark that only moves, a Path when it must bend or be cut
- zoom, A drawing wider than its column, fitted by the view's own zoom

| measure | B | A-all | A-clamp | A-ease | A-shape | A-zoom |
|---|---|---|---|---|---|---|
| dom | 1 | 1 | 1 | 1 | 1 | 1 |
| medianMs | 1.4 | 2.1 | 1.5 | 1.6 | 2.1 | 1.3 |
| motion.fps | 231.2 | 240.1 | 225.7 | 239.2 | 224.8 | 240.1 |
| motion.slowestFrameMs | 37.5 | 4.9 | 20.9 | 16.5 | 25 | 4.8 |
| paperItems | 41 | 41 | 41 | 41 | 41 | 41 |
| shown-390.canvasCssWidth | 334 | 334 | 334 | 334 | 334 | 334 |
| shown-390.drawingWidth | 484 | 484 | 484 | 484 | 484 | 484 |
| shown-390.drawingWidthShown | 1 | 0.69 | 1 | 1 | 1 | 0.69 |
| walk.insideBefore | 5 | 5 | 5 | 5 | 5 | 5 |
| walk.insideNarrow | 4 | 4 | 4 | 4 | 4 | 4 |
| walk.insideWide | 8 | 4 | 4 | 8 | 8 | 8 |
| walk.largestStepPx | 4.7 | 303.1 | 6.5 | 313.8 | 4.5 | 4.6 |

