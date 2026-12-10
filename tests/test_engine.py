import unittest

from tests import helpers  # noqa: F401
from tuxorovas.engine import DOOR, LEVELS, START, WALL, Game, Maze, load_words, maze_size
from tuxorovas.resources import words_path

WORDS = load_words(words_path())


def path(maze, src, dst):
    import autoplay
    return autoplay.path(maze, src, dst)


def walk(game, dirs):
    ev = []
    for d in dirs:
        ev += game.move(d)
    return ev


def solve_collect(game):
    while game.stones:
        target = min(game.stones, key=lambda c: len(path(game.maze, game.player, c)))
        walk(game, path(game.maze, game.player, target))


class MazeTests(unittest.TestCase):
    def test_sizes_and_connectivity(self):
        for lvl in range(1, LEVELS + 1):
            for seed in range(5):
                n = maze_size(lvl)
                m = Maze(n, n, __import__("random").Random(seed))
                self.assertEqual((m.width, m.height), (n, n))
                self.assertEqual(m.at(*m.start), START)
                self.assertEqual(m.at(*m.door), DOOR)
                dist = m.distances(m.start)
                floor = {(x, y) for y in range(n) for x in range(n) if m.grid[y][x] != WALL}
                self.assertEqual(set(dist), floor, "every floor cell is reachable")
                # border is wall
                self.assertTrue(all(m.grid[0][x] == WALL and m.grid[n - 1][x] == WALL for x in range(n)))

    def test_door_is_walkable_while_locked(self):
        g = Game("easy", WORDS, seed=1)
        self.assertEqual(g.mode, "collect")
        self.assertTrue(g.maze.walkable(*g.maze.door))
        walk(g, path(g.maze, g.player, g.maze.door))
        self.assertEqual(g.player, g.maze.door)
        self.assertEqual(g.mode in ("collect", "guess"), True)


class GameTests(unittest.TestCase):
    def test_level_setup(self):
        for lvl in range(1, 9):
            g = Game("hard", WORDS, level=lvl, seed=lvl)
            self.assertEqual(g.stones_total, lvl + 2)
            self.assertEqual(sorted(g.stones.values()), sorted(g.tokens))
            self.assertNotIn(g.maze.start, g.stones)
            self.assertNotIn(g.maze.door, g.stones)
            reach = g.maze.distances(g.maze.start)
            self.assertTrue(all(c in reach for c in g.stones))

    def test_full_level_flow(self):
        g = Game("easy", WORDS, seed=4)
        self.assertFalse(g.can_type())
        self.assertFalse(g.type_char("a"))
        solve_collect(g)
        self.assertEqual(g.mode, "guess")
        self.assertEqual(sorted(g.collected), sorted(g.tokens))
        if not g.near_door():
            self.assertEqual(g.submit(), "not_ready")
        walk(g, path(g.maze, g.player, g.maze.door)[:-1])     # stop next to the door
        self.assertTrue(g.near_door())
        self.assertTrue(g.can_type())
        for ch in "xyz":
            g.type_char(ch)
        self.assertEqual(g.submit(), "wrong")
        self.assertEqual(g.guess, "", "a wrong guess clears the field")
        self.assertEqual(g.wrong, 1)
        for ch in g.word.upper():                       # upper case is accepted
            g.type_char(ch)
        self.assertEqual(g.submit(), "correct")
        self.assertEqual(g.mode, "open")
        ev = walk(g, path(g.maze, g.player, g.maze.door))
        self.assertIn("level_done", ev)
        self.assertTrue(g.next_level())
        self.assertEqual(g.level, 2)
        self.assertEqual(g.stones_total, 4)

    def test_backspace_and_limits(self):
        g = Game("easy", WORDS, seed=2)
        solve_collect(g)
        walk(g, path(g.maze, g.player, g.maze.door))
        for ch in "kéz1!":
            g.type_char(ch)
        self.assertEqual(g.guess, "kéz")
        g.backspace()
        self.assertEqual(g.guess, "ké")
        self.assertEqual(g.submit(), "wrong" if g.word != "ké" else "correct")
        self.assertEqual(g.submit(), "empty")

    def test_accented_letters_and_latin1_lookalikes(self):
        g = Game("easy", WORDS, seed=2)
        solve_collect(g)
        walk(g, path(g.maze, g.player, g.maze.door))
        for ch in "áéíóöőúüűõû":
            self.assertTrue(g.type_char(ch), ch)
        self.assertEqual(g.guess, "áéíóöőúüűőű")

    def test_anagram_words_are_accepted(self):
        g = Game("easy", WORDS, seed=0)
        g.word, g.tokens = "kár", ["k", "aa", "r"]
        self.assertEqual(sorted(g.accepted_words()), ["kár", "rák"])

    def test_long_consonant_detection(self):
        g = Game("easy", WORDS, seed=0)
        g.tokens = ["m", "e", "gy", "gy"]
        self.assertTrue(g.has_long_consonant())
        g.tokens = ["k", "aa", "r"]
        self.assertFalse(g.has_long_consonant())

    def test_victory_after_level_8(self):
        g = Game("hard", WORDS, level=8, seed=3)
        self.assertFalse(g.next_level())
        self.assertEqual(g.mode, "won")

    def test_words_not_repeated_in_a_game(self):
        g = Game("easy", WORDS, seed=9)
        seen = {g.word}
        for _ in range(7):
            g.next_level()
            self.assertNotIn(g.word, seen)
            seen.add(g.word)


