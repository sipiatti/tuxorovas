"""All Hungarian texts of the game (the game is Hungarian only)."""

DIFF_NAME = {"easy": "Könnyű", "hard": "Nehéz"}
DIFF_INFO = {
    "easy": "Könnyű: a megszerzett kövek alatt a latin betű is látszik.",
    "hard": "Nehéz: csak a rovásjelek látszanak – fejből kell tudnod őket.",
}

SUBTITLE = "Pingvines labirintus rovásjelekkel"

MSG = {
    "intro": "Gyűjtsd össze a rovásköveket! Ha mind megvan, lehull a lakat a kijárati ajtóról.",
    "resumed": "Folytatod a(z) {l}. szintet: {k} / {n} rováskő már nálad van.",
    "level": "{l}. szint: {n} rováskő vár rád. Keresd meg mindet!",
    "stone": "Megvan egy kő! ({k} / {n})",
    "stone_easy": "Megvan a(z) „{x}” kő! ({k} / {n})",
    "unlocked": "Az összes kő megvan, a lakat lehullott! Menj az ajtóhoz, és írd be a szót.",
    "door_zone": "Gépeld be a kövekből kirakható szót, majd nyomj Entert!",
    "left_zone": "A tipp beírásához állj az ajtóra vagy mellé.",
    "locked_walk": "Az ajtó még zárva van, de átmehetsz rajta.",
    "wrong": "Nem ez a szó. Próbáld újra!",
    "wrong_long": "Tipp: két egyforma mássalhangzó-kő hosszú mássalhangzót jelöl (gy + gy = ggy, l + l = ll).",
    "wrong_first": "Súgás: a szó első betűje „{x}”.",
    "correct": "Ügyes! Kinyílt az ajtó – lépj rá!",
    "need_door": "Előbb gyűjtsd össze az összes követ!",
    "need_near": "Állj az ajtóra vagy mellé, ott tudod beírni a szót.",
    "empty": "Írj be egy szót, aztán nyomj Entert!",
    "typing": "Gépelés közben az M és az S betű a szóhoz tartozik.",
}

HELP_SECTIONS = [
    ("A játék célja", [
        "Tux, a rovásmester pingvin egy nyolcszintes labirintusba tévedt. Minden szint kijárati ajtaját "
        "mágikus lakat zárja, amelyet csak a rováskövek ereje nyit ki.",
    ]),
    ("Így játssz", [
        "• A nyilakkal lépkedsz (nyomva tartva Tux folyamatosan megy). Lépj rá a rováskövekre, hogy "
        "felvedd őket. A megszerzett kövek lent, a kőtartóban gyűlnek.",
        "• Ha az összes követ összegyűjtötted, lehull a lakat az ajtóról.",
        "• Állj az ajtóra vagy mellé, és gépeld be a kövekből kirakható szót ékezetekkel együtt, majd nyomj "
        "Entert. Backspace-szel javíthatsz. Rossz tippnél a mező kiürül, és újra próbálkozhatsz.",
        "• A helyes szóra kinyílik az ajtó. Lépj rá, és jön a következő szint. A 8. szint után kijutottál!",
        "• Az ajtón zárva is átmehetsz, mert előfordul, hogy egy kő csak mögötte érhető el.",
    ]),
    ("Nehézség", [
        "Könnyű: a megszerzett kövek alatt a latin betű is látszik. Nehéz: csak a rovásjelek látszanak, "
        "itt már fejből kell tudnod a betűket. Szintenként eggyel több a kő: az 1. szinten 3, a 8. szinten 10.",
    ]),
    ("Jó tudni", [
        "• A kövek össze-vissza sorrendben kerülnek elő, a szót neked kell kirakni belőlük.",
        "• A kétjegyű betűk (cs, gy, ly, ny, sz, ty, zs) és a hosszú magánhangzók (á, é, í, ó, ő, ú, ű) "
        "külön rovásjelek, egy-egy kövön.",
        "• A hosszú mássalhangzó két kő: meggy = m + e + gy + gy, toll = t + o + l + l, "
        "hattyú = h + a + ty + ty + ú.",
        "• A rovást jobbról balra írjuk. A szint végén így, jobbról balra mutatjuk meg a megfejtést.",
    ]),
    ("Irányítás", [
        "Nyilak: lépés  ·  betűk, Backspace, Enter: tipp az ajtónál  ·  Esc: menü  ·  F1: súgó  ·  "
        "M / S: zene / hangok ki-be (gépelés közben nem)  ·  F11: teljes képernyő",
    ]),
]

KORONG_TITLE = "A tatárlakai korong"
KORONG_TEXT = [
    "A kőtartóban a még meg nem talált kövek hátoldalán a tatárlakai korong képe látható. A kis, kerek "
    "agyagkorongot 1961-ben találták az erdélyi Tatárlaka (Tărtăria) határában, a Kr. e. 6. évezred második "
    "felére keltezett újkőkori leletek között.",
    "A rajta látható jelek a világ egyik legrégebbi ismert írásszerű jelsora. Eredetükről és jelentésükről ma "
    "is élénk vita folyik, a korong pedig fontos régészeti emlék. Jó emlékeztető arra, milyen régóta "
    "rónak az emberek jeleket agyagba, kőbe és fába.",
]
CHART_TITLE = "A rovás ábécé"
LOOK_TITLE = "Vigyázz, ezek hasonlítanak!"
LOOK_TEXT = ("Az f-ben kereszt van, az ly-ben csak egy ferde vonal. Az ó az o-tól a kis farkáról ismerhető fel, "
             "az é az e-től a hiányzó keresztvonalakról.")
CREDIT = ("Készítette: Siposs Attila – a 2012-es Rováslabirintus új, Tuxo-stílusú változata. "
          "A játék vibe coding technikával, a Grok Bot segítségével készült. MIT licenc.")
