"""Fixed word lists for each difficulty level.

Each level is a tuple of word entries: (article, german, english, urdu_script, urdu_roman).
Words are always presented in this exact order — no randomisation — so each playthrough
of a given level is identical.  Difficulty rises by increasing word length, introducing
articles, and adding more words per level.

Level settings (fall speed, spawn interval) are also defined here and applied by
wortfall.py when launching a level game.
"""

# ---------------------------------------------------------------------------
# Level metadata
# ---------------------------------------------------------------------------
LEVEL_META = {
    1: {
        "name": "Level 1 – Basics",
        "description": "Greetings, numbers 1–10, pronouns, basic colors",
        "fall_speed_mult": 0.60,   # multiplied onto FALL_SPEED constant
        "spawn_interval": 4.0,     # seconds between word spawns
        "max_words": 4,
    },
    2: {
        "name": "Level 2 – Every Day",
        "description": "Family, common food & drink, household animals",
        "fall_speed_mult": 0.75,
        "spawn_interval": 3.5,
        "max_words": 5,
    },
    3: {
        "name": "Level 3 – Actions & Qualities",
        "description": "Common verbs and adjectives",
        "fall_speed_mult": 0.90,
        "spawn_interval": 3.0,
        "max_words": 5,
    },
    4: {
        "name": "Level 4 – Out & About",
        "description": "Places, body parts, time words, transport",
        "fall_speed_mult": 1.10,
        "spawn_interval": 2.5,
        "max_words": 6,
    },
    5: {
        "name": "Level 5 – Advanced",
        "description": "School, work, technology, prepositions & connectors",
        "fall_speed_mult": 1.30,
        "spawn_interval": 2.0,
        "max_words": 6,
    },
}

NUM_LEVELS = len(LEVEL_META)

# ---------------------------------------------------------------------------
# Word lists  (article, german, english, urdu_script, urdu_roman)
# ---------------------------------------------------------------------------

LEVEL_1_WORDS = [
    # greetings
    ("", "Hallo",           "hello",            "ہیلو",     "hello"),
    ("", "Tschüss",         "bye",               "الوداع",   "alwida"),
    ("", "Danke",           "thank you",         "شکریہ",    "shukriya"),
    ("", "Bitte",           "please",            "مہربانی",  "meharbani"),
    ("", "Ja",              "yes",               "ہاں",      "haan"),
    ("", "Nein",            "no",                "نہیں",     "nahin"),
    ("", "Entschuldigung",  "excuse me",         "معاف کریں","maaf karein"),
    # pronouns
    ("", "ich",             "I",                 "میں",      "main"),
    ("", "du",              "you",               "تم",       "tum"),
    ("", "er",              "he",                "وہ",       "woh"),
    ("", "sie",             "she",               "وہ",       "woh"),
    ("", "wir",             "we",                "ہم",       "hum"),
    ("", "ihr",             "you (plural)",      "تم لوگ",   "tum log"),
    # numbers 1–10
    ("", "eins",            "one",               "ایک",      "aik"),
    ("", "zwei",            "two",               "دو",       "do"),
    ("", "drei",            "three",             "تین",      "teen"),
    ("", "vier",            "four",              "چار",      "chaar"),
    ("", "fünf",            "five",              "پانچ",     "paanch"),
    ("", "sechs",           "six",               "چھ",       "chhah"),
    ("", "sieben",          "seven",             "سات",      "saat"),
    ("", "acht",            "eight",             "آٹھ",      "aath"),
    ("", "neun",            "nine",              "نو",       "nau"),
    ("", "zehn",            "ten",               "دس",       "das"),
    # basic colors
    ("", "rot",             "red",               "لال",      "laal"),
    ("", "blau",            "blue",              "نیلا",     "neela"),
    ("", "grün",            "green",             "ہرا",      "hara"),
    ("", "gelb",            "yellow",            "زرد",      "zard"),
    ("", "schwarz",         "black",             "کالا",     "kaala"),
    ("", "weiß",            "white",             "سفید",     "safed"),
]

