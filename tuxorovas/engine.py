"""TuxoRovás game logic (no pygame): maze, rune stones, the locked door and the word guess.

Rules (faithful to the original Rováslabirintus):

* the maze has walls (1), floor (0), the start (2) and the exit door (3);
* the stones of the level's secret word lie scattered in the maze - walk onto a stone to pick it up;
* when every stone is collected the padlock falls off the door ("guess" mode);
* standing on the door or next to it, type the word that the stones spell (any order of the stones,
  long consonants are two stones: m.e.gy.gy = meggy) and press Enter;
* a correct guess opens the door ("open" mode); step onto it to reach the next level;
* the door can always be walked through - even while it is locked - because a stone may lie behind it.

Level n has words of n + 2 stones, the maze is (11 + 2n) x (11 + 2n) cells; 8 levels.
"""
from __future__ import annotations

import random
from collections import deque
from pathlib import Path

from .runes import ALPHABET, TOKENS, VOWELS, decode, same_stones, split_code

LEVELS = 8
FLOOR, WALL, START, DOOR = 0, 1, 2, 3
DIRS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
MAX_GUESS = 16
# letters from Latin-1 style layouts that people type instead of ő / ű
FIX_LETTERS = {"õ": "ő", "ô": "ő", "û": "ű", "ũ": "ű"}
DIFFICULTIES = ("easy", "hard")


def stones_for_level(level: int) -> int:
    return level + 2


def maze_size(level: int) -> int:
    return 11 + 2 * level


# ----------------------------------------------------------------------------- words
def load_words(path: str | Path) -> dict[int, list[tuple[str, list[str]]]]:
    """``words.txt`` -> {level: [(word, tokens), ...]} (level = line number, from 1)."""
    levels: dict[int, list[tuple[str, list[str]]]] = {}
    lines = [ln for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]
    for lvl, line in enumerate(lines, 1):
        entries = []
        for item in line.split(";"):
            word, _, code = item.strip().partition(":")
            toks = split_code(code)
            if word and toks and all(t in TOKENS for t in toks):
                entries.append((word.strip(), toks))
        levels[lvl] = entries
    return levels


