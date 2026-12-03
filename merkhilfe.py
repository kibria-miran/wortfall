#!/usr/bin/env python3
"""Merkhilfe - memorize German with Urdu sound-alikes and Urdu-script respelling.
Usage: python3 merkhilfe.py [learn|quiz] [sentences|words]
  sentences: the 20 core sentences, each word tied to an Urdu sound-alike + a story
  words:     every word in words.json, with its Urdu-script respelling (rule based)"""
import json, random, re, sys
from pathlib import Path
from mnemonics import SENTENCES, urdu_sound
from config import APP_DIR

try:
    import audio
    speak = audio.get_speaker().speak
except Exception:
    speak = lambda t: None

B, Y, G, R, D, X = "\033[1m", "\033[1;33m", "\033[32m", "\033[31m", "\033[2m", "\033[0m"
PROG = APP_DIR / "mnemonics.json"
MAP = {"ä": "a", "ö": "o", "ü": "u", "ß": "ss"}

def key(s): return re.sub(r"[^a-z0-9]", "", "".join(MAP.get(c, c) for c in s.lower()))
def hl(s): return re.sub(r"\*(.+?)\*", Y + r"\1" + X, s)
def clear(): print("\033[2J\033[H", end="")
def ask(p):
    try: return input(p).strip()
    except (EOFError, KeyboardInterrupt): print(); return "q"

def load(field="known"):
    try: return set(json.load(open(PROG, encoding="utf-8")).get(field, []))
    except (OSError, ValueError): return set()
def save(known, field="known"):
    try:
        APP_DIR.mkdir(parents=True, exist_ok=True)
        try: data = json.load(open(PROG, encoding="utf-8"))
        except (OSError, ValueError): data = {}
        data[field] = sorted(known)
        json.dump(data, open(PROG, "w", encoding="utf-8"), ensure_ascii=False)
    except OSError: pass

def bare(de): return re.sub(r"^(der|die|das) ", "", de.strip())
def sound(de): return urdu_sound(bare(de))

def load_words():
    """[(german_with_article, english, urdu_script, urdu_roman)] from words.json."""
    try:
        data = json.load(open(Path(__file__).resolve().parent / "words.json", encoding="utf-8"))
    except (OSError, ValueError):
        return []
    out, seen = [], set()
    for e in data:
        if not isinstance(e, dict): continue
        de, en = str(e.get("de", "")).strip(), str(e.get("en", "")).strip()
        if not de or not en or de in seen: continue
        seen.add(de)
        out.append((de, en, e.get("ur") or "", ""))
    return out

# ---------------------------------------------------------------- sentences
def head(i, n, s):
    clear(); print(f"{D}[{i}/{n}]{X}\n\n  {B}{s[0]}{X}   {urdu_sound(s[0])}\n  = {s[1]}\n  = {s[2]}\n")

def learn_sentences():
    i = 0
    while 0 <= i < len(SENTENCES):
        s = SENTENCES[i]
        head(i + 1, len(SENTENCES), s); speak(s[0])
        if ask(f"{D}ENTER = Urdu sound-alikes, b = back, q = quit {X}").lower() == "q": return
        for de, en, ur, sounds in s[3]:
            print(f"  {B}{de:<9}{X} {urdu_sound(de):<10} = {en} = {ur}\n            {Y}~ {' / '.join(sounds)}{X}")
        if ask(f"\n{D}ENTER = story {X}").lower() == "q": return
        print("\n  " + hl(s[4]) + "\n")
        a = ask(f"{D}ENTER = next, b = back, q = quit {X}").lower()
        if a == "q": return
        i = max(0, i - 1) if a == "b" else i + 1

def quiz_sentences():
    known = load()
    queue = [s for s in SENTENCES if s[0] not in known] or list(SENTENCES)
    random.shuffle(queue)
    while queue:
        s = queue.pop(0)
        clear(); print(f"{D}{len(queue) + 1} left, {len(known)} known{X}\n\n  = {s[1]}\n  = {s[2]}\n\n  " + hl(s[4]) + "\n")
        ans = ask("  type the German (? = Urdu sound-alikes, q = quit): ")
        if ans.lower() == "q": break
        if ans == "?":
            for de, en, ur, sounds in s[3]: print(f"   {en:<18}{Y}~ {' / '.join(sounds)}{X}")
            ans = ask("  type the German: ")
            if ans.lower() == "q": break
        if key(ans) == key(s[0]):
            known.add(s[0]); save(known); print(f"\n  {G}richtig!{X} {s[0]}"); speak(s[0])
        else:
            queue.append(s); print(f"\n  {R}not quite:{X} {B}{s[0]}{X}   {urdu_sound(s[0])}"); speak(s[0])
        ask(f"{D}ENTER {X}")
    save(known)
    print(f"\nKnown: {len(known)}/{len(SENTENCES)}")

# -------------------------------------------------------------------- words
def learn_words():
    words = load_words()
    if not words: print("words.json not found"); return
    i = 0
    while 0 <= i < len(words):
        de, en, ur, roman = words[i]
        clear()
        print(f"{D}[{i + 1}/{len(words)}]{X}\n\n  {B}{de}{X}\n  {Y}{sound(de)}{X}   {D}(Urdu respelling, approx.){X}\n"
              f"\n  = {en}\n  = {ur}  {D}{roman}{X}\n")
        speak(bare(de))
        a = ask(f"{D}ENTER = next, b = back, + = skip 10, q = quit {X}").lower()
        if a == "q": return
        i = max(0, i - 1) if a == "b" else i + (10 if a == "+" else 1)

def quiz_words(batch=10):
    words = load_words()
    if not words: print("words.json not found"); return
    known = load("known_words")
    while True:
        pool = [w for w in words if w[0] not in known] or list(words)
        queue = random.sample(pool, min(batch, len(pool)))
        done = 0
        while queue:
            de, en, ur, roman = queue.pop(0)
            clear()
            print(f"{D}{len(queue) + 1} left in this round, {len(known)}/{len(words)} known{X}\n\n  {ur}   {D}{roman}{X}\n  = {en}\n")
            ans = ask("  type the German (? = Urdu respelling, q = quit): ")
            if ans.lower() == "q": save(known, "known_words"); return
            if ans == "?":
                print(f"   {Y}{sound(de)}{X}")
                ans = ask("  type the German: ")
                if ans.lower() == "q": save(known, "known_words"); return
            if key(ans) == key(de) or key(ans) == key(re.sub(r"^(der|die|das) ", "", de)):
                known.add(de); done += 1; print(f"\n  {G}richtig!{X} {de}"); speak(de)
            else:
                queue.append((de, en, ur, roman)); print(f"\n  {R}not quite:{X} {B}{de}{X}   {sound(de)}"); speak(de)
            ask(f"{D}ENTER {X}")
        save(known, "known_words")
        if ask(f"\n{G}Round done!{X} ENTER = next round, q = quit ").lower() == "q": return

def learn(scope="sentences"): (learn_words if scope == "words" else learn_sentences)()
def quiz(scope="sentences"): (quiz_words if scope == "words" else quiz_sentences)()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ask("[l]earn or [q]uiz? ").lower()[:1]
    scope = sys.argv[2] if len(sys.argv) > 2 else "sentences"
    if mode in ("l", "learn"): learn(scope)
    elif mode in ("q", "quiz"): quiz(scope)
