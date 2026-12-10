import unittest
from unittest import mock

from tests import helpers  # noqa: F401
import pygame

import autoplay as ap
from tuxorovas import art, keyinput
from tuxorovas.app import App, HelpScene, LevelOverlay, MenuScene, PlayScene, VictoryOverlay
from tuxorovas.storage import Store


def make_app(tmp):
    from pathlib import Path
    return App(headless=True, audio=False, store=Store(Path(tmp) / "p.json"))


class AppTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp()
        self.app = make_app(self.tmp)

    def tearDown(self):
        pygame.display.quit()

    def test_menu_and_difficulty_toggle(self):
        self.assertIsInstance(self.app.scene, MenuScene)
        ap.settle(self.app, 0.1)
        self.app.store.settings["difficulty"] = "easy"
        self.app.scene.flip_diff()
        self.assertEqual(self.app.store.settings["difficulty"], "hard")
        self.assertIn("Nehéz", self.app.scene.diff_btn.label)
        self.app.scene.flip_diff()
        self.assertIn("Könnyű", self.app.scene.diff_btn.label)

    def test_text_input_is_stopped(self):
        with mock.patch.object(pygame.key, "stop_text_input") as stop:
            self.app.goto(MenuScene(self.app))
            self.assertTrue(stop.called)

    def test_scripted_level_with_ibus_typing(self):
        app = self.app
        app.new_game("easy", seed=21)
        play = app.scene
        self.assertIsInstance(play, PlayScene)
        g = play.game
        ap.collect_all(app)
        self.assertEqual(g.mode, "guess")
        ap.walk_to(app, g.maze.door)
        self.assertTrue(play.typing)
        # M and S are letters while typing - they must not toggle the music / sounds
        music, sfx = app.audio.music_muted, app.audio.sfx_muted
        ap.type_word(app, "ms", ibus=True)
        self.assertEqual(g.guess, "ms")
        self.assertEqual((app.audio.music_muted, app.audio.sfx_muted), (music, sfx))
        ap.key(app, pygame.K_BACKSPACE)
        ap.key(app, pygame.K_BACKSPACE)
        self.assertEqual(g.guess, "")
        ap.type_word(app, "zzz", ibus=True)
        ap.key(app, pygame.K_RETURN)
        self.assertEqual(g.guess, "", "wrong guess clears the field")
        self.assertEqual(g.wrong, 1)
        ap.type_word(app, g.word, ibus=True)         # key=0, character only in event.unicode
        ap.key(app, pygame.K_RETURN)
        self.assertEqual(g.mode, "open")
        ap.settle(app, 1.5)                          # Tux stands on the door: goes through by himself
        self.assertIsInstance(play.overlay, LevelOverlay)
        ap.settle(app, 0.5)
        ap.key(app, pygame.K_RETURN)
        self.assertIsNone(play.overlay)
        self.assertEqual(g.level, 2)
        self.assertEqual((app.store.saved["level"], app.store.saved["difficulty"]), (2, "easy"))
        self.assertEqual(app.store.saved["game"]["level"], 2)

    def test_accented_word_typed_by_keycode(self):
        app = self.app
        app.new_game("hard", seed=5)
        g = app.scene.game
        g.word, g.tokens = "kéz", ["k", "ee", "z"]
        ap.collect_all(app)
        ap.walk_to(app, g.maze.door)
        ap.type_word(app, "kéz", ibus=False)       # key = ord('é'), unicode 'é'
        self.assertEqual(g.guess, "kéz")
        for ch, sc in (("", pygame.KSCAN_APOSTROPHE), ("", pygame.KSCAN_SEMICOLON)):
            ap.key(app, 0, unicode=ch, scancode=sc)
        self.assertEqual(g.guess, "kézáé")

    def test_latin_letters_only_on_easy(self):
        for diff, expect in (("easy", True), ("hard", False)):
            self.app.new_game(diff, seed=8)
            play = self.app.scene
            ap.collect_all(self.app, limit=2)
            ap.settle(self.app, 0.6)
            with mock.patch.object(art, "latin_label", wraps=art.latin_label) as lab:
                play.draw_bar(self.app.screen)
            self.assertEqual(lab.called, expect, diff)
            if expect:
                drawn = [c.args[1] for c in lab.call_args_list]
                self.assertEqual(drawn, play.game.collected)

    def test_m_and_s_toggle_outside_typing(self):
        app = self.app
        app.new_game("easy", seed=3)
        before = app.audio.music_muted
        ap.key(app, 0, unicode="m")
        self.assertNotEqual(app.audio.music_muted, before)
        before = app.audio.sfx_muted
        ap.key(app, pygame.K_s, unicode="s")
        self.assertNotEqual(app.audio.sfx_muted, before)

    def test_help_scene(self):
        app = self.app
        app.goto(HelpScene(app, app.scene))
        ap.settle(app, 0.2)
        sc = app.scene
        self.assertGreater(sc.content.get_height(), 1500)
        ap.key(app, pygame.K_END)
        ap.settle(app, 1.0)
        self.assertAlmostEqual(sc.scroll, sc.max_scroll, delta=2)
        ap.key(app, pygame.K_ESCAPE)
        self.assertIsInstance(app.scene, MenuScene)

    def test_escape_asks_before_menu(self):
        app = self.app
        app.new_game("easy", seed=1)
        ap.key(app, pygame.K_ESCAPE)
        self.assertIsNotNone(app.scene.confirm)
        ap.key(app, pygame.K_ESCAPE)                 # cancel
        self.assertIsNone(app.scene.confirm)
        self.assertIsInstance(app.scene, PlayScene)

    def test_victory(self):
        app = self.app
        app.new_game("easy", level=8, seed=2)
        play = app.scene
        g = play.game
        ap.collect_all(app)
        ap.walk_to(app, g.maze.door)
        ap.type_word(app, g.word, ibus=True)
        ap.key(app, pygame.K_RETURN)
        ap.settle(app, 1.5)
        ap.settle(app, 0.5)
        ap.key(app, pygame.K_RETURN)
        self.assertIsInstance(play.overlay, VictoryOverlay)
        self.assertIsNone(app.store.saved)


    def _restart(self):
        """Simulate quitting and starting the program again (new App on the same save file)."""
        from pathlib import Path
        pygame.display.quit()
        return App(headless=True, audio=False, store=Store(Path(self.tmp) / "p.json"))

    def test_folytatas_resumes_mid_level_exactly(self):
        app = self.app
        app.new_game("hard", level=3, seed=5)
        g = app.scene.game
        target = next(iter(g.stones))
        ap.walk_to(app, target)                      # pick up (at least) one stone
        ap.settle(app, 0.5)
        self.assertGreaterEqual(len(g.collected), 1)
        before = g.to_dict()
        ap.key(app, pygame.K_ESCAPE)
        app.scene.confirm.on_yes()
        self.assertIsInstance(app.scene, MenuScene)
        app2 = self._restart()
        self.assertIn("Folytatás: 3. szint", app2.scene.buttons[0].label)
        app2.continue_game()
        play = app2.scene
        self.assertIsInstance(play, PlayScene)
        self.assertTrue(play.resumed)
        self.assertEqual(play.game.to_dict(), before)
        self.assertEqual(play.game.maze.grid, g.maze.grid)
        self.assertEqual(play.game.player, g.player)

    def test_folytatas_keeps_guess_state_and_wrong_tips(self):
        app = self.app
        app.new_game("easy", level=1, seed=8)
        g = app.scene.game
        ap.collect_all(app)
        ap.walk_to(app, g.maze.door)
        for _ in range(3):
            ap.type_word(app, "zzz", ibus=True)
            ap.key(app, pygame.K_RETURN)
        self.assertEqual((g.mode, g.wrong), ("guess", 3))
        before = g.to_dict()
        app.step(0.01, [pygame.event.Event(pygame.QUIT)])
        app.scene.persist()                          # what App.run() does on exit
        app2 = self._restart()
        app2.continue_game()
        g2 = app2.scene.game
        self.assertEqual(g2.to_dict(), before)
        self.assertEqual((g2.mode, g2.wrong, g2.stones), ("guess", 3, {}))
        self.assertTrue(app2.scene.typing)
        ap.type_word(app2, g2.word, ibus=True)
        ap.key(app2, pygame.K_RETURN)
        self.assertEqual(g2.mode, "open")

    def test_folytatas_after_finished_level_starts_next(self):
        app = self.app
        app.new_game("easy", level=1, seed=21)
        g = app.scene.game
        ap.collect_all(app)
        ap.walk_to(app, g.maze.door)
        ap.type_word(app, g.word, ibus=True)
        ap.key(app, pygame.K_RETURN)
        ap.settle(app, 1.6)
        self.assertIsInstance(app.scene.overlay, LevelOverlay)
        word, steps = g.word, g.total_steps
        app2 = self._restart()
        self.assertEqual(app2.store.saved["level"], 2)
        app2.continue_game()
        g2 = app2.scene.game
        self.assertEqual((g2.level, g2.total_steps), (2, steps))
        self.assertIn(word, g2.used_words)

    def test_broken_save_restarts_level(self):
        app = self.app
        app.store.saved = {"level": 4, "difficulty": "hard", "game": {"level": 4, "maze": "garbage"}}
        app.continue_game()
        self.assertIsInstance(app.scene, PlayScene)
        self.assertEqual((app.scene.game.level, app.scene.game.difficulty), (4, "hard"))
        self.assertFalse(app.scene.resumed)

    def test_anagram_typed_in_game(self):
        app = self.app
        app.new_game("easy", level=1, seed=3)
        play = app.scene
        g = play.game
        g.word, g.tokens = "kár", ["k", "aa", "r"]
        g.stones, g.collected, g.mode = {}, ["r", "aa", "k"], "guess"
        g.player = g.maze.door
        ap.type_word(app, "rák", ibus=True)
        ap.key(app, pygame.K_RETURN)
        self.assertEqual(g.mode, "open")
        self.assertEqual(g.word, "rák", "the found anagram is shown as the solution")


if __name__ == "__main__":
    unittest.main()