# ----------------------------------------------------------------------------- maze
class Maze:
    """Perfect maze on an odd-sized grid (iterative version of the original digger)."""

    def __init__(self, width: int = 21, height: int = 21, rng: random.Random | None = None):
        self.width = width | 1
        self.height = height | 1
        self.rng = rng or random.Random()
        self.grid = [[WALL] * self.width for _ in range(self.height)]
        self.cells: list[tuple[int, int]] = []          # dug floor cells (stones go here)
        self._dig()
        self._place_start_and_door()

    def _dig(self):
        rng, w, h = self.rng, self.width, self.height
        self.grid[1][1] = FLOOR
        self.cells.append((1, 1))
        stack = [(1, 1)]
        while stack:
            x, y = stack[-1]
            options = []
            for dx, dy in DIRS.values():
                x2, y2 = x + 2 * dx, y + 2 * dy
                if 0 < x2 < w - 1 and 0 < y2 < h - 1 and self.grid[y2][x2] == WALL:
                    options.append((dx, dy))
            if not options:
                stack.pop()
                continue
            dx, dy = rng.choice(options)
            for k in (1, 2):
                self.grid[y + k * dy][x + k * dx] = FLOOR
                self.cells.append((x + k * dx, y + k * dy))
            stack.append((x + 2 * dx, y + 2 * dy))

    def distances(self, src) -> dict[tuple[int, int], int]:
        dist = {src: 0}
        q = deque([src])
        while q:
            c = q.popleft()
            for dx, dy in DIRS.values():
                n = (c[0] + dx, c[1] + dy)
                if n not in dist and self.walkable(*n):
                    dist[n] = dist[c] + 1
                    q.append(n)
        return dist

    def _place_start_and_door(self):
        rng = self.rng
        self.start = rng.choice(self.cells)
        sx, sy = self.start
        far = [c for c in self.cells if abs(c[0] - sx) >= self.width // 3 and abs(c[1] - sy) >= self.height // 3]
        if far:
            self.door = rng.choice(far)
        else:                                               # fall back: one of the farthest cells
            dist = self.distances(self.start)
            best = max(dist.values())
            self.door = rng.choice([c for c, d in dist.items() if d >= best * 0.8])
        self.grid[sy][sx] = START
        self.grid[self.door[1]][self.door[0]] = DOOR

    def inside(self, x, y) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def walkable(self, x, y) -> bool:
        """Walls block; the door (even locked) does not."""
        return self.inside(x, y) and self.grid[y][x] != WALL

    def at(self, x, y) -> int:
        return self.grid[y][x] if self.inside(x, y) else WALL

    # ---------------------------------------------------------------- save / restore
    def to_dict(self) -> dict:
        return {"rows": ["".join(str(v) for v in row) for row in self.grid],
                "start": list(self.start), "door": list(self.door)}

    @classmethod
    def from_dict(cls, d: dict) -> "Maze":
        rows = d["rows"]
        m = cls.__new__(cls)
        m.height, m.width = len(rows), len(rows[0])
        if any(len(r) != m.width for r in rows):
            raise ValueError("ragged maze")
        m.rng = random.Random()
        m.grid = [[int(c) for c in r] for r in rows]
        if any(v not in (FLOOR, WALL, START, DOOR) for row in m.grid for v in row):
            raise ValueError("bad maze cell")
        m.cells = [(x, y) for y in range(m.height) for x in range(m.width) if m.grid[y][x] != WALL]
        m.start, m.door = tuple(d["start"]), tuple(d["door"])
        if m.at(*m.start) != START or m.at(*m.door) != DOOR:
            raise ValueError("bad start/door")
        return m

    def ascii(self) -> str:
        sym = {FLOOR: " ", WALL: "#", START: "@", DOOR: "X"}
        return "\n".join("".join(sym[v] for v in row) for row in self.grid)


# ----------------------------------------------------------------------------- game
class Game:
    def __init__(self, difficulty: str = "easy", words=None, level: int = 1, seed: int | None = None,
                 words_file: str | Path | None = None):
        if words is None:
            from .resources import words_path
            words = load_words(words_file or words_path())
        self.words = words
        self.difficulty = difficulty if difficulty in DIFFICULTIES else "easy"
        self.rng = random.Random(seed)
        self.level = max(1, min(LEVELS, level))
        self.used_words: set[str] = set()
        self.total_steps = 0
        self.total_wrong = 0
        self.start_level()

    # ---------------------------------------------------------------- level
    @property
    def easy(self) -> bool:
        return self.difficulty == "easy"

    def start_level(self):
        n = maze_size(self.level)
        self.maze = Maze(n, n, self.rng)
        pool = [e for e in self.words.get(self.level, []) if e[0] not in self.used_words] or self.words[self.level]
        self.word, self.tokens = self.rng.choice(pool)
        self.used_words.add(self.word)
        cells = [c for c in dict.fromkeys(self.maze.cells) if c not in (self.maze.start, self.maze.door)]
        spots = self.rng.sample(cells, len(self.tokens))
        order = list(self.tokens)
        self.rng.shuffle(order)
        self.stones: dict[tuple[int, int], str] = dict(zip(spots, order))
        self.collected: list[str] = []
        self.mode = "collect"            # collect -> guess (lock gone) -> open (door open) -> done
        self.player = self.maze.start
        self.guess = ""
        self.wrong = 0
        self.steps = 0

    @property
    def stones_total(self) -> int:
        return len(self.tokens)

    def accepted_words(self) -> list[str]:
        """The secret word, plus any other word of the level made of exactly the same stones (kár / rák)."""
        out = [self.word]
        for w, toks in self.words.get(self.level, []):
            if w != self.word and same_stones(toks, self.tokens):
                out.append(w)
        return out

    def next_level(self) -> bool:
        """Go to the next level; False if the last level was finished (victory)."""
        if self.level >= LEVELS:
            self.mode = "won"
            return False
        self.level += 1
        self.start_level()
        return True

    # ---------------------------------------------------------------- moving
    def near_door(self, pos=None) -> bool:
        x, y = pos or self.player
        dx, dy = self.maze.door
        return abs(x - dx) + abs(y - dy) <= 1

    def can_type(self) -> bool:
        return self.mode == "guess" and self.near_door()

    def move(self, direction: str) -> list[str]:
        """Move Tux one cell. Returns the events: blocked / step / stone / unlocked / door_zone / level_done."""
        if self.mode in ("done", "won"):
            return []
        dx, dy = DIRS[direction]
        nx, ny = self.player[0] + dx, self.player[1] + dy
        if not self.maze.walkable(nx, ny):
            return ["blocked"]
        was_near = self.near_door()
        self.player = (nx, ny)
        self.steps += 1
        self.total_steps += 1
        events = ["step"]
        tok = self.stones.pop(self.player, None)
        if tok is not None and self.mode == "collect":
            self.collected.append(tok)
            events.append("stone")
            if len(self.collected) == len(self.tokens):
                self.mode = "guess"
                events.append("unlocked")
        if self.mode == "open" and self.player == self.maze.door:
            self.mode = "done"
            events.append("level_done")
        elif self.mode == "guess" and self.near_door() and not was_near:
            events.append("door_zone")
        elif self.mode == "guess" and was_near and not self.near_door():
            events.append("left_zone")
        return events

    # ---------------------------------------------------------------- guessing
    def type_char(self, ch: str) -> bool:
        if not self.can_type() or not ch:
            return False
        ch = FIX_LETTERS.get(ch.lower(), ch.lower())
        if len(ch) != 1 or ch not in ALPHABET or len(self.guess) >= MAX_GUESS:
            return False
        self.guess += ch
        return True

    def backspace(self) -> bool:
        if not self.guess:
            return False
        self.guess = self.guess[:-1]
        return True

    def submit(self) -> str:
        """'correct', 'wrong', 'empty' or 'not_ready'."""
        if not self.can_type():
            return "not_ready"
        g = self.guess.strip().lower()
        if not g:
            return "empty"
        if g in self.accepted_words():
            self.word = g                # (kár / rák: show the word the player found)
            self.mode = "open"
            self.guess = ""
            return "correct"
        self.wrong += 1
        self.total_wrong += 1
        self.guess = ""
        return "wrong"

    def enter_door(self) -> bool:
        """Tux already stands on the door when it opens: go through it (level done)."""
        if self.mode == "open" and self.player == self.maze.door:
            self.mode = "done"
            return True
        return False

    # ---------------------------------------------------------------- save / restore
    SAVE_MODES = ("collect", "guess", "open")

    def to_dict(self) -> dict:
        """Everything needed to resume the current level exactly (the ``Folytatás`` button)."""
        return {"difficulty": self.difficulty, "level": self.level, "word": self.word,
                "tokens": list(self.tokens), "maze": self.maze.to_dict(),
                "stones": [[x, y, t] for (x, y), t in self.stones.items()],
                "collected": list(self.collected), "mode": self.mode, "player": list(self.player),
                "guess": self.guess, "wrong": self.wrong, "steps": self.steps,
                "total_steps": self.total_steps, "total_wrong": self.total_wrong,
                "used_words": sorted(self.used_words)}

    @classmethod
    def from_dict(cls, d: dict, words=None, words_file=None, seed=None) -> "Game":
        """Rebuild a game saved with :meth:`to_dict`; raises ValueError/KeyError/TypeError on bad data."""
        if words is None:
            from .resources import words_path
            words = load_words(words_file or words_path())
        g = cls.__new__(cls)
        g.words = words
        g.rng = random.Random(seed)
        if d["difficulty"] not in DIFFICULTIES or not (1 <= int(d["level"]) <= LEVELS):
            raise ValueError("bad difficulty/level")
        g.difficulty, g.level = d["difficulty"], int(d["level"])
        g.word, g.tokens = str(d["word"]), [str(t) for t in d["tokens"]]
        if not g.tokens or any(t not in TOKENS for t in g.tokens):
            raise ValueError("bad tokens")
        g.maze = Maze.from_dict(d["maze"])
        g.stones = {}
        for x, y, t in d["stones"]:
            if t not in TOKENS or not g.maze.walkable(x, y):
                raise ValueError("bad stone")
            g.stones[(int(x), int(y))] = t
        g.collected = [str(t) for t in d["collected"]]
        if sorted(g.collected + list(g.stones.values())) != sorted(g.tokens):
            raise ValueError("stones do not add up")
        g.mode = d["mode"] if d["mode"] in cls.SAVE_MODES else "collect"
        if g.mode == "collect" and not g.stones:
            g.mode = "guess"
        if g.mode != "collect" and g.stones:
            g.mode = "collect"
        g.player = (int(d["player"][0]), int(d["player"][1]))
        if not g.maze.walkable(*g.player):
            raise ValueError("bad player")
        g.guess = str(d.get("guess", ""))[:MAX_GUESS]
        if any(c not in ALPHABET for c in g.guess):
            g.guess = ""
        g.wrong, g.steps = int(d.get("wrong", 0)), int(d.get("steps", 0))
        g.total_steps, g.total_wrong = int(d.get("total_steps", 0)), int(d.get("total_wrong", 0))
        g.used_words = set(map(str, d.get("used_words", []))) | {g.word}
        return g

    # ---------------------------------------------------------------- helpers
    def solution_tokens(self) -> list[str]:
        for w, toks in self.words.get(self.level, []):
            if w == self.word:
                return toks
        return self.tokens

    def has_long_consonant(self) -> bool:
        """Does the word have a long (double) consonant, i.e. two equal consonant stones in a row?"""
        t = self.tokens
        return any(a == b and decode([a])[0] not in VOWELS for a, b in zip(t, t[1:]))
