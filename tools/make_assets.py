#!/usr/bin/env python3
"""Generate TuxoRovás' artwork (SVG sources + PNG renders):

* ``assets/runes/<token>.png``  - every rovás letter, drawn from the outlines of the bundled
  Noto Sans Old Hungarian font (the default, right-to-left glyph forms), so the game never depends on
  the system's text shaping and can never show "tofu" boxes;
* ``assets/tiles/*.png``        - rune stone (front / back with the Tatárlaka disc), ice wall, floor,
  start, door (locked / unlocked / open);
* ``assets/penguins/*.png``     - the rune-wizard penguin (normal, happy, sad, crowned);
* the application icon (``assets/icons/tuxorovas.png`` and ``data/icons/``).

The penguin and icon helpers are the Tuxo family's shared art code (tools/tuxo_art.py).
Everything generated here is original work, CC0 1.0. The glyph outlines come from Noto Sans Old
Hungarian (SIL Open Font License 1.1, see assets/fonts/OFL-NotoSansOldHungarian.txt).

    pip install cairosvg fonttools
    python3 tools/make_assets.py
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from tuxo_art import penguin_svg, render  # noqa: E402

from tuxorovas.runes import CODEPOINT, RUNES  # noqa: E402

ROOT = HERE.parent / "tuxorovas" / "assets"
FONT = ROOT / "fonts" / "NotoSansOldHungarian-Regular.ttf"
INK = "#4a3d6b"

BODY, EDGE = "#3b4060", "#262a40"


# --------------------------------------------------------------------------- runes
_PATHS: dict | None = None


def glyph_paths():
    """{token: (svg path in font units, bounds)} using the default (right-to-left) glyph of each letter."""
    global _PATHS
    if _PATHS is not None:
        return _PATHS
    font = TTFont(str(FONT))
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    out = {}
    for tok, _lat, cp, _name in RUNES:
        gname = cmap[cp]
        assert not gname.endswith(".ltr"), gname
        pen = SVGPathPen(gs)
        gs[gname].draw(pen)
        bp = BoundsPen(gs)
        gs[gname].draw(bp)
        out[tok] = (pen.getCommands(), bp.bounds)
    _PATHS = out
    return out


def rune_svg(path: str, bounds, scale: float, size=160, color=INK) -> str:
    x0, y0, x1, y1 = bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'<g transform="translate({size / 2} {size / 2}) scale({scale} {-scale}) translate({-cx} {-cy})">'
            f'<path d="{path}" fill="{color}"/></g></svg>')


def make_runes():
    paths = glyph_paths()
    tallest = max(max(b[2] - b[0], b[3] - b[1]) for _p, b in paths.values())
    scale = 160 * 0.86 / tallest               # one common scale: the letters keep their relative sizes
    (ROOT / "runes").mkdir(parents=True, exist_ok=True)
    for tok, (p, b) in paths.items():
        svg = rune_svg(p, b, scale)
        (ROOT / "svg" / f"rune_{tok}.svg").write_text(svg, encoding="utf-8")
        render(svg, ROOT / "runes" / f"{tok}.png", 160, 160)
    return paths, scale


# --------------------------------------------------------------------------- tiles
T = 'xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="104" height="104"'
STONE_SHAPE = "M18 8 Q50 2 82 8 Q96 12 94 30 Q98 52 94 72 Q92 92 76 94 Q50 99 24 94 Q6 92 6 72 Q2 50 6 28 Q6 10 18 8 Z"


def tile(inner: str) -> str:
    return f'<svg {T}>{inner}</svg>'


def stone(inner: str = "", fill="#f4eeff", edge="#a593d9") -> str:
    return tile(f"""
      <path d="{STONE_SHAPE}" transform="translate(0 3)" fill="#000000" opacity="0.13"/>
      <path d="{STONE_SHAPE}" fill="{fill}" stroke="{edge}" stroke-width="4" stroke-linejoin="round"/>
      <path d="M20 16 Q50 10 80 16 Q86 20 84 30 Q50 22 16 30 Q14 20 20 16 Z" fill="#ffffff" opacity="0.55"/>
      <circle cx="80" cy="82" r="2.6" fill="{edge}" opacity="0.5"/><circle cx="18" cy="76" r="2" fill="{edge}" opacity="0.45"/>
      {inner}""")


def stone_back() -> str:
    data = base64.b64encode((ROOT / "images" / "korong.png").read_bytes()).decode()
    return stone(f"""
      <defs><clipPath id="disc"><circle cx="50" cy="52" r="33"/></clipPath></defs>
      <circle cx="50" cy="52" r="35" fill="#fff8ec" stroke="#d8c39a" stroke-width="3"/>
      <image href="data:image/png;base64,{data}" x="15" y="17" width="70" height="70" clip-path="url(#disc)"
             opacity="0.85"/>""", fill="#ffe9c9", edge="#d9a86c")


DOOR_FRAME = """
      <path d="M8 98 V46 Q8 6 50 6 Q92 6 92 46 V98 Z" fill="#b9b2d6" stroke="#6d6596" stroke-width="4"/>
      <path d="M14 30 L22 34 M86 30 L78 34 M12 60 H22 M88 60 H78" stroke="#ffffff" stroke-width="3" opacity="0.6"/>"""
DOOR_LEAF = """
      <path d="M20 98 V48 Q20 18 50 18 Q80 18 80 48 V98 Z" fill="#e0a370" stroke="#8a5a32" stroke-width="4"/>
      <path d="M35 24 V98 M50 18 V98 M65 24 V98" stroke="#b67a48" stroke-width="3"/>
      <path d="M20 46 H80 M20 80 H80" stroke="#8a5a32" stroke-width="4"/>
      <circle cx="70" cy="64" r="4" fill="#ffd60a" stroke="#d39e00" stroke-width="2"/>"""


TILES = {
    "wall": tile("""
      <rect x="2.5" y="2.5" width="95" height="95" rx="16" fill="#c4d2ff" stroke="#8d9de0" stroke-width="4"/>
      <rect x="10" y="9" width="80" height="34" rx="12" fill="#ffffff" opacity="0.38"/>
      <path d="M22 70 L34 58 M64 80 L80 64 M70 30 L78 22" stroke="#ffffff" stroke-width="4" stroke-linecap="round" opacity="0.55"/>
      <circle cx="78" cy="78" r="4" fill="#ffffff" opacity="0.6"/>"""),
    "floor": tile("""
      <rect x="0" y="0" width="100" height="100" fill="#fff4e4"/>
      <rect x="2.5" y="2.5" width="95" height="95" rx="14" fill="#fff4e4" stroke="#f1e0c6" stroke-width="3"/>
      <circle cx="24" cy="28" r="3" fill="#ecd6b8"/><circle cx="72" cy="70" r="4" fill="#ecd6b8"/>
      <circle cx="64" cy="22" r="2.5" fill="#f2e2c9"/><circle cx="30" cy="76" r="2.5" fill="#f2e2c9"/>"""),
    "start": tile("""
      <rect x="2.5" y="2.5" width="95" height="95" rx="14" fill="#eaf6ff" stroke="#bcd9f2" stroke-width="3"/>
      <path d="M14 92 V54 Q14 22 50 22 Q86 22 86 54 V92 Z" fill="#d4e9fb" stroke="#9cc4ea" stroke-width="4"/>
      <path d="M26 92 V58 Q26 36 50 36 Q74 36 74 58 V92 Z" fill="#a9cdf0"/>
      <path d="M50 46 L50 76 M40 66 L50 78 L60 66" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M20 16 l6 0 M23 13 l0 6 M78 12 l8 0 M82 8 l0 8" stroke="#9cc4ea" stroke-width="3" stroke-linecap="round"/>"""),
    "door_locked": tile(DOOR_FRAME + DOOR_LEAF + """
      <path d="M38 58 V48 Q38 36 50 36 Q62 36 62 48 V58" fill="none" stroke="#8a8fa8" stroke-width="7"/>
      <path d="M38 58 V48 Q38 36 50 36 Q62 36 62 48 V58" fill="none" stroke="#d7dbea" stroke-width="3"/>
      <rect x="30" y="56" width="40" height="32" rx="8" fill="#ffd166" stroke="#d99a00" stroke-width="4"/>
      <circle cx="50" cy="69" r="5" fill="#8a5a32"/><rect x="47.5" y="70" width="5" height="11" rx="2.5" fill="#8a5a32"/>"""),
    "door_unlocked": tile("""
      <path d="M2 98 V44 Q2 0 50 0 Q98 0 98 44 V98 Z" fill="#b8f5cf" opacity="0.8"/>""" + DOOR_FRAME + DOOR_LEAF + """
      <path d="M44 40 l3 7 8 1 -6 5 2 8 -7 -4 -7 4 2 -8 -6 -5 8 -1 Z" transform="translate(3 -6)" fill="#ffffff" opacity="0.9"/>"""),
    "door_open": tile(DOOR_FRAME + """
      <path d="M20 98 V48 Q20 18 50 18 Q80 18 80 48 V98 Z" fill="#3d3456"/>
      <path d="M20 98 V48 Q20 18 30 22 V98 Z" fill="#e0a370" stroke="#8a5a32" stroke-width="3"/>
      <path d="M50 34 L68 56 H57 V82 H43 V56 H32 Z" fill="#7ee8a6" stroke="#2f9e5f" stroke-width="4" stroke-linejoin="round"/>
      <circle cx="16" cy="20" r="4" fill="#ffd60a"/><circle cx="84" cy="20" r="4" fill="#ffd60a"/>"""),
    "stone": stone(),
}


