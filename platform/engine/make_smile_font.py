"""Build the Smile logo font.

Typing :) (or the mark's own form (: ) in this font renders the
established Smile logo itself, through an OpenType ligature. The
logo outline is taken directly from the official smile.svg, unchanged.
"""
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import SVGPath
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ROOT = Path(__file__).parent.parent
SVG = Path(r"C:/Users/hanjo/Claude/Projects/Smile/Smile Assets/smile.svg")
OUT = ROOT / "sites" / "smileprompt" / "theme" / "SmileLogo.ttf"

UPM = 1000
# smile.svg viewBox is 0 0 990 1208; scale into the em square,
# flip y (SVG grows downward, fonts grow upward), rest on baseline.
S = 0.72
DESCENT = 220

def smile_glyph():
    pen = TTGlyphPen(None)
    qpen = Cu2QuPen(pen, max_err=1.0)
    tpen = TransformPen(qpen, (S, 0, 0, -S, 60, 1208 * S - DESCENT))
    SVGPath(str(SVG)).draw(tpen)
    return pen.glyph()

def box(pen, x, y, w, h):
    pen.moveTo((x, y))
    pen.lineTo((x + w, y))
    pen.lineTo((x + w, y + h))
    pen.lineTo((x, y + h))
    pen.closePath()

def colon_glyph():
    pen = TTGlyphPen(None)
    box(pen, 140, 60, 150, 150)
    box(pen, 140, 440, 150, 150)
    return pen.glyph(), 430

def paren_glyph(flip=False):
    pen = TTGlyphPen(None)
    pts_outer = [(300, -40), (120, 180), (60, 400), (120, 620), (300, 840)]
    pts_inner = [(420, 840), (240, 620), (180, 400), (240, 180), (420, -40)]
    if flip:
        pts_outer = [(480 - x, y) for x, y in pts_outer]
        pts_inner = [(480 - x, y) for x, y in pts_inner]
    pen.moveTo(pts_outer[0])
    pen.qCurveTo(pts_outer[1], pts_outer[2])
    pen.qCurveTo(pts_outer[3], pts_outer[4])
    pen.lineTo(pts_inner[0])
    pen.qCurveTo(pts_inner[1], pts_inner[2])
    pen.qCurveTo(pts_inner[3], pts_inner[4])
    pen.closePath()
    return pen.glyph(), 480

def main():
    fb = FontBuilder(UPM, isTTF=True)
    colon, colon_w = colon_glyph()
    lparen, paren_w = paren_glyph(False)
    rparen, _ = paren_glyph(True)
    glyphs = {
        ".notdef": TTGlyphPen(None).glyph(),
        "space": TTGlyphPen(None).glyph(),
        "colon": colon,
        "parenleft": lparen,
        "parenright": rparen,
        "smile": smile_glyph(),
    }
    order = list(glyphs)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({32: "space", 40: "parenleft",
                          41: "parenright", 58: "colon"})
    advances = {".notdef": 500, "space": 320, "colon": colon_w,
                "parenleft": paren_w, "parenright": paren_w,
                "smile": int(990 * S) + 120}
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({g: (advances[g], 0) for g in order})
    fb.setupHorizontalHeader(ascent=int(1208 * S) - DESCENT + 40,
                             descent=-DESCENT)
    fb.setupNameTable({"familyName": "SmileLogo", "styleName": "Regular",
                       "fullName": "SmileLogo",
                       "psName": "SmileLogo-Regular"})
    fb.setupOS2(sTypoAscender=int(1208 * S) - DESCENT + 40,
                sTypoDescender=-DESCENT, usWinAscent=int(1208 * S),
                usWinDescent=DESCENT)
    fb.setupPost()
    fea = """
    feature liga {
        sub colon parenright by smile;
        sub parenleft colon by smile;
    } liga;
    """
    addOpenTypeFeaturesFromString(fb.font, fea)
    fb.save(str(OUT))
    print(f"Saved {OUT}")

if __name__ == "__main__":
    main()
