#!/usr/bin/env python3
"""Render every rovás stone of the game to one PNG for a visual check (off-screen).

Row per letter group: the stone as drawn in the game, the Latin letter, the Unicode name, and the same
character rendered as text with the bundled Noto Sans Old Hungarian font through pygame (to prove the
font has every glyph - a missing glyph would show up as an empty box, "tofu").

    python3 tools/rune_sheet.py [out.png]
"""
from __future__ import annotations

import os
import sys
import unicodedata
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from tuxorovas import art, theme  # noqa: E402
from tuxorovas.resources import font, rune_font  # noqa: E402
from tuxorovas.runes import LOOKALIKES, RUNES, char  # noqa: E402


def tofu_free() -> list[str]:
    """Tokens whose character the bundled font does NOT contain (should be empty)."""
    f = rune_font(40)
    bad = []
    notdef = f.render("\U0010FFFD", True, (0, 0, 0))       # a surely missing code point
    for tok, *_ in RUNES:
        img = f.render(char(tok), True, (0, 0, 0))
        if (pygame.image.tostring(img, "RGBA") == pygame.image.tostring(notdef, "RGBA")
                or img.get_bounding_rect().w == 0):
            bad.append(tok)
    return bad


def main(out: str = "rune_sheet.png") -> None:
    pygame.init()
    pygame.display.set_mode((1, 1))
    cols, cw, ch = 8, 156, 190
    rows = (len(RUNES) + cols - 1) // cols
    pair_h = 230
    surf = pygame.Surface((cols * cw + 20, rows * ch + pair_h + 80))
    surf.fill(theme.BG_TOP)
    small = font(13, "medium")
    rf = rune_font(30)
    for i, (tok, lat, cp, _n) in enumerate(RUNES):
        x, y = 10 + (i % cols) * cw, 10 + (i // cols) * ch
        pygame.draw.rect(surf, theme.WHITE, (x + 4, y + 4, cw - 8, ch - 8), border_radius=14)
        surf.blit(art.stone(tok, 96), (x + 12, y + 10))
        t = rf.render(chr(cp), True, theme.INK)                   # font text rendering check
        surf.blit(t, (x + 116 - t.get_width() // 2, y + 30))
        art.latin_label(surf, tok, (x + cw // 2, y + 124), 24)
        name = unicodedata.name(chr(cp)).replace("OLD HUNGARIAN CAPITAL LETTER ", "")
        s = small.render(f"U+{cp:04X} {name}", True, theme.TEXT_SOFT)
        surf.blit(s, (x + cw // 2 - s.get_width() // 2, y + 148))
        s = small.render(f"token: {tok}", True, theme.TEXT_SOFT)
        surf.blit(s, (x + cw // 2 - s.get_width() // 2, y + 164))
    y0 = rows * ch + 20
    big = font(26, "black")
    surf.blit(big.render("Hasonló jelek (nagyban):", True, theme.TEXT), (16, y0))
    x = 16
    for a, b in LOOKALIKES[:6]:
        for tok in (a, b):
            surf.blit(art.stone(tok, 84), (x, y0 + 44))
            art.latin_label(surf, tok, (x + 42, y0 + 146), 22)
            x += 88
        x += 20
    bad = tofu_free()
    msg = "Minden jel megvan a betűkészletben (nincs tofu)." if not bad else f"HIÁNYZIK: {bad}"
    surf.blit(big.render(msg, True, theme.GOOD if not bad else theme.WRONG), (16, y0 + 180))
    pygame.image.save(surf, out)
    print("saved", out, "missing glyphs:", bad)


if __name__ == "__main__":
    main(*sys.argv[1:2])