LEVEL_2_WORDS = [
    # family
    ("die", "Mutter",       "mother",            "ماں",      "maa"),
    ("der", "Vater",        "father",            "باپ",      "baap"),
    ("der", "Bruder",       "brother",           "بھائی",    "bhai"),
    ("die", "Schwester",    "sister",            "بہن",      "behan"),
    ("das", "Kind",         "child",             "بچہ",      "bacha"),
    ("die", "Familie",      "family",            "خاندان",   "khandan"),
    ("die", "Oma",          "grandma",           "دادی",     "dadi"),
    ("der", "Opa",          "grandpa",           "دادا",     "dada"),
    # animals
    ("die", "Katze",        "cat",               "بلی",      "billi"),
    ("der", "Hund",         "dog",               "کتا",      "kutta"),
    ("der", "Vogel",        "bird",              "پرندہ",    "parinda"),
    ("das", "Pferd",        "horse",             "گھوڑا",    "ghora"),
    ("die", "Kuh",          "cow",               "گائے",     "gaaye"),
    # food & drink
    ("das", "Wasser",       "water",             "پانی",     "paani"),
    ("das", "Brot",         "bread",             "روٹی",     "roti"),
    ("die", "Milch",        "milk",              "دودھ",     "doodh"),
    ("der", "Apfel",        "apple",             "سیب",      "saib"),
    ("die", "Banane",       "banana",            "کیلا",     "kela"),
    ("der", "Kaffee",       "coffee",            "کافی",     "coffee"),
    ("der", "Tee",          "tea",               "چائے",     "chai"),
    ("das", "Ei",           "egg",               "انڈہ",     "anda"),
    ("der", "Käse",         "cheese",            "پنیر",     "paneer"),
    ("der", "Fisch",        "fish",              "مچھلی",    "machli"),
    ("das", "Fleisch",      "meat",              "گوشت",     "gosht"),
    ("die", "Suppe",        "soup",              "سوپ",      "soup"),
    ("der", "Kuchen",       "cake",              "کیک",      "cake"),
    ("die", "Butter",       "butter",            "مکھن",     "makhan"),
    ("der", "Zucker",       "sugar",             "چینی",     "cheeni"),
    ("das", "Salz",         "salt",              "نمک",      "namak"),
    ("der", "Saft",         "juice",             "جوس",      "juice"),
]

LEVEL_3_WORDS = [
    # core verbs
    ("", "sein",            "to be",             "ہونا",     "hona"),
    ("", "haben",           "to have",           "رکھنا",    "rakhna"),
    ("", "machen",          "to do/make",        "کرنا",     "karna"),
    ("", "gehen",           "to go",             "جانا",     "jaana"),
    ("", "kommen",          "to come",           "آنا",      "aana"),
    ("", "essen",           "to eat",            "کھانا",    "khana"),
    ("", "trinken",         "to drink",          "پینا",     "peena"),
    ("", "schlafen",        "to sleep",          "سونا",     "sona"),
    ("", "sprechen",        "to speak",          "بولنا",    "bolna"),
    ("", "lernen",          "to learn",          "سیکھنا",   "seekhna"),
    ("", "lesen",           "to read",           "پڑھنا",    "parhna"),
    ("", "schreiben",       "to write",          "لکھنا",    "likhna"),
    ("", "spielen",         "to play",           "کھیلنا",   "khelna"),
    ("", "arbeiten",        "to work",           "کام کرنا", "kaam karna"),
    ("", "kaufen",          "to buy",            "خریدنا",   "kharidna"),
    ("", "sehen",           "to see",            "دیکھنا",   "dekhna"),
    ("", "wohnen",          "to live (reside)",  "رہنا",     "rehna"),
    ("", "helfen",          "to help",           "مدد کرنا", "madad karna"),
    ("", "lieben",          "to love",           "محبت کرنا","mohabbat karna"),
    ("", "warten",          "to wait",           "انتظار کرنا","intezar karna"),
    # adjectives
    ("", "gut",             "good",              "اچھا",     "achha"),
    ("", "schlecht",        "bad",               "برا",      "bura"),
    ("", "groß",            "big",               "بڑا",      "bara"),
    ("", "klein",           "small",             "چھوٹا",    "chhota"),
    ("", "neu",             "new",               "نیا",      "naya"),
    ("", "alt",             "old",               "پرانا",    "purana"),
    ("", "schön",           "beautiful",         "خوبصورت",  "khubsoorat"),
    ("", "heiß",            "hot",               "گرم",      "garam"),
    ("", "kalt",            "cold",              "ٹھنڈا",    "thanda"),
    ("", "schnell",         "fast",              "تیز",      "tez"),
    ("", "langsam",         "slow",              "آہستہ",    "aahista"),
    ("", "müde",            "tired",             "تھکا",     "thaka"),
    ("", "hungrig",         "hungry",            "بھوکا",    "bhooka"),
    ("", "glücklich",       "happy",             "خوش",      "khush"),
    ("", "traurig",         "sad",               "اداس",     "udaas"),
]

