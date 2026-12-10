"""Settings and progress as JSON.

Location: $TUXOROVAS_DATA_DIR, else $XDG_DATA_HOME/tuxorovas, else ~/.local/share/tuxorovas
"""
from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULTS = {"difficulty": "easy", "fullscreen": False, "music_volume": 0.5, "sfx_volume": 0.8,
            "music_muted": False, "sfx_muted": False}


def data_dir() -> Path:
    env = os.environ.get("TUXOROVAS_DATA_DIR")
    if env:
        return Path(env)
    xdg = os.environ.get("XDG_DATA_HOME")
    return (Path(xdg) if xdg else Path.home() / ".local" / "share") / "tuxorovas"


class Store:
    def __init__(self, path: Path | None = None):
        self.path = path or data_dir() / "progress.json"
        self.settings: dict = dict(DEFAULTS)
        self.saved: dict | None = None            # {"level", "difficulty", "game"|"carry"} of an unfinished game
        self.stats: dict = {"played": 0, "won": 0, "best_level": {"easy": 0, "hard": 0}}
        self.load()

    def load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if not isinstance(data, dict):
            return
        if isinstance(data.get("settings"), dict):
            for k, v in data["settings"].items():
                if k in DEFAULTS and (type(v) is type(DEFAULTS[k])
                                      or (k.endswith("volume") and isinstance(v, (int, float)))):
                    self.settings[k] = v
        if self.settings.get("difficulty") not in ("easy", "hard"):
            self.settings["difficulty"] = "easy"
        s = data.get("saved")
        if isinstance(s, dict) and isinstance(s.get("level"), int) and 1 <= s["level"] <= 8 \
                and s.get("difficulty") in ("easy", "hard"):
            self.saved = {"level": s["level"], "difficulty": s["difficulty"]}
            for k in ("game", "carry"):              # exact mid-level state / totals of the game so far
                if isinstance(s.get(k), dict):
                    self.saved[k] = s[k]
        st = data.get("stats")
        if isinstance(st, dict):
            for k in ("played", "won"):
                if isinstance(st.get(k), int):
                    self.stats[k] = st[k]
            if isinstance(st.get("best_level"), dict):
                for d in ("easy", "hard"):
                    if isinstance(st["best_level"].get(d), int):
                        self.stats["best_level"][d] = st["best_level"][d]

    def save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps({"version": 1, "settings": self.settings, "saved": self.saved,
                                       "stats": self.stats}, ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass

    def reached(self, difficulty: str, level: int) -> None:
        b = self.stats["best_level"]
        b[difficulty] = max(b.get(difficulty, 0), level)
