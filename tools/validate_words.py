#!/usr/bin/env python3
"""Check tuxorovas/assets/words.txt.

* every line is a level: level N has words of N + 2 stones (level 1: 3 ... level 8: 10)
* every entry is ``szó:kód``, the word is lower case Hungarian, every token of the code is a known stone
* decoding the tokens gives back the word exactly (gy.gy = ggy, sz.sz = ssz, ny.ny = nny, ...)
* no word appears twice
* (if available) the word is in the Hungarian spelling dictionary hu_HU: full Hunspell check with the
  ``hunspell`` program or the ``spylls`` Python package, otherwise a plain look-up of the head words in
  /usr/share/hunspell/hu_HU.dic (compound words may then be reported as "not found" - only a warning)

    python3 tools/validate_words.py [words.txt] [--strict] [--dic /path/hu_HU.dic] [--headwords]

Exit status 1 if there is an error (or a dictionary miss with --strict).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tuxorovas.runes import ALPHABET, TOKENS, decode, split_code  # noqa: E402

DEFAULT = ROOT / "tuxorovas" / "assets" / "words.txt"
LEVELS = 8
DIC_PATHS = ["/usr/share/hunspell/hu_HU.dic", "/usr/share/myspell/hu_HU.dic", "/usr/share/myspell/dicts/hu_HU.dic"]


def parse(path: Path) -> list[list[tuple[str, str]]]:
    levels = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        entries = []
        for item in line.strip().split(";"):
            if not item.strip():
                continue
            word, _, code = item.partition(":")
            entries.append((word.strip(), code.strip()))
        levels.append(entries)
    return levels


class Speller:
    """Best available Hungarian spell check; ``kind`` tells which one."""

    def __init__(self, dic: str | None = None, headwords_only: bool = False):
        self.kind = "none"
        self._check = None
        dic = dic or next((p for p in DIC_PATHS if Path(p).exists()), None)
        if dic and not Path(dic).exists():
            dic = None
        if shutil.which("hunspell") and dic and not headwords_only:
            self.kind = "hunspell"
            self._dic = dic[:-4]
            self._check = self._hunspell
            return
        if dic and not headwords_only:
            try:
                from spylls.hunspell import Dictionary
                d = Dictionary.from_files(dic[:-4])
                self.kind = "spylls"
                self._check = lambda words: {w: bool(d.lookup(w)) for w in words}
                return
            except Exception:  # spylls missing or failed
                pass
        if dic:
            heads = set()
            for line in Path(dic).read_text(encoding="utf-8", errors="replace").splitlines()[1:]:
                heads.add(line.split("/", 1)[0].split("\t", 1)[0].strip().lower())
            self.kind = "dic-headwords"
            self._check = lambda words: {w: w in heads for w in words}

    def _hunspell(self, words):
        out = subprocess.run(["hunspell", "-d", self._dic, "-l"], input="\n".join(words), capture_output=True,
                             text=True, check=False).stdout.split()
        bad = set(out)
        return {w: w not in bad for w in words}

    def check(self, words) -> dict[str, bool] | None:
        return self._check(list(words)) if self._check else None


def validate(path: Path = DEFAULT, speller: Speller | None = None):
    """Returns (errors, warnings, counts per level, speller kind)."""
    errors, warnings = [], []
    levels = parse(path)
    if len(levels) != LEVELS:
        errors.append(f"{len(levels)} levels instead of {LEVELS}")
    seen: dict[str, int] = {}
    all_words = []
    used = Counter()
    for lvl, entries in enumerate(levels, 1):
        want = lvl + 2
        for word, code in entries:
            where = f"{lvl}. szint, {word!r}"
            if word != word.lower():
                errors.append(f"{where}: not lower case")
            if not word or any(ch not in ALPHABET for ch in word):
                errors.append(f"{where}: letters outside the Hungarian alphabet")
            toks = split_code(code)
            bad = [t for t in toks if t not in TOKENS]
            if bad:
                errors.append(f"{where}: unknown token(s) {bad} in {code!r}")
                continue
            used.update(toks)
            if decode(toks) != word:
                errors.append(f"{where}: code {code!r} reads as {decode(toks)!r}")
            if len(toks) != want:
                errors.append(f"{where}: {len(toks)} stones, level {lvl} needs {want}")
            if word in seen:
                errors.append(f"{where}: duplicate (also on level {seen[word]})")
            seen[word] = lvl
            all_words.append(word)
        # words made of exactly the same stones: every one of them is accepted by the game
        groups: dict[tuple, list[str]] = {}
        for word, code in entries:
            groups.setdefault(tuple(sorted(split_code(code))), []).append(word)
        for g in groups.values():
            if len(g) > 1:
                warnings.append(f"{lvl}. szint: same stones (all accepted): {', '.join(g)}")
    unused = [t for t in TOKENS if not used[t]]
    if unused:
        warnings.append(f"stones never used: {unused}")
    speller = speller or Speller()
    res = speller.check(all_words)
    if res is not None:
        for w, ok in res.items():
            if not ok:
                warnings.append(f"not in hu_HU ({speller.kind}): {w}")
    counts = [len(e) for e in levels]
    return errors, warnings, counts, speller.kind, used


def main(argv=None) -> int:
    args = [a for a in (argv if argv is not None else sys.argv[1:])]
    strict = "--strict" in args
    dic = None
    if "--dic" in args:
        i = args.index("--dic")
        dic = args[i + 1]
        del args[i:i + 2]
    files = [a for a in args if not a.startswith("--")]
    path = Path(files[0]) if files else DEFAULT
    errors, warnings, counts, kind, used = validate(path, Speller(dic, "--headwords" in args))
    print(f"{path}")
    for i, c in enumerate(counts, 1):
        print(f"  {i}. szint ({i + 2} kő): {c} szó")
    print(f"  összesen: {sum(counts)} szó, spell check: {kind}")
    print("  least used stones:", ", ".join(f"{t}={used[t]}" for t in sorted(TOKENS, key=lambda t: used[t])[:8]))
    for w in warnings:
        print("  WARNING:", w)
    for e in errors:
        print("  ERROR:", e)
    dict_miss = any(w.startswith("not in hu_HU") for w in warnings)
    ok = not errors and not (strict and dict_miss)
    print("  OK" if ok else "  FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
