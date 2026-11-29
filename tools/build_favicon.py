#!/usr/bin/env python3
"""Build site favicons from U+13000 (Gardiner A1) in the self-hosted Noto font.

Source: site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2
  Noto Sans Egyptian Hieroglyphs Regular, Version 2.002 (SIL OFL 1.1).

The path is the font's own outline. A modest same-colour stroke is added only
on the tab icons (SVG / ICO) so the thin strokes stay readable at 16px; the
180px Apple touch icon uses the bare outline on a solid paper ground.
"""
from __future__ import annotations

import io
import struct
from pathlib import Path

from PIL import Image
from cairosvg import svg2png
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FONT_PATH = ROOT / "site/fonts/NotoSansEgyptianHieroglyphs-Regular.woff2"
SITE = ROOT / "site"
CODEPOINT = 0x13000
# Site text / paper colours (css/main.css --glyph / --bg, light and dark).
INK_LIGHT = "#1d1a15"
INK_DARK = "#ece5d7"
PAPER = "#f6f1e7"
PAD_RATIO = 0.05
# Font units. ~0.6px at 16px with the square viewBox; enough to keep ink solid.
TAB_STROKE = 50


def extract_path(font_path: Path = FONT_PATH):
    font = TTFont(font_path)
    name = font["name"]
    meta = {
        "family": name.getDebugName(1),
        "full": name.getDebugName(4),
        "version": name.getDebugName(5),
        "unique": name.getDebugName(3),
        "unitsPerEm": font["head"].unitsPerEm,
    }
    cmap = font.getBestCmap()
    if CODEPOINT not in cmap:
        raise SystemExit(f"U+{CODEPOINT:04X} not in {font_path}")
    gname = cmap[CODEPOINT]
    gs = font.getGlyphSet()
    glyph = gs[gname]
    bounds_pen = BoundsPen(gs)
    glyph.draw(bounds_pen)
    path_pen = SVGPathPen(gs)
    glyph.draw(path_pen)
    font.close()
    return path_pen.getCommands(), bounds_pen.bounds, meta, gname


def square_viewbox(bounds, pad_ratio=PAD_RATIO):
    xmin, ymin, xmax, ymax = bounds
    cx = (xmin + xmax) / 2
    cy = (ymin + ymax) / 2
    side = max(xmax - xmin, ymax - ymin)
    box = side * (1 + 2 * pad_ratio)
    # Path is in font space (y-up). scale(1,-1) maps (x, y) -> (x, -y).
    return (cx - box / 2, -cy - box / 2, box, box)


def svg_markup(
    path_d,
    viewbox,
    *,
    fill=None,
    background=None,
    theme_query=True,
    stroke=None,
    stroke_width=0,
):
    vx, vy, vw, vh = viewbox
    vb = f"{vx:.3f} {vy:.3f} {vw:.3f} {vh:.3f}"
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="𓀀">',
        "  <!-- U+13000 Gardiner A1 (seated man), outline from",
        "       Noto Sans Egyptian Hieroglyphs Regular v2.002, SIL OFL 1.1. -->",
    ]
    if background:
        parts.append(
            f'  <rect x="{vx:.3f}" y="{vy:.3f}" width="{vw:.3f}" height="{vh:.3f}" fill="{background}"/>'
        )
    stroke_css = ""
    if stroke_width:
        stroke_css = (
            f" stroke-width: {stroke_width}; stroke-linejoin: round; "
            "stroke-linecap: round;"
        )
    if theme_query and fill is None:
        parts.append("  <style>")
        parts.append(f"    path {{ fill: {INK_LIGHT}; stroke: {INK_LIGHT};{stroke_css} }}")
        parts.append("    @media (prefers-color-scheme: dark) {")
        parts.append(f"      path {{ fill: {INK_DARK}; stroke: {INK_DARK}; }}")
        parts.append("    }")
        parts.append("  </style>")
        path_attrs = ""
    else:
        ink = fill or INK_LIGHT
        path_attrs = f' fill="{ink}"'
        if stroke_width:
            path_attrs += (
                f' stroke="{stroke or ink}" stroke-width="{stroke_width}" '
                'stroke-linejoin="round" stroke-linecap="round"'
            )
    parts.append(f'  <g transform="scale(1,-1)"><path{path_attrs} d="{path_d}"/></g>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def raster(svg: str, size: int, background=None) -> Image.Image:
    raw = svg2png(
        bytestring=svg.encode("utf-8"),
        output_width=size,
        output_height=size,
        background_color=background,
    )
    im = Image.open(io.BytesIO(raw))
    return im.convert("RGBA")


def write_ico(images: list[Image.Image], dest: Path):
    """Multi-resolution ICO with one PNG image per size (supported by browsers)."""
    pngs = []
    for im in images:
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        pngs.append(buf.getvalue())
    count = len(images)
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + 16 * count
    entries = bytearray()
    for im, data in zip(images, pngs):
        w, h = im.size
        entries += struct.pack(
            "<BBBBHHII",
            w if w < 256 else 0,
            h if h < 256 else 0,
            0,
            0,
            1,
            32,
            len(data),
            offset,
        )
        offset += len(data)
    dest.write_bytes(header + bytes(entries) + b"".join(pngs))


def main():
    path_d, bounds, meta, gname = extract_path(FONT_PATH)
    viewbox = square_viewbox(bounds)
    print("font:", meta)
    print("glyph:", gname, "bounds:", bounds, "viewBox:", viewbox)

    (SITE / "favicon.svg").write_text(
        svg_markup(path_d, viewbox, stroke_width=TAB_STROKE),
        encoding="utf-8",
    )

    # ICO fallback: solid paper ground so the dark glyph reads on light and dark tabs.
    # A slightly heavier stroke at 16px keeps the silhouette solid.
    ico_images = []
    for size, sw in ((16, 70), (32, 50), (48, 50)):
        svg = svg_markup(
            path_d,
            viewbox,
            fill=INK_LIGHT,
            background=PAPER,
            theme_query=False,
            stroke_width=sw,
        )
        ico_images.append(raster(svg, size))
    write_ico(ico_images, SITE / "favicon.ico")

    touch_svg = svg_markup(
        path_d, viewbox, fill=INK_LIGHT, background=PAPER, theme_query=False
    )
    raster(touch_svg, 180).save(SITE / "apple-touch-icon.png", format="PNG")

    print("wrote", SITE / "favicon.svg", SITE / "favicon.ico", SITE / "apple-touch-icon.png")


if __name__ == "__main__":
    main()
