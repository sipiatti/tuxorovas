# Változások

## 0.1.0 – 2026-12-10

* A 2012-es Rováslabirintus (Tkinter) újraírása pygame-ben, Tuxo-stílusban: Tux, a rovásmester pingvin.
* Valódi Unicode rovásjelek (Old Hungarian, U+10C80–U+10CFF) a Noto Sans Old Hungarian betűkészletből.
* Két nehézség: Könnyű (latin betű a megszerzett kövek alatt) és Nehéz (csak rovásjelek).
* A tipp közvetlenül a billentyűzetről jön (IBus mellett is), ékezetes betűkkel.
* Bővített szólista: szintenként 30 gyakori magyar szó (240 szó), ellenőrző szkripttel.
* Súgó a tatárlakai koronggal és az új rovás ábécével.
* A Folytatás pontosan visszaállítja a félbehagyott szintet: labirintus, Tux helye, felvett kövek, ajtó állapota,
  rossz tippek, nehézség és szint.
* Anagrammák: a szint bármelyik, pontosan ugyanazokból a kövekből álló szava elfogadott (kár / rák).
* Könnyű szinten a 3. rossz tipp után a játék megmutatja a szó első betűjét.
* Debian-csomag (`packaging/build_deb.sh`), menübejegyzés, ikonok, kézikönyvoldal.
