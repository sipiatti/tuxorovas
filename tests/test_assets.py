import unittest

from tests import helpers  # noqa: F401
import pygame

from tuxorovas import art
from tuxorovas.resources import ASSETS, rune_font
from tuxorovas.runes import TOKENS, char


class AssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1, 1))

    def test_every_rune_image_has_ink(self):
        for tok in TOKENS:
            img = pygame.image.load(str(ASSETS / "runes" / f"{tok}.png"))
            r = img.get_bounding_rect()
            self.assertGreater(r.w * r.h, 300, tok)

    def test_rune_images_are_different(self):
        seen = {}
        for tok in TOKENS:
            raw = pygame.image.tostring(pygame.image.load(str(ASSETS / "runes" / f"{tok}.png")), "RGBA")
            self.assertNotIn(raw, seen, f"{tok} looks exactly like {seen.get(raw)}")
            seen[raw] = tok

    def test_font_has_every_letter(self):
        f = rune_font(40)
        tofu = pygame.image.tostring(f.render("\U0010FFFD", True, (0, 0, 0)), "RGBA")
        for tok in TOKENS:
            img = f.render(char(tok), True, (0, 0, 0))
            self.assertNotEqual(pygame.image.tostring(img, "RGBA"), tofu, tok)
            self.assertGreater(img.get_bounding_rect().w, 0, tok)

    def test_stone_surfaces(self):
        for tok in list(TOKENS) + [None]:
            s = art.stone(tok, 64)
            self.assertEqual(s.get_size(), (64, 64))

    def test_bundled_files(self):
        for rel in ("fonts/NotoSansOldHungarian-Regular.ttf", "fonts/OFL-NotoSansOldHungarian.txt",
                    "fonts/Baloo2-Bold.ttf", "fonts/OFL-Baloo2.txt", "images/korong.png", "words.txt",
                    "tiles/stone_back.png", "tiles/door_locked.png", "penguins/wizard.png", "icons/tuxorovas.png"):
            self.assertTrue((ASSETS / rel).exists(), rel)


if __name__ == "__main__":
    unittest.main()
