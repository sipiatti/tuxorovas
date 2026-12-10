import unicodedata
import unittest

from tests import helpers  # noqa: F401
from tuxorovas.runes import CODEPOINT, LATIN, RUNES, TOKENS, UNAME, char, decode, encode, same_stones


class RuneTests(unittest.TestCase):
    def test_38_tokens_of_the_old_game(self):
        old = ["a", "aa", "b", "c", "cs", "d", "e", "ee", "f", "g", "gy", "h", "i", "ii", "j", "k", "l", "ly", "m",
               "n", "ny", "o", "oo", "oe", "ooe", "p", "r", "s", "sz", "t", "ty", "u", "uu", "ue", "uue", "v", "z",
               "zs"]
        self.assertEqual(list(TOKENS), old)

    def test_unicode_names_and_block(self):
        for tok in TOKENS:
            cp = CODEPOINT[tok]
            self.assertTrue(0x10C80 <= cp <= 0x10CB2, tok)
            self.assertEqual(unicodedata.name(chr(cp)), UNAME[tok])
        self.assertEqual(len(set(CODEPOINT.values())), len(TOKENS), "every letter has its own rune")

    def test_key_letters(self):
        self.assertEqual(unicodedata.name(char("f")), "OLD HUNGARIAN CAPITAL LETTER EF")
        self.assertEqual(unicodedata.name(char("ly")), "OLD HUNGARIAN CAPITAL LETTER ELY")
        self.assertEqual(unicodedata.name(char("o")), "OLD HUNGARIAN CAPITAL LETTER O")
        self.assertEqual(unicodedata.name(char("oo")), "OLD HUNGARIAN CAPITAL LETTER OO")
        self.assertEqual(unicodedata.name(char("sz")), "OLD HUNGARIAN CAPITAL LETTER ESZ")

    def test_decode_long_consonants(self):
        self.assertEqual(decode("m.e.gy.gy"), "meggy")
        self.assertEqual(decode("a.sz.sz.o.ny"), "asszony")
        self.assertEqual(decode("d.i.ny.ny.e"), "dinnye")
        self.assertEqual(decode("h.a.ty.ty.uu"), "hattyú")
        self.assertEqual(decode("t.o.l.l"), "toll")
        self.assertEqual(decode("k.i.s.sz.ee.k"), "kisszék")

    def test_encode(self):
        cases = {"alma": "a.l.m.a", "ló": "l.oo", "könyv": "k.oe.ny.v", "cukor": "c.u.k.o.r",
                 "asszony": "a.sz.sz.o.ny", "meggy": "m.e.gy.gy", "függöny": "f.ue.g.g.oe.ny",
                 "kulcslyuk": "k.u.l.cs.ly.u.k", "petrezselyem": "p.e.t.r.e.zs.e.ly.e.m", "tűz": "t.uue.z"}
        for w, code in cases.items():
            self.assertEqual(".".join(encode(w)), code, w)
            self.assertEqual(decode(encode(w)), w)

    def test_latin_letters(self):
        self.assertEqual("".join(LATIN[t] for t in ("aa", "ee", "ii", "oo", "oe", "ooe", "uu", "ue", "uue")),
                         "áéíóöőúüű")
        self.assertEqual(len(RUNES), 38)

    def test_same_stones(self):
        self.assertTrue(same_stones(["k", "aa", "r"], ["r", "aa", "k"]))
        self.assertFalse(same_stones(["k", "a", "r"], ["r", "aa", "k"]))


if __name__ == "__main__":
    unittest.main()
