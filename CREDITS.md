# Forrásmegjelölés / Credits

Szerző / Author: **Siposs Attila** <sipiatti@gmail.com>. A játék vibe coding technikával, a Grok Bot segítségével készült.

| Elem | Fájlok | Forrás | Licenc |
|---|---|---|---|
| Rovásmester pingvin (normál, vidám varázspálcával, szomorú, kővel, koronás) | `tuxorovas/assets/penguins/*.png`, `assets/svg/wizard*.svg` | saját rajz, `tools/make_assets.py` a Tuxo-család közös rajzkódjával (`tools/tuxo_art.py`, TuxoMinerből) | **CC0 1.0** |
| Rováskő, kő hátoldala, jégfal, padló, kezdőhely, ajtók (zárt / lakat nélküli / nyitott), alkalmazásikon | `tuxorovas/assets/tiles/*.png`, `assets/svg/tile_*.svg`, `assets/icons/tuxorovas.png`, `data/icons/*` | saját rajz, `tools/make_assets.py` | **CC0 1.0** |
| Rovásjelek képei | `tuxorovas/assets/runes/*.png`, `assets/svg/rune_*.svg` | a Noto Sans Old Hungarian körvonalaiból rajzolva (`tools/make_assets.py`) | SIL OFL 1.1 (a betűkészlet licence) |
| Felületi ikonok (zene, hangszóró, kérdőjel, ház, kupa, csillag, nyilak, …) | `tuxorovas/assets/icons/*.png` | a TuxoMinerből (saját rajz) | **CC0 1.0** |
| Hangeffektek és zene („Bányászpingvin”, „Jégbánya”) | `tuxorovas/assets/sounds/*.wav`, `assets/music/*.ogg` | a TuxoMinerből (kódból szintetizálva) | **CC0 1.0** |
| A tatárlakai korong rajza | `tuxorovas/assets/images/korong.png` | az eredeti Rováslabirintus játékból (2012) | ld. az eredeti játékot |
| **Noto Sans Old Hungarian** betűkészlet | `tuxorovas/assets/fonts/NotoSansOldHungarian-Regular.ttf` | Copyright 2022 The Noto Project Authors, https://github.com/notofonts/old-hungarian | **SIL Open Font License 1.1**, `assets/fonts/OFL-NotoSansOldHungarian.txt` |
| **Baloo 2** betűkészlet (500, 700, 800) | `tuxorovas/assets/fonts/Baloo2-*.ttf` | Copyright 2019 The Baloo 2 Project Authors, https://github.com/EkType/Baloo2 | **SIL Open Font License 1.1**, `assets/fonts/OFL-Baloo2.txt` |
| Játékmotor | nincs mellékelve | pygame, https://www.pygame.org | LGPL 2.1 |

**A játék ötlete:** a TuxoRovás a szerző saját, 2012-es *Rováslabirintus* (Tkinter) játékának új változata,
új grafikával és bővített szólistával. A labirintus-generátor eredetileg Joe Wingbermuehle Python labirintus-
generátorán alapult (http://joewing.net/programs/games/python/maze.py); a TuxoRovás egy saját, iteratív
változatot használ.

"Tux" the Linux penguin was originally drawn by Larry Ewing using The GIMP. The TuxoRovás penguin is an independent drawing in a similar spirit.
