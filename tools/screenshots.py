#!/usr/bin/env python3
"""Off-screen screenshots (SDL dummy video driver, nothing is shown on the desktop).

    python3 tools/screenshots.py [out_dir]        (default: screenshots/)
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ.setdefault("TUXOROVAS_DATA_DIR", tempfile.mkdtemp(prefix="tuxorovas-shots-"))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import pygame  # noqa: E402

import autoplay as ap  # noqa: E402
from tuxorovas.app import App, HelpScene  # noqa: E402


def shot(app, out: Path, name: str):
    out.mkdir(parents=True, exist_ok=True)
    pygame.image.save(app.screen, str(out / name))
    print("saved", out / name)


def main(out_dir="screenshots"):
    out = Path(out_dir)
    app = App(headless=True, audio=False)
    app.store.settings["difficulty"] = "easy"
    app.goto(type(app.scene)(app))
    ap.settle(app, 1.0)
    shot(app, out, "01_menu.png")

    app.new_game("easy", level=4, seed=7)
    ap.settle(app, 0.5)
    ap.collect_all(app, limit=4)
    ap.settle(app, 0.8)
    shot(app, out, "02_play_easy.png")

    ap.collect_all(app)
    g = app.scene.game
    ap.walk_to(app, g.maze.door)
    ap.settle(app, 0.5)
    ap.type_word(app, g.word[:-2], ibus=True)
    ap.settle(app, 0.3)
    shot(app, out, "03_guess_easy.png")
    ap.type_word(app, g.word[-2:], ibus=True)
    ap.key(app, pygame.K_RETURN)
    ap.settle(app, 2.2)                     # Tux stands on the opened door -> level done
    shot(app, out, "04_level_done.png")

    app.new_game("hard", level=2, seed=11)
    ap.settle(app, 0.4)
    ap.collect_all(app, limit=3)
    ap.settle(app, 0.8)
    shot(app, out, "05_play_hard.png")

    app.goto(HelpScene(app, app.scene))
    ap.settle(app, 0.6)
    shot(app, out, "06_help.png")
    sc = app.scene
    sc.target = sc.scroll = 650
    ap.settle(app, 0.3)
    shot(app, out, "07_help_chart.png")
    sc.target = sc.scroll = sc.max_scroll
    ap.settle(app, 0.3)
    shot(app, out, "08_help_korong.png")

    app.new_game("easy", level=8, seed=5)
    ap.collect_all(app)
    g = app.scene.game
    ap.walk_to(app, g.maze.door)
    ap.type_word(app, g.word)
    ap.key(app, pygame.K_RETURN)
    ap.settle(app, 2.0)
    ap.key(app, pygame.K_RETURN)
    ap.settle(app, 1.6)
    shot(app, out, "09_victory.png")
    pygame.quit()


if __name__ == "__main__":
    main(*sys.argv[1:2])
