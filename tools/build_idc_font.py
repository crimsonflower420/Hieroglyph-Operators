#!/usr/bin/env python3
"""Build KM IDC: original, solid-stroke Ideographic Description Characters
(U+2FF0–U+2FFB) as a tiny WOFF2, legible at body and tree-label size.

Noto Sans CJK draws these as hairline dashed boxes; at 17px the inner
structure vanishes and every operator looks like a missing-glyph box.
These glyphs keep the standard IDC shapes (Unicode charts) but use a
solid stroke of about 1.5 px at 17 px."""
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "fonts"
EM = 1000
# typo metrics in CJK style so the glyph sits on the same baseline as ⁰/P
ASC, DESC = 880, -120
# stroke thickness and padding from the em box
SW = 92
PAD = 110

def stroke_rects(segments):
    """segments: list of (x0,y0,x1,y1) centre-line segments, axis-aligned."""
    rects = []
    h = SW / 2
    for x0, y0, x1, y1 in segments:
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if x0 == x1:  # vertical
            rects.append((x0 - h, y0 - h, x1 + h, y1 + h))
        elif y0 == y1:  # horizontal
            rects.append((x0 - h, y0 - h, x1 + h, y1 + h))
        else:
            raise ValueError("only axis-aligned segments")
    return rects

def union_path(pen, rects):
    """Draw each rect as a separate contour (overlapping strokes are fine)."""
    for x0, y0, x1, y1 in rects:
        pen.moveTo((x0, y0))
        pen.lineTo((x1, y0))
        pen.lineTo((x1, y1))
        pen.lineTo((x0, y1))
        pen.closePath()

X0, Y0, X1, Y1 = 110, -10, 890, 790
CX, CY = (X0 + X1) / 2, (Y0 + Y1) / 2
T1, T2 = X0 + (X1 - X0) / 3, X0 + 2 * (X1 - X0) / 3
U1, U2 = Y0 + (Y1 - Y0) / 3, Y0 + 2 * (Y1 - Y0) / 3

# A smaller inner mark. For surround operators it sits in the open
# corner so ⿹ does not read as 可 / 司 at small size.
IX0, IY0, IX1, IY1 = 330, 210, 670, 570

SHAPES = {
    0x2FF0: [  # ⿰ left-right
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
        (CX, Y0, CX, Y1),
    ],
    0x2FF1: [  # ⿱ top-bottom
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
        (X0, CY, X1, CY),
    ],
    0x2FF2: [  # ⿲ left-middle-right
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
        (T1, Y0, T1, Y1), (T2, Y0, T2, Y1),
    ],
    0x2FF3: [  # ⿳ top-middle-bottom
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
        (X0, U1, X1, U1), (X0, U2, X1, U2),
    ],
    0x2FF4: [  # ⿴ full surround
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
        (IX0, IY0, IX0, IY1), (IX1, IY0, IX1, IY1), (IX0, IY0, IX1, IY0), (IX0, IY1, IX1, IY1),
    ],
    0x2FF5: [  # ⿵ surround from above: 冂 (no inner 口; that reads as a kanji)
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y1, X1, Y1),
    ],
    0x2FF6: [  # ⿶ surround from below: 凵
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0),
    ],
    0x2FF7: [  # ⿷ surround from the left: 匚
        (X0, Y0, X0, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
    ],
    0x2FF8: [  # ⿸ surround from upper left: 厂
        (X0, Y0, X0, Y1), (X0, Y1, X1, Y1),
    ],
    0x2FF9: [  # ⿹ surround from upper right: ⌝ (an inner box made this 可)
        (X1, Y0, X1, Y1), (X0, Y1, X1, Y1),
    ],
    0x2FFA: [  # ⿺ surround from lower left: L
        (X0, Y0, X0, Y1), (X0, Y0, X1, Y0),
    ],
    0x2FFB: [  # ⿻ overlay: frame plus two diagonals (drawn as thick steps later)
        (X0, Y0, X0, Y1), (X1, Y0, X1, Y1), (X0, Y0, X1, Y0), (X0, Y1, X1, Y1),
    ],
}

def diagonal_rects(x0, y0, x1, y1, n=7):
    """Approximate a thick diagonal with short axis-aligned steps."""
    rects = []
    h = SW / 2 + 4
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        rects.append((x - h, y - h, x + h, y + h))
    return rects

def glyph(cp):
    pen = TTGlyphPen(None)
    rects = stroke_rects(SHAPES[cp])
    if cp == 0x2FFB:
        rects += diagonal_rects(X0 + 80, Y0 + 80, X1 - 80, Y1 - 80)
        rects += diagonal_rects(X0 + 80, Y1 - 80, X1 - 80, Y0 + 80)
    union_path(pen, rects)
    return pen.glyph()

def build(weight, os2_weight):
    cps = sorted(SHAPES)
    names = [".notdef"] + [f"u{cp:04X}" for cp in cps]
    fb = FontBuilder(EM, isTTF=True)
    fb.setupGlyphOrder(names)
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (EM, 0)}
    cmap = {}
    for cp, name in zip(cps, names[1:]):
        glyphs[name] = glyph(cp)
        metrics[name] = (EM, 0)
        cmap[cp] = name
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
    fb.setupCharacterMap(cmap)
    fb.setupNameTable({
        "familyName": "KM IDC",
        "styleName": weight,
        "uniqueFontIdentifier": f"KM IDC {weight}",
        "fullName": f"KM IDC {weight}",
        "psName": f"KMIDC-{weight}",
        "version": "Version 1.000",
        "manufacturer": "Shibari, for the Kanji in Order site",
        "description": "Solid-stroke Ideographic Description Characters U+2FF0–U+2FFB, drawn for small-size reading on the Kanji in Order site.",
    })
    fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0,
                usWinAscent=ASC, usWinDescent=-DESC, achVendID="KM  ",
                fsSelection=1 << 6,  # REGULAR
                usWeightClass=os2_weight)
    fb.setupPost()
    out = OUT / f"KM-IDC-{weight}.woff2"
    font = fb.font
    font.flavor = "woff2"
    OUT.mkdir(parents=True, exist_ok=True)
    font.save(out)
    print(f"{out.name} {out.stat().st_size} bytes")

def preview(path, px, dest):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(path, px)
    chars = "⿰ ⿱ ⿲ ⿳ ⿴ ⿵ ⿶ ⿷ ⿸ ⿹ ⿺ ⿻"
    im = Image.new("RGB", (max(16, int(px * 18)), px * 2 + 16), "white")
    ImageDraw.Draw(im).text((8, 8), chars, font=font, fill="black")
    im.save(dest)
    print("preview", dest)

def main():
    build("Regular", 400)
    build("Bold", 700)
    # also a raw ttf for previews
    # reload woff2 for PIL
    preview(str(OUT / "KM-IDC-Regular.woff2"), 64, "/tmp/idc-test/custom-64.png")
    preview(str(OUT / "KM-IDC-Regular.woff2"), 17, "/tmp/idc-test/custom-17.png")

if __name__ == "__main__":
    main()
