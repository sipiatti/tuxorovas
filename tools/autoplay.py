"""Helpers for tests and screenshots: walk Tux along shortest paths by sending real key events."""
from __future__ import annotations

from collections import deque

import pygame

KEYS = {"up": pygame.K_UP, "down": pygame.K_DOWN, "left": pygame.K_LEFT, "right": pygame.K_RIGHT}
DELTA = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


def path(maze, src, dst) -> list[str]:
    prev = {src: None}
    q = deque([src])
    while q:
        c = q.popleft()
        if c == dst:
            break
        for d, (dx, dy) in DELTA.items():
            n = (c[0] + dx, c[1] + dy)
            if n not in prev and maze.walkable(*n):
                prev[n] = (c, d)
                q.append(n)
    out = []
    c = dst
    while prev.get(c):
        c, d = prev[c]
        out.append(d)
    return out[::-1]


def key(app, k, unicode="", dt=0.016, scancode=0):
    app.step(dt, [pygame.event.Event(pygame.KEYDOWN, key=k, unicode=unicode, mod=0, scancode=scancode),
                  pygame.event.Event(pygame.KEYUP, key=k, unicode=unicode, mod=0, scancode=scancode)])


def settle(app, seconds=0.3, dt=0.02):
    t = 0.0
    while t < seconds:
        app.step(dt, [])
        t += dt


def walk(app, dirs):
    for d in dirs:
        key(app, KEYS[d])
        settle(app, 0.14)


def walk_to(app, target):
    g = app.scene.game
    walk(app, path(g.maze, g.player, target))


def collect_all(app, limit=None):
    g = app.scene.game
    n = 0
    while g.stones and (limit is None or n < limit):
        # nearest stone first
        best = min(g.stones, key=lambda c: len(path(g.maze, g.player, c)))
        walk_to(app, best)
        n += 1


def type_word(app, word, ibus=False):
    """Type a word; ibus=True sends key=0 with the character only in event.unicode (IBus + SDL2)."""
    for ch in word:
        k = 0 if ibus else (ord(ch) if ord(ch) < 0x110000 else 0)
        key(app, k, unicode=ch)


def play_game(difficulty="easy", seed=0, resume_at=4, store_path=None):
    """Play a whole game through the real UI (headless); quit and resume (Folytatás) on level ``resume_at``."""
    import tempfile
    from pathlib import Path

    from tuxorovas.app import App, LevelOverlay, PlayScene, VictoryOverlay
    from tuxorovas.storage import Store

    store_path = store_path or Path(tempfile.mkdtemp(prefix="tuxorovas-auto-")) / "p.json"
    app = App(headless=True, audio=False, store=Store(store_path))
    app.new_game(difficulty, seed=seed)
    log = []
    while True:
        play = app.scene
        g = play.game
        if g.level == resume_at and not getattr(play, "resumed", False):
            collect_all(app, limit=1)
            settle(app, 0.4)
            before = g.to_dict()
            play.persist()
            pygame.display.quit()
            app = App(headless=True, audio=False, store=Store(store_path))
            app.continue_game()
            assert app.scene.game.to_dict() == before, "resume mismatch"
            log.append(f"  {g.level}. szint: kilépés + Folytatás ({len(before['collected'])} kő) OK")
            continue
        collect_all(app)
        walk_to(app, g.maze.door)
        type_word(app, g.word, ibus=True)
        key(app, pygame.K_RETURN)
        assert g.mode == "open", (g.level, g.word)
        settle(app, 1.6)
        assert isinstance(play.overlay, LevelOverlay)
        log.append(f"  {g.level}. szint: {g.word:<14} {len(g.tokens):>2} kő, {g.steps:>4} lépés")
        settle(app, 0.4)
        key(app, pygame.K_RETURN)
        if isinstance(play.overlay, VictoryOverlay):
            assert app.store.saved is None
            log.append(f"  győzelem, összesen {g.total_steps} lépés")
            break
    pygame.display.quit()
    return log


if __name__ == "__main__":
    import os
    import sys
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
    for diff, seed in (("easy", 1), ("hard", 2)):
        print(diff)
        print("\n".join(play_game(diff, seed)))
