#!/usr/bin/env python3
"""Write tuxorovas/assets/words.txt from the curated word lists below.

One line per level (level 1 = 3 stones ... level 8 = 10 stones), ``szó:kód`` entries joined by ``;``.
The code is generated with :func:`tuxorovas.runes.encode` (long consonants = two stones), except for
the few compound words in OVERRIDES whose stones follow the word boundary (kis+szék = s + sz).

Edit the lists, run this script, then check with ``python3 tools/validate_words.py``.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tuxorovas.runes import encode  # noqa: E402

LEVELS = {
    1: """kár rák tél nyár kék apa anya kéz láb vas sas nyúl bab haj víz nap hegy szív lap szék gyár tyúk juh
          csúcs ház tej tűz fül eső lány""",
    2: """kutya toll répa üveg teve kapa pénz róka kulcs kávé kacsa liba alma meggy papa mama fogó rajz széna kuka
          autó kapu szőlő erdő falu könyv ajtó hajó cipő gólya""",
    3: """lámpa asztal kenyér torta papír zacskó tábla vonat motor újság villa kanál udvar szőnyeg mobil doboz munka
          kerék mosdó kabát sapka csavar szalma konyha csengő gyertya macska király hattyú kesztyű""",
    4: """nadrág kisszék kanapé bakancs palack libegő hegycsúcs herceg télapó iskola ceruza laptop pecsenye festék
          csillag tenger citrom vacsora szekrény barack uborka kastély esernyő szappan narancs függöny tűzhely
          sárkány hegedű furulya""",
    5: """krumpli zivatar kerítés pulóver tudomány stadion elefánt telefon főzőlap pingvin karácsony templom tulipán
          hóember kalapács vonalzó nagymama testvér korcsolya fogkefe mosógép porszívó fagylalt sütemény oroszlán
          papagáj kenguru hóvirág kulcslyuk bicikli""",
    6: """tusfürdő zsebkendő mérkőzés krokodil villamos gombostű kukorica kenőolaj esőköpeny mesekönyv szivárvány
          hálószoba zseblámpa játszótér homokozó csokoládé mandarin csütörtök vasárnap pillangó vitorlás trombita
          nyakkendő kerékpár gyümölcslé szitakötő sündisznó kismacska esőkabát cukrászda""",
    7: """sárgarépa savanyúság navigáció paradicsom tolltartó törölköző televízió számítógép fényképező repülőgép
          palacsinta fürdőszoba gyöngyvirág margaréta levendula karácsonyfa rénszarvas mentőautó teherautó
          bábszínház gyógyszertár pályaudvar repülőtér állatkert szeptember gumicsizma csokitorta kézilabda
          sakktábla csavarhúzó""",
    8: """túrógombóc mókuskerék napraforgó bevásárlás elektromos hűtőszekrény ébresztőóra építőkocka napszemüveg
          petrezselyem vöröshagyma görögdinnye sárgadinnye mennydörgés matematika születésnap kirándulás
          úszómedence helikopter közlekedés jelzőlámpa jegesmedve dinoszaurusz kockacukor virágcserép
          csillagszóró kosárlabda labdarúgás madáretető madárfészek""",
}

# compound words whose stones follow the word boundary instead of the long-consonant rule
OVERRIDES = {"kisszék": "k.i.s.sz.ee.k"}


def main() -> None:
    lines = []
    for lvl in sorted(LEVELS):
        entries = []
        for w in LEVELS[lvl].split():
            code = OVERRIDES.get(w) or ".".join(encode(w))
            entries.append(f"{w}:{code}")
        lines.append(";".join(entries))
    out = ROOT / "tuxorovas" / "assets" / "words.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written", out, [len(LEVELS[k].split()) for k in sorted(LEVELS)])


if __name__ == "__main__":
    main()
