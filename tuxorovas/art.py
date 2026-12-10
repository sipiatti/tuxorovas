"""Rune stones put together at run time: stone + engraved rovás letter (+ Latin letter on easy)."""
from __future__ import annotations

from functools import lru_cache

import pygame

from . import theme
from .resources import font, image
from .runes import LATIN


@lru_cache(maxsize=512)
def rune(token: str, size: int, color: tuple | None = None) -> pygame.Surface:
    """The rovás letter alone (transparent), optionally recoloured."""
    img = image(f"runes/{token}.png", size).copy()
    if color is not None:
        img.fill((*color, 0), special_flags=pygame.BLEND_RGBA_MAX)
        img.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MIN)
    return img


@lru_cache(maxsize=512)
def stone(token: str | None, size: int) -> pygame.Surface:
    """A rune stone of ``size`` px; ``None`` = the back of a stone (Tatárlaka disc)."""
    if token is None:
        return image("tiles/stone_back.png", size)
    surf = image("tiles/stone.png", size).copy()
    g = int(size * 0.74)
    hi = rune(token, g, (255, 255, 255))
    ink = rune(token, g, theme.INK)
    x, y = (size - g) // 2, (size - g) // 2 + max(1, size // 40)
    off = max(1, size // 48)
    surf.blit(hi, (x + off, y + off))           # engraved look: light edge below / right
    surf.blit(ink, (x, y))
    return surf


def latin_label(surf, token: str, center, size=22, color=theme.LATIN):
    """The Latin letter of a stone, in a little white pill."""
    from .ui import text
    lat = LATIN[token]
    f = font(size, "black")
    w = max(f.size(lat)[0] + 14, size + 6)
    r = pygame.Rect(0, 0, w, size + 6)
    r.center = center
    pygame.draw.rect(surf, theme.WHITE, r, border_radius=r.h // 2)
    pygame.draw.rect(surf, color, r, 2, border_radius=r.h // 2)
    text(surf, lat, size, color, "black", center=(r.centerx, r.centery + 2))
    return r