# --------------------------------------------------------------------------- penguins
WAND = """
  <g transform="translate(158 120) rotate(24)">
    <rect x="-4" y="-4" width="8" height="62" rx="4" fill="#8a5a32" stroke="#5c3a1e" stroke-width="3"/>
    <path d="M0 -26 l6 13 14 2 -10 9 3 14 -13 -7 -13 7 3 -14 -10 -9 14 -2 Z" fill="#ffd60a" stroke="#d39e00"
          stroke-width="3" stroke-linejoin="round"/>
  </g>"""
def stone_held() -> str:
    return f"""
  <g transform="translate(14 110) rotate(-12)">
    <rect x="0" y="0" width="38" height="42" rx="11" fill="#f4eeff" stroke="#a593d9" stroke-width="3.5"/>
    {_rune_in("t", 2, 4, 34)}
  </g>"""
PENGUINS = {
    "wizard": ("wizard", "normal", ""),
    "wizard_happy": ("wizard", "happy", WAND),
    "wizard_sad": ("wizard", "sad", ""),
    "wizard_stone": ("wizard", "happy", None),
    "wizard_crown": ("crown", "happy", WAND),
}


def _rune_in(tok: str, x, y, w) -> str:
    """A real rovás letter (from the font outlines) placed in a w x w box."""
    p, b = glyph_paths()[tok]
    sc = w * 0.8 / max(b[2] - b[0], b[3] - b[1])
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return (f'<g transform="translate({x + w / 2} {y + w / 2}) scale({sc} {-sc}) translate({-cx} {-cy})">'
            f'<path d="{p}" fill="{INK}"/></g>')