LEVEL_4_WORDS = [
    # places
    ("die", "Schule",       "school",            "اسکول",    "school"),
    ("die", "Stadt",        "city",              "شہر",      "shehar"),
    ("das", "Land",         "country",           "ملک",      "mulk"),
    ("das", "Restaurant",   "restaurant",        "ریستوران", "restaurant"),
    ("das", "Hotel",        "hotel",             "ہوٹل",     "hotel"),
    ("das", "Krankenhaus",  "hospital",          "اسپتال",   "aspatal"),
    ("die", "Apotheke",     "pharmacy",          "دوائی گھر","dawai ghar"),
    ("die", "Bank",         "bank",              "بینک",     "bank"),
    ("der", "Park",         "park",              "پارک",     "park"),
    ("die", "Kirche",       "church",            "گرجا گھر", "girja ghar"),
    ("die", "Moschee",      "mosque",            "مسجد",     "masjid"),
    # body
    ("der", "Kopf",         "head",              "سر",       "sar"),
    ("die", "Hand",         "hand",              "ہاتھ",     "haath"),
    ("das", "Auge",         "eye",               "آنکھ",     "aankh"),
    ("das", "Ohr",          "ear",               "کان",      "kaan"),
    ("die", "Nase",         "nose",              "ناک",      "naak"),
    ("der", "Mund",         "mouth",             "منہ",      "munh"),
    ("der", "Fuß",          "foot",              "پاؤں",     "paaon"),
    ("der", "Arm",          "arm",               "بازو",     "baazoo"),
    ("das", "Herz",         "heart",             "دل",       "dil"),
    # time
    ("der", "Tag",          "day",               "دن",       "din"),
    ("die", "Nacht",        "night",             "رات",      "raat"),
    ("der", "Morgen",       "morning",           "صبح",      "subah"),
    ("der", "Abend",        "evening",           "شام",      "shaam"),
    ("die", "Woche",        "week",              "ہفتہ",     "hafta"),
    ("der", "Monat",        "month",             "مہینہ",    "mahina"),
    ("das", "Jahr",         "year",              "سال",      "saal"),
    ("die", "Stunde",       "hour",              "گھنٹہ",    "ghanta"),
    ("die", "Minute",       "minute",            "منٹ",      "minute"),
    # transport
    ("das", "Auto",         "car",               "گاڑی",     "gaari"),
    ("der", "Zug",          "train",             "ریل گاڑی", "rail gaari"),
    ("der", "Bus",          "bus",               "بس",       "bus"),
    ("das", "Fahrrad",      "bicycle",           "سائیکل",   "cycle"),
    ("das", "Flugzeug",     "airplane",          "جہاز",     "jahaz"),
    ("der", "Bahnhof",      "train station",     "ریلوے اسٹیشن","railway station"),
    ("der", "Flughafen",    "airport",           "ہوائی اڈہ","hawai adda"),
]

LEVEL_5_WORDS = [
    # school
    ("die", "Schule",       "school",            "اسکول",    "school"),
    ("die", "Klasse",       "class",             "جماعت",    "jamaat"),
    ("die", "Prüfung",      "exam",              "امتحان",   "imtihaan"),
    ("die", "Hausaufgabe",  "homework",          "گھر کا کام","ghar ka kaam"),
    ("die", "Sprache",      "language",          "زبان",     "zubaan"),
    ("das", "Wort",         "word",              "لفظ",      "lafz"),
    ("der", "Satz",         "sentence",          "جملہ",     "jumla"),
    ("die", "Bibliothek",   "library",           "کتب خانہ", "kutub khana"),
    ("der", "Unterricht",   "lesson/class",      "سبق",      "sabaq"),
    # work
    ("die", "Arbeit",       "work",              "کام",      "kaam"),
    ("der", "Beruf",        "job",               "پیشہ",     "pesha"),
    ("das", "Büro",         "office",            "دفتر",     "daftar"),
    ("der", "Chef",         "boss",              "باس",      "boss"),
    ("der", "Kollege",      "colleague",         "ساتھی",    "saathi"),
    ("die", "Firma",        "company",           "کمپنی",    "company"),
    ("das", "Gehalt",       "salary",            "تنخواہ",   "tankhwah"),
    ("die", "Bewerbung",    "job application",   "درخواست",  "darkhwast"),
    # technology
    ("das", "Handy",        "mobile phone",      "موبائل",   "mobile"),
    ("der", "Computer",     "computer",          "کمپیوٹر",  "computer"),
    ("der", "Laptop",       "laptop",            "لیپ ٹاپ",  "laptop"),
    ("das", "Internet",     "internet",          "انٹرنیٹ",  "internet"),
    ("die", "E-Mail",       "email",             "ای میل",   "email"),
    ("die", "Nachricht",    "message",           "پیغام",    "paigham"),
    ("das", "Passwort",     "password",          "پاسورڈ",   "password"),
    ("der", "Bildschirm",   "screen",            "سکرین",    "screen"),
    ("die", "Tastatur",     "keyboard",          "کی بورڈ",  "keyboard"),
    ("die", "Webseite",     "website",           "ویب سائٹ", "website"),
    # prepositions
    ("", "in",              "in",                "میں",      "mein"),
    ("", "auf",             "on",                "پر",       "par"),
    ("", "mit",             "with",              "کے ساتھ",  "ke saath"),
    ("", "von",             "from/of",           "سے",       "se"),
    ("", "für",             "for",               "کے لیے",   "ke liye"),
    ("", "nach",            "to/after",          "کے بعد",   "ke baad"),
    ("", "über",            "over/about",        "کے اوپر",  "ke upar"),
    ("", "unter",           "under",             "کے نیچے",  "ke neeche"),
    # connectors
    ("", "und",             "and",               "اور",      "aur"),
    ("", "aber",            "but",               "لیکن",     "lekin"),
    ("", "oder",            "or",                "یا",       "ya"),
    ("", "weil",            "because",           "کیونکہ",   "kyunke"),
    ("", "wenn",            "if/when",           "جب",       "jab"),
    ("", "also",            "so/therefore",      "لہذا",     "lehaza"),
]

