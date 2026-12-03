"""German -> Urdu-script respelling (approximate), so an Urdu reader can read any
German word aloud.  Rule based: no dictionary, works for every word."""
import re

V = "aeiouäöüy"
SHORT_WORDS = {"in", "im", "mit", "und", "ist", "bin", "das", "es", "was", "an", "am", "man",
               "von", "zum", "um", "nur", "ab", "bis", "dann", "wenn", "dass", "doch", "noch",
               "auch", "aber", "ob", "hat", "mal", "als", "ein", "ihn", "ihm", "dem", "den"}
ZABAR, ZER, PESH = "\u064e", "\u0650", "\u064f"
CONS = {"b": "ب", "c": "ک", "d": "ڈ", "f": "ف", "g": "گ", "j": "ی", "k": "ک", "l": "ل",
        "m": "م", "n": "ن", "p": "پ", "q": "ک", "r": "ر", "t": "ٹ", "v": "ف", "w": "و",
        "x": "کس", "z": "ٹس", "h": "ہ"}
MULTI = (("tsch", "چ", 1), ("chs", "کس", 2), ("sch", "ش", 1), ("ch", "خ", 1), ("ck", "ک", 2),
         ("ph", "ف", 1), ("pf", "پف", 2), ("qu", "کو", 1), ("ng", "نگ", 1), ("th", "ٹ", 1),
         ("dt", "ٹ", 1), ("tz", "ٹس", 2), ("ss", "س", 2), ("ß", "س", 1))
# diphthong -> (word-initial form, inside-word form)
DIPH = (("eu", ("اوئی", "وئی")), ("äu", ("اوئی", "وئی")), ("ei", ("ائی", "ائی")),
        ("ai", ("ائی", "ائی")), ("ey", ("ائی", "ائی")), ("au", ("اؤ", "اؤ")),
        ("ie", ("ای", "ی")), ("oi", ("اوئی", "وئی")))
DEVOICE = {"ب": "پ", "ڈ": "ٹ", "گ": "ک"}


def _tokens(w):
    """[(kind, value, weight)] kind: 'V' raw vowel, 'C' urdu consonant, 'H' marker for long."""
    t, i = [], 0
    while i < len(w):
        rest = w[i:]
        if i == 0 and rest[:2] in ("sp", "st") and len(w) > 2 and w[2] in V + "rl":
            t.append(("C", "ش", 1)); i += 1; continue
        hit = False
        for k, (src, ur, wt) in enumerate(MULTI):
            if rest.startswith(src):
                if src == "ss" or src == "ß":
                    pass
                t.append(("C", ur, wt)); i += len(src); hit = True; break
        if hit:
            continue
        for src, ur in DIPH:
            if rest.startswith(src):
                t.append(("D", ur, 1)); i += len(src); hit = True; break
        if hit:
            continue
        c = w[i]
        if c in V:
            long = False
            if i + 1 < len(w) and w[i + 1] == c:       # aa ee oo
                long = True; i += 1
            t.append(("V", c, 2 if long else 1)); i += 1; continue
        if c == "h":
            if t and t[-1][0] in "VD":                 # silent h = long vowel
                if t[-1][0] == "V":
                    t[-1] = ("V", t[-1][1], 2)
                i += 1; continue
            t.append(("C", "ہ", 1)); i += 1; continue
        if c == "s":
            nxt = w[i + 1] if i + 1 < len(w) else ""
            prev_v = bool(t) and t[-1][0] in "VD"
            voiced = bool(nxt) and nxt in V and (i == 0 or prev_v)
            t.append(("C", "ز" if voiced else "س", 1)); i += 1; continue
        if c in CONS:
            if t and t[-1][0] == "C" and t[-1][1] == CONS[c] and c in "bdgklmnprt f":
                t[-1] = ("C", t[-1][1], 2)             # double letter = one sound, short vowel
            else:
                t.append(("C", CONS[c], 2 if c in "xz" else 1))
            i += 1; continue
        i += 1
    return t


def _word(w):
    if not w:
        return ""
    t = _tokens(w)
    # final devoicing (Hund -> hunt) and -ig
    for k in range(len(t) - 1, -1, -1):
        if t[k][0] == "C":
            if k == len(t) - 1 and t[k][1] in DEVOICE:
                t[k] = ("C", DEVOICE[t[k][1]], t[k][2])
            break
    if w.endswith("ig"):
        pass
    out = []
    n = len(t)
    for k, (kind, val, wt) in enumerate(t):
        if kind == "C":
            out.append(val); continue
        first = k == 0
        later = t[k + 1:]
        nxt_c = 0
        for kk, x in enumerate(later):
            if x[0] != "C":
                break
            nxt_c += x[2]
        last = not later
        if kind == "D":
            out.append(val[0] if first else val[1])
            continue
        # schwa: -e, -en, -er, -el, -es, -em, -et
        later_v = any(x[0] in "VD" for x in t[:k])
        if val == "e" and wt == 1 and later_v:
            if last:
                out.append("ے"); continue
            if len(later) == 1 and later[0][0] == "C" and later[0][1] in ("ن", "ر", "ل", "م", "س", "ٹ"):
                out.append(ZABAR); continue
        if wt == 2:
            long = True
        elif val in "ieä" and later and later[0] == ("C", "خ", 1) and not any(x[0] in "VD" for x in later[1:2]):
            long = False                      # ich, mich, Milch: short before ch
        elif last:
            word_short = w in SHORT_WORDS
            long = not word_short
        elif nxt_c == 0:
            long = True
        elif nxt_c == 1 and not any(x[0] in "VD" for x in later[1:]) and w in SHORT_WORDS:
            long = False
        elif nxt_c == 1:
            long = True
        else:
            long = False
        out.append(_vowel(val, long, first, last))
    s = "".join(out)
    return s


def _vowel(v, long, first, last):
    if v == "a":
        return ("آ" if long else "اَ") if first else ("ا" if long else ZABAR)
    if v in "eä":
        if first:
            return "اے" if long else "ای"
        return "ے" if long else ZABAR + "ی"
    if v in "iy":
        if first:
            return "ای" if long else "اِ"
        return "ی" if long else ZER
    if v == "o":
        if first:
            return "او" if long else "اَو"
        return "و" if long else ZABAR + "و"
    if v == "u":
        if first:
            return "او" if long else "اُ"
        return "و" if long else PESH
    if v == "ö":
        return "اؤ" if first else "ؤ"
    if v == "ü":
        return "ایو" if first else ("یو" if long else "یُ")
    return ""


def urdu_sound(text):
    """Urdu-script respelling of a German word or sentence."""
    words = re.findall(r"[a-zäöüß]+", str(text).lower())
    return " ".join(_word(w) for w in words)


if __name__ == "__main__":
    import sys
    for a in sys.argv[1:]:
        print(a, urdu_sound(a))
