# TuxoRovás 🐧

Vidám, pingvines **labirintusjáték rovásjelekkel** Python 3 + pygame alapon: a 2012-es *Rováslabirintus*
modern, Tuxo-stílusú feldolgozása. A játék csak magyarul szól, hiszen a rovás és a szavak is magyarok.
A Tuxo játékcsalád tagja a [Tuxdoku](https://github.com/sipiatti/tuxdoku), a [TuxoMage](https://github.com/sipiatti/tuxomage),
a [TuxoFlood](https://github.com/sipiatti/tuxoflood), a TuxBone és a TuxoMiner mellett.

> **Szerző:** Siposs Attila <sipiatti@gmail.com>  
> A játék *vibe coding* technikával, a **Grok Bot** segítségével készült.

![Játék közben](screenshots/02_play_easy.png)

## A játék

Tux, a rovásmester pingvin egy **nyolcszintes labirintusba** tévedt. Minden szint kijárati ajtaját mágikus lakat zárja.

* A labirintusban **rováskövek** vannak. Lépj rájuk, hogy felvedd őket: a megszerzett kövek lent, a **kőtartóban** gyűlnek.
* Ha mind megvan, **lehull a lakat**. Állj az ajtóra vagy mellé, és **gépeld be a kövekből kirakható szót**, majd Enter.
  Backspace-szel javíthatsz, rossz tippnél a mező kiürül.
* A helyes szóra **kinyílik az ajtó**. Lépj rá, és jön a következő szint. A 8. szint után kijutottál!
* Az ajtón **zárva is átmehetsz**, mert előfordul, hogy egy kő csak mögötte érhető el.
* Az 1. szinten 3 kő van, szintenként eggyel több, a 8. szinten 10. A labirintus is nő (13 × 13-tól 27 × 27-ig).

### Nehézség

| | Könnyű | Nehéz |
|---|---|---|
| A megszerzett kövek alatt | a **latin betű** is látszik | csak a rovásjel |
| Rossz tipp után | 2. tipptől segítség a hosszú mássalhangzóhoz, a 3. tipptől az első betű | 2. tipptől segítség a hosszú mássalhangzóhoz |

### Jó tudni

* A kövek össze-vissza sorrendben kerülnek elő, a szót neked kell kirakni belőlük (anagramma).
  Ha a szint szólistájában több szó is pontosan ugyanazokból a kövekből áll (például *kár* és *rák*), bármelyik jó.
* A **kétjegyű betűk** (cs, gy, ly, ny, sz, ty, zs) és a **hosszú magánhangzók** (á, é, í, ó, ő, ú, ű) külön rovásjelek.
* A **hosszú mássalhangzó két kő**: meggy = m + e + gy + gy, toll = t + o + l + l, hattyú = h + a + ty + ty + ú.
* A szint végén a megfejtést rovással, **jobbról balra** írva is megmutatja a játék.

### Irányítás

| Billentyű | Hatás |
|---|---|
| Nyilak (nyomva tartva folyamatosan) | lépés |
| Betűk, Backspace, Enter | tipp az ajtónál (ékezetes betűkkel) |
| Esc | vissza a menübe (rákérdez) |
| F1 | súgó (a rovás ábécével és a tatárlakai koronggal) |
| M / S | zene / hangok ki-be (gépelés közben nem, ott ezek a szó betűi) |
| F11 | teljes képernyő |

* **IBus / magyar billentyűzet:** a játék kikapcsolja az SDL szövegbevitelt (`pygame.key.stop_text_input()`),
  és a leütött betűt a billentyűeseményből olvassa: először az `event.unicode`, aztán a billentyűkód, végső esetben
  a magyar billentyűzet fizikai gombja. Így akkor is lehet gépelni, ha az IBus a billentyűkódot elnyeli (`key == 0`).
  A *õ / û* (Latin-1) betűt a játék *ő / ű*-nek veszi.
* A menüben a **Folytatás** gomb pontosan onnan folytatja a játékot, ahol abbahagytad: ugyanaz a labirintus,
  ugyanott áll Tux, megvannak a felvett kövek, az ajtó állapota (lakatos / lakat nélküli / nyitott), a rossz tippek
  száma, a nehézség és a szint. A játék kilépéskor, a menübe lépéskor, kőfelvételkor és tippeléskor ment.
  Ha egy szintet befejeztél, a Folytatás a következő szint elejéről indít.
* Beállítások és haladás: `~/.local/share/tuxorovas/progress.json` (vagy `$XDG_DATA_HOME/tuxorovas`, illetve `$TUXOROVAS_DATA_DIR`).

## Telepítés

Debian / Ubuntu / Linux Mint csomag a [kiadások](https://github.com/sipiatti/tuxorovas/releases) között:

```bash
sudo apt install ./tuxorovas_0.1.0_all.deb
tuxorovas
```

A csomag a `python3-pygame` csomagot húzza be, a menübe a *Játékok* közé kerül.

## Futtatás forrásból

```bash
git clone https://github.com/sipiatti/tuxorovas.git
cd tuxorovas
python3 -m tuxorovas                 # kell hozzá: sudo apt install python3-pygame (vagy pip install -r requirements.txt)
./tuxorovas.sh --fullscreen --mute   # ugyanez az indítóval
```

* Tesztek (képernyő nélkül, az SDL „dummy” meghajtójával): `python3 -m unittest`
* Teljes játék gépi végigjátszása mindkét nehézségen, közben kilépés + Folytatás: `python3 tools/autoplay.py`
* Debian-csomag építése: `packaging/build_deb.sh` → `dist/tuxorovas_0.1.0_all.deb` (csak `dpkg-deb` kell, sudo nem)

## Szólista

`tuxorovas/assets/words.txt`: soronként egy szint, `szó:kód` párok `;`-vel elválasztva. A kód pontokkal elválasztott
kőnevekből áll: `a aa(á) b c cs d e ee(é) f g gy h i ii(í) j k l ly m n ny o oo(ó) oe(ö) ooe(ő) p r s sz t ty u uu(ú) ue(ü) uue(ű) v z zs`.

* Szintenként 30 gyakori magyar szó (összesen 240), kisbetűvel, tulajdonnevek nélkül.
* A szavakat a `tools/make_words.py` írja ki (ott lehet bővíteni), a kódokat automatikusan képezi
  (a hosszú mássalhangzó két kő), az összetett szavaknál kivétellista van (kis+szék = s + sz).
* Ellenőrzés: `python3 tools/validate_words.py` – érvényes kövek, a kód visszaolvasva pontosan a szót adja,
  a kövek száma illik a szinthez, nincs ismétlődés, és a szó benne van a magyar helyesírási szótárban (hu_HU).
  Teljes Hunspell-ellenőrzéshez a `hunspell` program vagy a `spylls` Python-csomag kell, nélkülük csak a
  `hu_HU.dic` címszavait nézi (így néhány összetett szó csak figyelmeztetést kap).

## A rovásjelek

A kövek a **Noto Sans Old Hungarian** betűkészlet (SIL OFL 1.1) jeleiből készülnek: a `tools/make_assets.py`
a betűkészlet körvonalaiból rajzolja meg őket, a hagyományos, **jobbról balra** írt alakban. Így a játék nem függ
a rendszer szövegmegjelenítésétől, és sosem jelenik meg üres négyzet („tofu”) a betű helyén.
A választott jelek megegyeznek az eredeti játék betűkészlet-táblájával (`betukeszlet.png`).

| Betű | Token | Rovás | Unicode | Név (OLD HUNGARIAN CAPITAL LETTER …) |
|---|---|---|---|---|
| a | `a` | 𐲀 | U+10C80 | A |
| á | `aa` | 𐲁 | U+10C81 | AA |
| b | `b` | 𐲂 | U+10C82 | EB |
| c | `c` | 𐲄 | U+10C84 | EC |
| cs | `cs` | 𐲆 | U+10C86 | ECS |
| d | `d` | 𐲇 | U+10C87 | ED |
| e | `e` | 𐲉 | U+10C89 | E |
| é | `ee` | 𐲋 | U+10C8B | EE |
| f | `f` | 𐲌 | U+10C8C | EF |
| g | `g` | 𐲍 | U+10C8D | EG |
| gy | `gy` | 𐲎 | U+10C8E | EGY |
| h | `h` | 𐲏 | U+10C8F | EH |
| i | `i` | 𐲐 | U+10C90 | I |
| í | `ii` | 𐲑 | U+10C91 | II |
| j | `j` | 𐲒 | U+10C92 | EJ |
| k | `k` | 𐲓 | U+10C93 | EK |
| l | `l` | 𐲖 | U+10C96 | EL |
| ly | `ly` | 𐲗 | U+10C97 | ELY |
| m | `m` | 𐲘 | U+10C98 | EM |
| n | `n` | 𐲙 | U+10C99 | EN |
| ny | `ny` | 𐲚 | U+10C9A | ENY |
| o | `o` | 𐲛 | U+10C9B | O |
| ó | `oo` | 𐲜 | U+10C9C | OO |
| ö | `oe` | 𐲞 | U+10C9E | RUDIMENTA OE |
| ő | `ooe` | 𐲟 | U+10C9F | OEE |
| p | `p` | 𐲠 | U+10CA0 | EP |
| r | `r` | 𐲢 | U+10CA2 | ER |
| s | `s` | 𐲤 | U+10CA4 | ES |
| sz | `sz` | 𐲥 | U+10CA5 | ESZ |
| t | `t` | 𐲦 | U+10CA6 | ET |
| ty | `ty` | 𐲨 | U+10CA8 | ETY |
| u | `u` | 𐲪 | U+10CAA | U |
| ú | `uu` | 𐲫 | U+10CAB | UU |
| ü | `ue` | 𐲭 | U+10CAD | RUDIMENTA UE |
| ű | `uue` | 𐲬 | U+10CAC | NIKOLSBURG UE |
| v | `v` | 𐲮 | U+10CAE | EV |
| z | `z` | 𐲯 | U+10CAF | EZ |
| zs | `zs` | 𐲰 | U+10CB0 | EZS |

Az *ö, ü, ű* jeléből a Unicode kettőt-kettőt is ismer (Nikolsburgi ábécé, Rudimenta); a játék a mai
(Forrai-féle) rovásábécét követi, ahogy a régi játék is: **ö = RUDIMENTA OE, ü = RUDIMENTA UE, ű = NIKOLSBURG UE**.
A *k* a mai ábécé szerinti **EK** jel (az *AK* változat nem szerepel).

## Grafika és hang

* A grafika (pingvin, kövek, labirintus, ajtók, ikon): `python3 tools/make_assets.py` (kell hozzá: `cairosvg`, `fonttools`).
* Ellenőrző lap az összes rovásjelről: `python3 tools/rune_sheet.py lap.png`
* Képernyőképek képernyő nélkül: `python3 tools/screenshots.py`
* A hangok és a zene a TuxoMiner saját (CC0) hangjai. Részletek: [CREDITS.md](CREDITS.md).

## Licenc

MIT © 2026 Siposs Attila, lásd [LICENSE](LICENSE). A betűkészletek SIL Open Font License 1.1 alatt állnak.