# Map level number → word list
LEVEL_WORDS = {
    1: LEVEL_1_WORDS,
    2: LEVEL_2_WORDS,
    3: LEVEL_3_WORDS,
    4: LEVEL_4_WORDS,
    5: LEVEL_5_WORDS,
}

# ---------------------------------------------------------------------------
# Upcoming word levels 6-9 — built from words.json (replaces the old Category menu)
# ---------------------------------------------------------------------------
import json as _json
import os as _os
from words import WORDS as _BASE
from sentences import SENTENCES as _SENTENCES
import mnemonics as _mn

_ROMAN = {w[1].lower(): w[4] for w in _BASE}
_LEVEL_SIZE = 40


def _from_json(categories, taken):
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "words.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = _json.load(f)
    except (OSError, ValueError):
        return []
    out = []
    for cat in categories:
        for e in data:
            if not isinstance(e, dict) or e.get("category") != cat:
                continue
            de, en = str(e.get("de", "")).strip(), str(e.get("en", "")).strip()
            if not de or not en:
                continue
            art, parts = "", de.split(" ", 1)
            if len(parts) == 2 and parts[0] in ("der", "die", "das"):
                art, de = parts
            key = de.lower()
            if key in taken or not any(c.isalnum() for c in de):
                continue
            taken.add(key)
            ur = e.get("ur") or ""
            out.append((art, de, en, ur, _ROMAN.get(key, ur)))
    return out[:_LEVEL_SIZE]


_taken = {e[1].lower() for words in LEVEL_WORDS.values() for e in words}
_EXTRA = [
    ("Level 6 – Calendar & Numbers", "Weekdays, months, seasons, bigger numbers",
     ("weekdays", "months", "seasons", "numbers")),
    ("Level 7 – Home & Clothes", "Rooms, furniture, things you wear",
     ("home", "clothes")),
    ("Level 8 – Food & Nature", "More food, animals, weather and landscape",
     ("food", "animals", "nature")),
    ("Level 9 – Work & Travel", "Jobs, shopping, trips, free time",
     ("work", "travel", "shopping", "leisure")),
]
for _i, (_name, _desc, _cats) in enumerate(_EXTRA, start=6):
    _words = _from_json(_cats, _taken)
    if len(_words) >= 10:
        LEVEL_META[_i] = {"name": _name, "description": _desc,
                          "fall_speed_mult": 1.30 + 0.10 * (_i - 5),
                          "spawn_interval": 2.0, "max_words": 6}
        LEVEL_WORDS[_i] = _words
NUM_LEVELS = len(LEVEL_META)

# ---------------------------------------------------------------------------
# Sentence levels
# ---------------------------------------------------------------------------
_MERK = [("", s[0], s[1], "", s[2]) for s in _mn.SENTENCES]
SENTENCE_LEVELS = {
    1: ("Level 1 – Simple Actions", "I / you / we + eat, drink, go, come, sleep",
        list(_SENTENCES[:15])),
    2: ("Level 2 – Is & Are", "The house is big, I am a man, this is a dog",
        list(_SENTENCES[15:])),
    3: ("Level 3 – Real Phrases", "Everyday phrases with Merkhilfe sound-alikes (? for help)",
        _MERK),
}

# ---------------------------------------------------------------------------
# Hierarchy used by the menu:  words -> level 1..N,  sentences -> level 1..M
# ---------------------------------------------------------------------------
SECTIONS = {"words": {}, "sentences": {}}
for _n, _m in LEVEL_META.items():
    SECTIONS["words"][_n] = dict(_m, items=LEVEL_WORDS[_n])
for _n, (_name, _desc, _items) in SENTENCE_LEVELS.items():
    SECTIONS["sentences"][_n] = {"name": _name, "description": _desc,
                                 "fall_speed_mult": 0.8 + 0.1 * _n,
                                 "spawn_interval": 6.0 - 0.5 * _n,
                                 "max_words": 2 if _n == 1 else 3,
                                 "items": _items}
