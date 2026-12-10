import unittest

from tests import helpers  # noqa: F401
import pygame

from tuxorovas.keyinput import letter, typed_char


def kd(key=0, unicode="", mod=0, scancode=0):
    return pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode, mod=mod, scancode=scancode)


class KeyInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_ibus_style_events(self):
        # IBus + SDL2: key == 0, the character only in event.unicode
        for ch in "aábcdeéfghiíjklmnoóöőprstuúüűvz":
            self.assertEqual(typed_char(kd(0, ch)), ch)
            self.assertEqual(typed_char(kd(0, ch.upper())), ch)

    def test_keycode_only(self):
        # SDL2 key codes of printable keys are code points: 'é' arrives as key 0xE9
        for ch in "áéíóöőúüű":
            self.assertEqual(typed_char(kd(ord(ch), "")), ch)
        self.assertEqual(typed_char(kd(pygame.K_k, "")), "k")

    def test_physical_hungarian_keys_as_last_resort(self):
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_APOSTROPHE)), "á")
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_SEMICOLON)), "é")
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_0)), "ö")
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_BACKSLASH)), "ű")
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_Y)), "z")      # QWERTZ
        self.assertEqual(typed_char(kd(0, "", scancode=pygame.KSCAN_A)), "a")

    def test_not_letters(self):
        self.assertEqual(typed_char(kd(pygame.K_1, "1")), "")
        self.assertEqual(typed_char(kd(pygame.K_SPACE, " ")), "")
        self.assertEqual(typed_char(kd(pygame.K_a, "a", mod=pygame.KMOD_LCTRL)), "")
        self.assertEqual(typed_char(pygame.event.Event(pygame.KEYUP, key=pygame.K_a, unicode="a", mod=0)), "")

    def test_menu_letters(self):
        self.assertEqual(letter(kd(0, "m")), "m")
        self.assertEqual(letter(kd(pygame.K_s, "s")), "s")


if __name__ == "__main__":
    unittest.main()
