import unittest

from tests import helpers  # noqa: F401
import validate_words as vw
from tuxorovas.engine import load_words
from tuxorovas.resources import words_path


class WordListTests(unittest.TestCase):
    def test_validator_passes(self):
        # the head-word look-up is enough here (full Hunspell needs the hunspell program or spylls)
        errors, warnings, counts, kind, used = vw.validate(words_path(), vw.Speller(headwords_only=True))
        self.assertEqual(errors, [])
        self.assertEqual(len(counts), 8)
        for c in counts:
            self.assertGreaterEqual(c, 30)
        self.assertTrue(all(used[t] > 0 for t in used), "every stone appears in some word")

    def test_levels_and_lengths(self):
        words = load_words(words_path())
        self.assertEqual(sorted(words), list(range(1, 9)))
        for lvl, entries in words.items():
            for w, toks in entries:
                self.assertEqual(len(toks), lvl + 2, w)
                self.assertEqual(w, w.lower())

    def test_validator_catches_mistakes(self):
        import tempfile
        from pathlib import Path
        bad = "kár:k.aa.r;kar:k.aa.r;xyz:x.y.z;nap:n.a.p;nap:n.a.p\n" + "\n".join(["alma:a.l.m.a"] * 7) + "\n"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "w.txt"
            p.write_text(bad, encoding="utf-8")
            errors, *_ = vw.validate(p, vw.Speller(dic="/nonexistent"))
        joined = "\n".join(errors)
        self.assertIn("'kar': code 'k.aa.r' reads as 'kár'", joined)
        self.assertIn("unknown token", joined)
        self.assertIn("duplicate", joined)
        self.assertIn("4 stones, level 3 needs 5", joined)


if __name__ == "__main__":
    unittest.main()