def app_icon_svg() -> str:
    peng = penguin_svg(BODY, EDGE, "wizard", "happy")
    inner = peng.split(">", 1)[1].rsplit("</svg>", 1)[0]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="128" height="128">
  <rect x="6" y="10" width="116" height="112" rx="26" fill="#d9ccff" stroke="#a593d9" stroke-width="5"/>
  <rect x="16" y="18" width="96" height="40" rx="16" fill="#ffffff" opacity="0.35"/>
  <g transform="translate(70 52) rotate(8)">
    <rect x="0" y="0" width="46" height="54" rx="13" fill="#f4eeff" stroke="#6d5bb0" stroke-width="4"/>
    {_rune_in("a", 3, 5, 40)}
  </g>
  <svg x="6" y="22" width="84" height="96" viewBox="0 -8 200 212">{inner}</svg>
</svg>"""


def main() -> None:
    for d in ("penguins", "svg", "tiles", "runes"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
        for old in (ROOT / d).glob("*.*"):
            old.unlink()
    make_runes()
    tiles = dict(TILES, stone_back=stone_back())
    for name, svg in tiles.items():
        if name != "stone_back":       # (the back embeds the korong bitmap - no need to keep that SVG)
            (ROOT / "svg" / f"tile_{name}.svg").write_text(svg, encoding="utf-8")
        render(svg, ROOT / "tiles" / f"{name}.png", 128, 128)
    for pid, (acc, mood, extra) in PENGUINS.items():
        svg = penguin_svg(BODY, EDGE, acc, mood, stone_held() if extra is None else extra)
        (ROOT / "svg" / f"{pid}.svg").write_text(svg, encoding="utf-8")
        render(svg, ROOT / "penguins" / f"{pid}.png", 256, 256)
    app = app_icon_svg()
    render(app, ROOT / "icons" / "tuxorovas.png", 128, 128)
    data = ROOT.parent.parent / "data" / "icons"
    data.mkdir(parents=True, exist_ok=True)
    (data / "tuxorovas.svg").write_text(app, encoding="utf-8")
    for size in (16, 22, 24, 32, 48, 64, 128, 256, 512):
        render(app, data / "hicolor" / f"{size}x{size}" / "apps" / "tuxorovas.png", size, size)
    print("assets written to", ROOT, "-", len(CODEPOINT), "runes")


if __name__ == "__main__":
    main()