if __name__ == "__main__":
    unittest.main()

    def test_anagram_needs_the_same_stone_multiset(self):
        g = Game("easy", WORDS, seed=0)
        g.word, g.tokens = "kár", ["k", "aa", "r"]
        g.stones, g.collected, g.mode, g.player = {}, ["k", "aa", "r"], "guess", g.maze.door
        for w, ok in (("kar", False), ("rák", True)):
            for ch in w:
                g.type_char(ch)
            self.assertEqual(g.submit(), "correct" if ok else "wrong", w)


class SaveRestoreTests(unittest.TestCase):
    def test_round_trip_mid_level_through_json(self):
        import json
        g = Game("hard", WORDS, level=5, seed=11)
        target = min(g.stones, key=lambda c: len(path(g.maze, g.player, c)))
        walk(g, path(g.maze, g.player, target))
        walk(g, path(g.maze, g.player, g.maze.door))
        d = json.loads(json.dumps(g.to_dict(), ensure_ascii=False))
        g2 = Game.from_dict(d, words=WORDS)
        self.assertEqual(g2.to_dict(), g.to_dict())
        self.assertEqual(g2.maze.grid, g.maze.grid)
        self.assertEqual(set(g2.maze.cells), set(g.maze.cells))
        self.assertEqual((g2.player, g2.stones, g2.collected), (g.player, g.stones, g.collected))
        solve_collect(g2)                            # the restored game plays on normally
        self.assertEqual(g2.mode, "guess")
        walk(g2, path(g2.maze, g2.player, g2.maze.door))
        for ch in g2.word:
            g2.type_char(ch)
        self.assertEqual(g2.submit(), "correct")

    def test_open_door_state_restored(self):
        g = Game("easy", WORDS, seed=6)
        solve_collect(g)
        walk(g, path(g.maze, g.player, g.maze.door)[:-1])
        g.type_char("z"); g.type_char("z"); g.submit()
        for ch in g.word:
            g.type_char(ch)
        self.assertEqual(g.submit(), "correct")
        g2 = Game.from_dict(g.to_dict(), words=WORDS)
        self.assertEqual((g2.mode, g2.wrong, g2.total_wrong), ("open", 1, 1))
        self.assertIn("level_done", walk(g2, path(g2.maze, g2.player, g2.maze.door)))

    def test_bad_saves_are_rejected(self):
        g = Game("easy", WORDS, seed=1)
        good = g.to_dict()
        for mutate in (lambda d: d.update(level=99), lambda d: d.update(tokens=["xx"]),
                       lambda d: d["stones"].pop(), lambda d: d.update(player=[0, 0]),
                       lambda d: d["maze"].update(rows=["11", "1"]), lambda d: d.pop("maze")):
            d = __import__("copy").deepcopy(good)
            mutate(d)
            with self.assertRaises((ValueError, KeyError, TypeError, IndexError)):
                Game.from_dict(d, words=WORDS)
