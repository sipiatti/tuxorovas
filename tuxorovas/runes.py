"""Rovás (Old Hungarian) letters: game tokens, Latin letters, Unicode characters and the word codes.

A word in ``words.txt`` is written as dot-separated *tokens*, one token per rune stone:

    a aa b c cs d e ee f g gy h i ii j k l ly m n ny o oo oe ooe p r s sz t ty u uu ue uue v z zs

Long (double) consonants are two stones, just as in rovás writing: ``meggy = m.e.gy.gy``,
``asszony = a.sz.sz.o.ny``.  When decoding, a doubled digraph is written the Hungarian way
(gy+gy -> ggy, sz+sz -> ssz, ny+ny -> nny ...).

The Unicode characters are the OLD HUNGARIAN CAPITAL LETTERs (U+10C80-U+10CB2).  The choice
for ö / ü / ű follows the modern (Forrai-style) rovás alphabet that the original
Rováslabirintus chart (files/betukeszlet.png) also uses:
ö = RUDIMENTA OE, ü = RUDIMENTA UE, ű = NIKOLSBURG UE, k = EK.
"""
from __future__ import annotations

# token, Latin letter, code point, Unicode name (without "OLD HUNGARIAN CAPITAL LETTER ")
RUNES: list[tuple[str, str, int, str]] = [
    ("a", "a", 0x10C80, "A"),
    ("aa", "á", 0x10C81, "AA"),
    ("b", "b", 0x10C82, "EB"),
    ("c", "c", 0x10C84, "EC"),
    ("cs", "cs", 0x10C86, "ECS"),
    ("d", "d", 0x10C87, "ED"),
    ("e", "e", 0x10C89, "E"),
    ("ee", "é", 0x10C8B, "EE"),
    ("f", "f", 0x10C8C, "EF"),
    ("g", "g", 0x10C8D, "EG"),
    ("gy", "gy", 0x10C8E, "EGY"),
    ("h", "h", 0x10C8F, "EH"),
    ("i", "i", 0x10C90, "I"),
    ("ii", "í", 0x10C91, "II"),
    ("j", "j", 0x10C92, "EJ"),
    ("k", "k", 0x10C93, "EK"),
    ("l", "l", 0x10C96, "EL"),
    ("ly", "ly", 0x10C97, "ELY"),
    ("m", "m", 0x10C98, "EM"),
    ("n", "n", 0x10C99, "EN"),
    ("ny", "ny", 0x10C9A, "ENY"),
    ("o", "o", 0x10C9B, "O"),
    ("oo", "ó", 0x10C9C, "OO"),
    ("oe", "ö", 0x10C9E, "RUDIMENTA OE"),
    ("ooe", "ő", 0x10C9F, "OEE"),
    ("p", "p", 0x10CA0, "EP"),
    ("r", "r", 0x10CA2, "ER"),
    ("s", "s", 0x10CA4, "ES"),
    ("sz", "sz", 0x10CA5, "ESZ"),
    ("t", "t", 0x10CA6, "ET"),
    ("ty", "ty", 0x10CA8, "ETY"),
    ("u", "u", 0x10CAA, "U"),
    ("uu", "ú", 0x10CAB, "UU"),
    ("ue", "ü", 0x10CAD, "RUDIMENTA UE"),
    ("uue", "ű", 0x10CAC, "NIKOLSBURG UE"),
    ("v", "v", 0x10CAE, "EV"),
    ("z", "z", 0x10CAF, "EZ"),
    ("zs", "zs", 0x10CB0, "EZS"),
]

TOKENS: tuple[str, ...] = tuple(r[0] for r in RUNES)
LATIN: dict[str, str] = {r[0]: r[1] for r in RUNES}
CODEPOINT: dict[str, int] = {r[0]: r[2] for r in RUNES}
UNAME: dict[str, str] = {r[0]: "OLD HUNGARIAN CAPITAL LETTER " + r[3] for r in RUNES}
TOKEN_OF_LATIN: dict[str, str] = {v: k for k, v in LATIN.items()}
DIGRAPHS = ("cs", "gy", "ly", "ny", "sz", "ty", "zs")
VOWELS = frozenset("aáeéiíoóöőuúüű")
#: letters that can be typed as a guess
ALPHABET = frozenset("aábcdeéfghiíjklmnoóöőprstuúüűvz" + "y")

#: pairs that look alike and deserve a second look (shown in the help)
LOOKALIKES = [("f", "ly"), ("o", "oo"), ("e", "ee"), ("oe", "ooe"), ("ue", "uue"), ("u", "uu"), ("s", "sz"),
              ("g", "l"), ("d", "i"), ("t", "ty")]


def char(token: str) -> str:
    """The Old Hungarian character of a token."""
    return chr(CODEPOINT[token])


def split_code(code: str) -> list[str]:
    return [t for t in code.strip().split(".") if t]


def decode(tokens) -> str:
    """Tokens -> Hungarian spelling (gy.gy -> ggy, sz.sz -> ssz, ...)."""
    if isinstance(tokens, str):
        tokens = split_code(tokens)
    out = []
    prev = None
    for tok in tokens:
        if tok not in LATIN:
            raise ValueError(f"unknown token: {tok!r}")
        lat = LATIN[tok]
        if tok == prev and tok in DIGRAPHS:
            out[-1] = lat[0]            # gy + gy is written "ggy" (only the first letter is doubled)
        out.append(lat)
        prev = tok
    return "".join(out)


_LONG = {d[0] + d: d for d in DIGRAPHS}          # "ggy" -> "gy", "ssz" -> "sz", ...


def encode(word: str) -> list[str]:
    """Hungarian spelling -> tokens (greedy; long digraphs become two stones)."""
    w = word.lower()
    i, out = 0, []
    while i < len(w):
        tri = w[i:i + 3]
        if tri in _LONG:
            out += [_LONG[tri], _LONG[tri]]
            i += 3
            continue
        di = w[i:i + 2]
        if di in DIGRAPHS:
            out.append(di)
            i += 2
            continue
        ch = w[i]
        if ch not in TOKEN_OF_LATIN:
            raise ValueError(f"letter {ch!r} of {word!r} has no rovás stone")
        out.append(TOKEN_OF_LATIN[ch])
        i += 1
    return out


def same_stones(a, b) -> bool:
    """True if two token lists use exactly the same stones (in any order)."""
    return sorted(a) == sorted(b)
