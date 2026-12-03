#!/usr/bin/env python3
"""Wortfall - terminal typing game to learn German (German = English = Urdu)."""
import curses
import json
import re
import locale
import math
import os
import random
import sys
import time

import mnemonics
import audio
import config
import levels as lvlmod

USE_URDU_SCRIPT = "--urdu-script" in sys.argv
BULLET_SPEED = 90.0   # visual units per second (a row counts as 2 units)
CANNON_SPEED = 60.0   # columns per second
FALL_SPEED = 1.45     # rows per second at 1.0x (does not grow with level)
MAX_WORDS = 7         # at most this many live words on screen at once
NUM_WIDTH = 3         # width of the " 1 " sequence-number field
MAP = {"ä": "a", "ö": "o", "ü": "u", "ß": "ss"}
BOSS_EVERY = 5        # normal words per batch before a recall round
BOSS_HP = 5           # recall words in the boss round (matches BOSS_EVERY)
BOSS_SPEED = 1.4      # boss words fall faster
RETRY_AFTER = 3       # a missed word comes back after this many spawns
BATCH_SIZE = 5        # words per batch (must equal BOSS_EVERY)

FRAMES = (
    (" * ", "*#*", " * "),
    ("\\ | /", "- * -", "/ | \\"),
    (".  *  .", " *   * ", ".  *  ."),
    ("'     '", "       ", ".     ."),
)


def norm(s):
    s = s.lower()
    return "".join(MAP.get(c, c) for c in s)


def keyof(s):
    """Typed form of a word: umlauts folded, spaces and punctuation ignored."""
    return re.sub(r"[^a-z0-9]", "", norm(s))


# ---- progress: 0 = new (shown with answer), >=1 = recall (German hidden) ----
def progress_path():
    return config.APP_DIR / "progress.json"


def load_progress():
    try:
        with open(progress_path(), encoding="utf-8") as f:
            d = json.load(f)
        return {str(k): int(v) for k, v in d.items()} if isinstance(d, dict) else {}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


MASTERY = load_progress()


def done_path():
    return config.APP_DIR / "levels_done.json"


def load_done():
    try:
        with open(done_path(), encoding="utf-8") as f:
            d = json.load(f)
        return {str(k) for k in d} if isinstance(d, list) else set()
    except (OSError, ValueError, TypeError):
        return set()


DONE = load_done()


def mark_done(key):
    DONE.add(key)
    try:
        config.APP_DIR.mkdir(parents=True, exist_ok=True)
        with open(done_path(), "w", encoding="utf-8") as f:
            json.dump(sorted(DONE), f)
    except OSError:
        pass


def save_progress():
    try:
        config.APP_DIR.mkdir(parents=True, exist_ok=True)
        tmp = progress_path().with_name("progress.json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(MASTERY, f, ensure_ascii=False)
        os.replace(tmp, progress_path())
    except OSError:
        pass


# Memory hooks (Merkhilfe): German sentence -> its sound-alike breakdown + story.
MNEMONICS = {keyof(s[0]): s for s in mnemonics.SENTENCES}


class Word:
    def __init__(self, entry, x, y, recall=False):
        self.art, self.de, self.en, self.ur_script, self.ur_roman = entry
        self.recall = recall      # German hidden: type it from the meaning
        self.revealed = False     # hint used (?)
        self.boss = False
        self.key = keyof(self.de)
        self.typed = 0
        self.x = x
        self.y = y
        self.dying = False
        self.seq = 0
        ur = self.ur_script if USE_URDU_SCRIPT else self.ur_roman
        self.prefix = (self.art + " ") if self.art else ""
        self.en_text = f" = {self.en}"
        self.ur = ur
        self.suffix = self.en_text + (f" = {ur}" if ur else "")
        self.width = NUM_WIDTH + len(self.prefix) + len(self.de) + len(self.suffix)

    def fit(self, maxw):
        """Drop the Urdu gloss, then the English gloss, until the line fits maxw columns."""
        for drop in ("ur", "en_text"):
            if self.width <= maxw:
                break
            setattr(self, drop, "")
            self.suffix = self.en_text + (f" = {self.ur}" if self.ur else "")
            self.width = NUM_WIDTH + len(self.prefix) + len(self.de) + len(self.suffix)

    def num_text(self):
        """Fixed-width sequence number shown in front of the word."""
        return f"{self.seq:>2d} " if self.seq else " " * NUM_WIDTH

    @property
    def cx(self):
        return self.x + NUM_WIDTH + len(self.prefix) + len(self.de) // 2

    def typed_chars(self):
        used, n = 0, 0
        for ch in self.de:
            step = len(keyof(ch))
            if used + step > self.typed:
                break
            used += step
            n += 1
        return n


def safe_add(win, y, x, s, attr=0):
    h, w = win.getmaxyx()
    if y < 0 or y >= h or x >= w:
        return
    if x < 0:
        s, x = s[-x:], 0
    s = s[: max(0, w - x - (1 if y == h - 1 else 0))]
    try:
        win.addstr(y, x, s, attr)
    except curses.error:
        pass


def zoom_level(now):
    """0..3 pulse (about 2 s per cycle) driving the Urdu zoom in/out effect."""
    return min(3, int((math.sin(now * 3.2) + 1) / 2 * 4))


def draw_urdu(win, y, x, text, now):
    """Urdu gloss that 'zooms': dim -> normal -> framed bold -> framed reverse -> back."""
    z = zoom_level(now)
    if z == 0:
        safe_add(win, y, x, text, curses.color_pair(4))
    elif z == 1:
        safe_add(win, y, x, text, curses.color_pair(5))
    elif z == 2:
        safe_add(win, y, x, "\u00ab " + text + " \u00bb", curses.color_pair(5) | curses.A_BOLD)
    else:
        shown = text if USE_URDU_SCRIPT else " ".join(text)   # never split joined script
        safe_add(win, y, x, "\u00ab  " + shown + "  \u00bb",
                 curses.color_pair(5) | curses.A_BOLD | curses.A_REVERSE)


def draw_word(win, wd, is_target):
    now = time.time()
    pair_done = curses.color_pair(1) | curses.A_BOLD
    todo_color = 2 if wd.boss else 3
    pair_todo = curses.color_pair(todo_color) | (curses.A_BOLD if is_target else 0)
    pair_meta = curses.color_pair(4)
    pair_num = curses.color_pair(5) | curses.A_BOLD
    y = int(wd.y)
    x = wd.x
    safe_add(win, y, x, wd.num_text(), pair_num)
    x += NUM_WIDTH
    safe_add(win, y, x, wd.prefix, pair_meta)
    x += len(wd.prefix)
    done = wd.typed_chars()
    rest = wd.de[done:]
    if wd.recall and not wd.revealed:
        rest = "".join("_" if keyof(c) else c for c in rest)
    safe_add(win, y, x, wd.de[:done], pair_done)
    safe_add(win, y, x + done, rest, pair_todo)
    x += len(wd.de)
    safe_add(win, y, x, wd.en_text, pair_meta)
    x += len(wd.en_text)
    if wd.ur:
        safe_add(win, y, x, " = ", pair_meta)
        draw_urdu(win, y, x + 3, wd.ur, now)


def new_game(pool):
    return {
        "words": [], "bullets": [], "particles": [], "blasts": [],
        "pool": pool, "category": None,
        "target": None, "score": 0, "killed": 0, "missed": 0,
        "combo": 0, "best_combo": 0, "last_spawn": 0.0, "speed": 1.0,
        "cannon_x": None, "aim_dx": 0.0, "flash": 0.0,
        "banner": None,   # (text, until) — sound-alike reminder after a sentence
        "help": False,    # Merkhilfe overlay open (game paused)
        "retry": [],      # [(spawn_no, entry)] missed words that come back soon
        "spawned": 0, "boss": None, "boss_next": BOSS_EVERY, "bosses": 0,
        "batch": [],      # words played since the previous boss
    }


def new_level_game(section, num):
    """Game for one level of a section ('words' or 'sentences'); items are played in order."""
    meta = lvlmod.SECTIONS[section][num]
    g = new_game(list(meta["items"]))
    g["category"] = "sentences" if section == "sentences" else f"level{num}"
    g["level_num"] = num
    g["level_key"] = f"{section}:{num}"
    g["level_meta"] = meta
    g["speed"] = meta["fall_speed_mult"]
    g["level_spawn_interval"] = meta["spawn_interval"]
    g["level_max_words"] = meta["max_words"]
    g["level_pool_index"] = 0
    g["level_seen"] = set()
    g["level_total"] = len(meta["items"])
    return g


def level(g):
    return g["killed"] // 8 + 1


def _free(entry, live):
    k = keyof(entry[1])
    return not any(x.startswith(k) or k.startswith(x) for x in live)


def pick_entry(g, live):
    """Next word: a due retry first, then level order or random."""
    for r in list(g["retry"]):
        if r[0] <= g["spawned"] and _free(r[1], live):
            g["retry"].remove(r)
            return r[1]
    pool = g["pool"]
    if g.get("level_num") is not None:
        idx = g.get("level_pool_index", 0)
        entry = pool[idx % len(pool)]
        for _ in range(len(pool)):
            entry = pool[idx % len(pool)]
            idx += 1
            if _free(entry, live):
                break
        g["level_pool_index"] = idx
        return entry
    free = [e for e in pool if _free(e, live)]
    return random.choice(free or pool)


def place(g, probe, w, sent):
    probe.fit(w - 9)   # leave room for the Urdu zoom frame
    if probe.width >= w - 2:
        return False
    for _ in range(10):
        x = random.randint(0, w - probe.width - 1)
        if sent or all(abs(o.x - x) > 6 or o.y > 3 for o in g["words"]):
            break
    probe.x, probe.y = x, 1.0
    g["words"].append(probe)
    return True


def start_boss(g):
    """Recall round: the same BATCH_SIZE words just typed, in order, German hidden."""
    seen = set()
    picks = [e for e in g.get("batch", []) if not (e[1] in seen or seen.add(e[1]))]
    # Keep original order — recall mirrors exactly what was just typed
    g["batch"] = []
    if not picks:
        # Safety fallback: pool is very small
        picks = list(g["pool"][:BATCH_SIZE])
    g["boss"] = {"hp": len(picks), "max": len(picks), "queue": list(picks)}
    g["banner"] = ("RECALL!  same words — now guess the German from the meaning",
                   time.time() + 4.0)


def end_boss(g):
    g["boss"] = None
    g["bosses"] += 1
    g["score"] += 200
    g["boss_next"] = g["killed"] + BOSS_EVERY
    g["banner"] = ("RECALL CLEARED!  +200  —  next 5 words", time.time() + 3.0)


def spawn(g, w):
    sent = g.get("category") == "sentences"
    is_level = g.get("level_num") is not None
    live_words = [o for o in g["words"] if not o.dying]
    boss = g.get("boss")
    if boss:
        # Boss phase: one recall word at a time, screen must be empty first
        if live_words or not boss["queue"]:
            return
        probe = Word(boss["queue"].pop(0), 0, 0, recall=True)
        probe.boss = True
        place(g, probe, w, False)
        return
    # Normal phase for levels: one word at a time so batches are clean
    if is_level and live_words:
        return
    cap = 3 if sent else MAX_WORDS
    if not is_level and len(live_words) >= cap:
        return
    if sent and any(o.y <= 3 for o in live_words):
        return   # sentences are wide: keep them vertically apart instead
    live = [o.key for o in g["words"] if not o.dying]
    entry = pick_entry(g, live) if (not sent or is_level) else random.choice(
        [e for e in g["pool"] if _free(e, live)] or g["pool"])
    # Normal phase: always show German (let the boss handle recall)
    recall = False if is_level else ((not sent) and MASTERY.get(keyof(entry[1]), 0) >= 1)
    if place(g, Word(entry, 0, 0, recall=recall), w, sent):
        g["spawned"] += 1


def number_words(g):
    """Number the live words 1..N so the lowest (most urgent) word is #1."""
    live = [w for w in g["words"] if not w.dying]
    live.sort(key=lambda w: (-w.y, w.x))
    for i, w in enumerate(live, 1):
        w.seq = i


def sequence_word(g):
    """The only word the player may type: the lowest live word (#1)."""
    live = [w for w in g["words"] if not w.dying]
    if not live:
        return None
    return min(live, key=lambda w: (-w.y, w.x))


def add_blast(g, wd, hit):
    """Word destruction: flash, disintegrating text, center burst, flying sparks."""
    text = wd.num_text() + wd.prefix + wd.de + wd.suffix
    g["blasts"].append({"x": wd.x, "y": wd.y, "cx": wd.cx, "text": text, "hit": hit,
                        "t": 0.0, "gone": [random.random() for _ in text]})
    chars = "*+.'`%#" if hit else ".,'"
    colors = (5, 2, 6, 3) if hit else (2,)
    for i in range(0, len(text), 2 if hit else 4):
        g["particles"].append({
            "x": float(wd.x + i), "y": float(wd.y),
            "vx": random.uniform(-16, 16) if hit else random.uniform(-4, 4),
            "vy": random.uniform(-9, 1) if hit else random.uniform(-3, 0),
            "life": random.uniform(0.35, 0.7),
            "ch": random.choice(chars), "color": random.choice(colors)})


def handle_key(g, ch):
    if not isinstance(ch, str) or len(ch) != 1 or not ch.isprintable() or ch == " ":
        return
    c = keyof(ch)
    if not c:
        return
    tgt = g["target"]
    if tgt is None or tgt.dying:
        tgt = sequence_word(g)
        if tgt is None:
            g["combo"] = 0
            return
        g["target"] = tgt
    if tgt.key[tgt.typed:].startswith(c):
        tgt.typed += len(c)
        g["combo"] += 1
        g["best_combo"] = max(g["best_combo"], g["combo"])
        if tgt.typed >= len(tgt.key):
            tgt.dying = True
            g["bullets"].append({"x": None, "y": None, "dx": 0.0, "dy": -1.0,
                                 "word": tgt, "trail": []})
            g["target"] = None
            if g.get("category") == "sentences":
                mn = MNEMONICS.get(keyof(tgt.de))
                if mn:   # reinforce: remind the sound-alikes for a few seconds
                    g["banner"] = (
                        " \u00b7 ".join(f"{de} ~ {sounds[0]}" for de, en, ur, sounds in mn[3]),
                        time.time() + 6.0)
    else:
        g["combo"] = 0


def update(g, dt, now, h, w):
    if g["cannon_x"] is None:
        g["cannon_x"] = w / 2
    sent = g.get("category") == "sentences"
    is_level = g.get("level_num") is not None
    if is_level:
        interval = g.get("level_spawn_interval", 3.0)
    else:
        interval = max(0.9, 2.6 - level(g) * 0.15) + (2.0 if sent else 0.0)
    if now - g["last_spawn"] > interval:
        spawn(g, w)
        g["last_spawn"] = now
    speed = FALL_SPEED * g["speed"] * (0.5 if sent else 1.0)
    number_words(g)
    for wd in list(g["words"]):
        if wd.dying:
            continue
        wd.y += speed * dt * (BOSS_SPEED if wd.boss else 1.0)
        if wd.y >= h - 4:
            g["words"].remove(wd)
            g["missed"] += 1
            g["combo"] = 0
            if g["target"] is wd:
                g["target"] = None
            add_blast(g, wd, hit=False)
            entry = (wd.art, wd.de, wd.en, wd.ur_script, wd.ur_roman)
            if wd.boss and g.get("boss"):      # boss heals, word comes back
                g["boss"]["hp"] = min(g["boss"]["max"], g["boss"]["hp"] + 1)
                g["boss"]["queue"].append(entry)
            elif not sent:                     # relearn: reset + come back soon
                MASTERY[wd.key] = 0
                if not any(r[1][1] == wd.de for r in g["retry"]):
                    g["retry"].append((g["spawned"] + RETRY_AFTER, entry))
                ur = wd.ur
                g["banner"] = (f"missed: {wd.prefix}{wd.de} = {wd.en}" + (f" = {ur}" if ur else ""),
                               time.time() + 5.0)

    # cannon slides toward the word being typed (or the word just shot)
    aim = None
    if g["target"] is not None:
        aim = g["target"].cx
    elif g["bullets"]:
        aim = g["bullets"][0]["word"].cx
    ax = g["cannon_x"]
    if aim is not None:
        step = CANNON_SPEED * dt
        ax += max(-step, min(step, aim - ax))
    ax = max(3, min(w - 4, ax))
    g["cannon_x"] = ax
    g["aim_dx"] = (aim - ax) if aim is not None else 0.0

    # homing bullets
    for b in list(g["bullets"]):
        wd = b["word"]
        if b["x"] is None:
            b["x"], b["y"] = g["cannon_x"], h - 5.0
            g["flash"] = 0.12
        dx, dy = wd.cx - b["x"], wd.y - b["y"]
        dist = math.hypot(dx, dy * 2)
        step = BULLET_SPEED * dt
        b["dx"], b["dy"] = dx, dy
        if dist <= max(step, 1.5):
            if wd in g["words"]:
                g["words"].remove(wd)
            g["bullets"].remove(b)
            g["killed"] += 1
            if not wd.boss:
                g["batch"].append((wd.art, wd.de, wd.en, wd.ur_script, wd.ur_roman))
            recalled = wd.recall and not wd.revealed
            g["score"] += len(wd.de) * 10 * (2 if recalled else 1) + g["combo"]
            if not sent:
                if recalled:
                    MASTERY[wd.key] = min(3, MASTERY.get(wd.key, 0) + 1)
                elif wd.revealed:
                    MASTERY[wd.key] = 0
                else:
                    MASTERY[wd.key] = max(MASTERY.get(wd.key, 0), 1)
            if wd.boss and g.get("boss"):
                g["boss"]["hp"] -= 1
                if g["boss"]["hp"] <= 0:
                    end_boss(g)
            # level mode: a word counts once it was typed from memory (recall)
            if g.get("level_num") is not None and (recalled or sent):
                g.setdefault("level_seen", set()).add(keyof(wd.de))
            add_blast(g, wd, hit=True)
            audio.get_speaker().speak((wd.art + " " + wd.de).strip())
        else:
            b["trail"].append((b["x"], b["y"]))
            b["trail"] = b["trail"][-4:]
            f = step / dist
            b["x"] += dx * f
            b["y"] += dy * f

    for p in list(g["particles"]):
        p["life"] -= dt
        if p["life"] <= 0 or p["y"] >= h:
            g["particles"].remove(p)
            continue
        p["vy"] += 14 * dt
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
    for bl in list(g["blasts"]):
        bl["t"] += dt
        if bl["t"] > 0.45:
            g["blasts"].remove(bl)
    g["flash"] = max(0.0, g["flash"] - dt)
    if (not sent and not g.get("boss") and not g.get("level_complete")
            and len(g.get("batch", [])) >= BOSS_EVERY
            and not g.get("retry")          # wait for missed words to come back first
            and not g["words"]              # screen must be empty
            and not g["bullets"]            # bullet must have landed
            and len(g["pool"]) >= 1):
        start_boss(g)
    # Level-complete check: all unique words typed at least once
    if (g.get("level_num") is not None
            and not g.get("level_complete")
            and len(g.get("level_seen", set())) >= g.get("level_total", 1)):
        mark_done(g["level_key"])
        save_progress()
        g["level_seen"] = set()   # endless loop: counter restarts, words keep coming
        g["banner"] = ("LEVEL CLEARED - the loop continues!", time.time() + 4.0)


def draw_blasts(win, g):
    for bl in g["blasts"]:
        t, y = bl["t"], int(bl["y"])
        col = curses.color_pair(5 if bl["hit"] else 2) | curses.A_BOLD
        if t < 0.1:
            safe_add(win, y, bl["x"], bl["text"], col | curses.A_REVERSE)
        elif t < 0.4:
            p = (t - 0.1) / 0.3
            txt = "".join(c if r > p else " " for c, r in zip(bl["text"], bl["gone"]))
            safe_add(win, y, bl["x"], txt, col)
        if bl["hit"] and t < 0.4:
            fcol = curses.color_pair(5 if t < 0.2 else 2) | curses.A_BOLD
            for i, row in enumerate(FRAMES[min(3, int(t / 0.1))]):
                safe_add(win, y - 1 + i, int(bl["cx"]) - len(row) // 2, row, fcol)


def draw_cannon(win, g, h, w):
    cx = int(round(g["cannon_x"])) if g["cannon_x"] is not None else w // 2
    dx = g["aim_dx"]
    barrel = "/" if dx > 6 else "\\" if dx < -6 else "|"
    red = curses.color_pair(2) | curses.A_BOLD
    if g["flash"] > 0:
        safe_add(win, h - 5, cx - 1, "\\*/", curses.color_pair(5) | curses.A_BOLD)
    safe_add(win, h - 4, cx, barrel, curses.color_pair(5) | curses.A_BOLD)
    safe_add(win, h - 3, cx - 1, "▄█▄", red)
    safe_add(win, h - 2, cx - 2, "▟███▙", red)
    safe_add(win, h - 1, cx - 3, "(o)=(o)", curses.color_pair(3) | curses.A_BOLD)


def draw(win, g, h, w):
    win.erase()
    is_level = g.get("level_num") is not None
    if is_level:
        meta = g["level_meta"]
        seen = len(g.get("level_seen", set()))
        total = g.get("level_total", len(g["pool"]))
        level_hud = f" {meta['name']}   Words {seen}/{total}  "
        hud = (level_hud +
               f"Score {g['score']}   Correct {g['killed']}   "
               f"Missed {g['missed']}   Combo {g['combo']}   Sound {'ON' if audio.get_speaker().enabled else 'OFF'} ")
    else:
        hud = (f" Score {g['score']}   Level {level(g)}   Correct {g['killed']}   "
               f"Missed {g['missed']}   Combo {g['combo']}   Speed {g['speed']:.2f}x   Sound {'ON' if audio.get_speaker().enabled else 'OFF'} ")
    safe_add(win, 0, 0, hud, curses.color_pair(5) | curses.A_BOLD)
    hint = "ESC menu (saves)  TAB reset  F2 sound"
    hint += "  ? Merkhilfe" if g.get("category") == "sentences" else "  ? reveal"
    if w >= len(hud) + len(hint) + 2:
        safe_add(win, 0, w - len(hint) - 1, hint, curses.color_pair(4))
    boss = g.get("boss")
    if boss:
        bar = "#" * boss["hp"] + "-" * (boss["max"] - boss["hp"])
        text = f"RECALL [{bar}]  {boss['hp']}/{boss['max']}"
        safe_add(win, 1, max(0, (w - len(text)) // 2), text,
                 curses.color_pair(2) | curses.A_BOLD)
    banner = g.get("banner")
    if banner and time.time() < banner[1]:
        text = banner[0][:max(0, w - 2)]
        safe_add(win, 2 if boss else 1, max(0, (w - len(text)) // 2), text,
                 curses.color_pair(4) | curses.A_BOLD)
    for wd in g["words"]:
        if not wd.dying:
            draw_word(win, wd, wd is g["target"])
    draw_blasts(win, g)
    for p in g["particles"]:
        safe_add(win, int(p["y"]), int(p["x"]), p["ch"],
                 curses.color_pair(p["color"]) | curses.A_BOLD)
    for b in g["bullets"]:
        if b["x"] is None:
            continue
        for tx, ty in b["trail"]:
            safe_add(win, int(ty), int(tx), ".", curses.color_pair(4))
        if abs(b["dx"]) < abs(b["dy"]) * 0.5:
            glyph = "|"
        else:
            glyph = "/" if b["dx"] > 0 else "\\"
        safe_add(win, int(b["y"]), int(b["x"]), glyph, curses.color_pair(5) | curses.A_BOLD)
    draw_cannon(win, g, h, w)
    # Level-complete overlay
    if g.get("level_complete"):
        gold = curses.color_pair(5) | curses.A_BOLD
        dim = curses.color_pair(4)
        lines = [
            f"★  {g['level_meta']['name']} – Complete!  ★",
            "",
            f"Score: {g['score']}   Correct: {g['killed']}   Missed: {g['missed']}",
            f"Best combo: {g['best_combo']}",
            "",
            "Press ESC to return to the menu",
        ]
        bw = max(len(l) for l in lines) + 6
        y0 = max(1, (h - len(lines) - 2) // 2)
        x0 = max(0, (w - bw) // 2)
        safe_add(win, y0 - 1, x0, "┌" + "─" * (bw - 2) + "┐", dim)
        for i, line in enumerate(lines):
            attr = gold if i == 0 else (dim if not line else curses.color_pair(3))
            safe_add(win, y0 + i, x0 + 2, line, attr)
        safe_add(win, y0 + len(lines), x0, "└" + "─" * (bw - 2) + "┘", dim)
    win.refresh()


BGS_256 = (-1, 17, 52, 22, 53, 58, 23, 54)
BGS_8 = (-1, curses.COLOR_BLUE, curses.COLOR_BLACK)
FG_256 = (46, 203, 255, 51, 226, 207)
FG_8 = (curses.COLOR_GREEN, curses.COLOR_RED, curses.COLOR_WHITE,
        curses.COLOR_CYAN, curses.COLOR_YELLOW, curses.COLOR_MAGENTA)
BG_EVERY = 20  # correct words per background change


def apply_theme(win, idx):
    big = curses.COLORS >= 256
    bgs, fgs = (BGS_256, FG_256) if big else (BGS_8, FG_8)
    bg = bgs[idx % len(bgs)]
    for n, fg in enumerate(fgs, 1):
        curses.init_pair(n, fg, bg)
    curses.init_pair(7, fgs[2], bg)
    win.bkgd(" ", curses.color_pair(7))


def center(win, y, s, attr=0):
    _, w = win.getmaxyx()
    safe_add(win, y, max(0, (w - len(s)) // 2), s, attr)


def put_marked(win, y, x, text, base, hi):
    """Print text where *stars* are highlighted as the memory hooks."""
    for k, part in enumerate(re.split(r"\*(.+?)\*", text)):
        if not part:
            continue
        safe_add(win, y, x, part, hi if k % 2 else base)
        x += len(part)


def wrap_text(s, width):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def draw_help(win, g, h, w):
    """Merkhilfe overlay for the sentence currently being typed (pauses the game).
    Core sentences show sound-alikes + story; others show a basic card."""
    tgt = sequence_word(g)
    if tgt is None:
        return
    s = MNEMONICS.get(keyof(tgt.de))
    yellow = curses.color_pair(5) | curses.A_BOLD
    normal = curses.color_pair(3)
    dim = curses.color_pair(4)
    bw = min(w - 6, 96)
    if s is not None:
        lines = [(s[0], yellow), (f"= {s[1]}", normal), (f"= {s[2]}", normal), ("", normal)]
        for de, en, ur, sounds in s[3]:
            lines.append((f"  {de:<11} = {en} = {ur}", normal))
            lines.append((f"  {'':11} ~ {' / '.join(sounds)}", yellow))
        lines.append(("", normal))
        lines += [(t, normal) for t in wrap_text(s[4], bw - 4)]
    else:
        ur = tgt.ur_script if USE_URDU_SCRIPT else tgt.ur_roman
        lines = [(tgt.prefix + tgt.de, yellow), (f"= {tgt.en}", normal),
                 (f"= {ur}" if ur else "", normal), ("", normal),
                 ("Urdu respelling: " + mnemonics.urdu_sound(tgt.de), yellow),
                 ("(approximate - say it the way you read it)", dim)]
    y0 = max(1, (h - len(lines) - 2) // 2)
    x0 = max(0, (w - bw) // 2)
    safe_add(win, y0 - 1, x0, "\u250c" + "\u2500" * (bw - 2) + "\u2510", dim)
    for i, (text, attr) in enumerate(lines):
        put_marked(win, y0 + i, x0 + 2, text, attr, yellow)
    safe_add(win, y0 + len(lines), x0,
             "\u2514" + "\u2500" * (bw - 2) + "\u2518", dim)
    center(win, y0 + len(lines) + 1, "any key: back to the game", dim)


SECTION_ORDER = ("words", "sentences")
SECTION_TITLES = {"words": "WORDS", "sentences": "SENTENCES"}


def menu_layout():
    """[(section, [level numbers])] in display order — the menu hierarchy."""
    return [(sec, sorted(lvlmod.SECTIONS[sec])) for sec in SECTION_ORDER]


def draw_menu(win, h, w, layout, row, col, last):
    win.erase()
    gold = curses.color_pair(5) | curses.A_BOLD
    dim = curses.color_pair(4)
    normal = curses.color_pair(3)
    green = curses.color_pair(1) | curses.A_BOLD
    BW, GAP = 5, 2
    total_h = 4 + len(layout) * 6 + 3
    y = max(0, (h - total_h) // 2)

    center(win, y, "W O R T F A L L", gold)
    center(win, y + 1, "German = English = Urdu", dim)
    y += 3
    for r, (sec, nums) in enumerate(layout):
        done = sum(1 for n in nums if f"{sec}:{n}" in DONE)
        row_w = len(nums) * BW + (len(nums) - 1) * GAP
        left = max(0, (w - row_w) // 2)
        safe_add(win, y, left, f"{SECTION_TITLES[sec]}  {done}/{len(nums)}", gold)
        for c, n in enumerate(nums):
            x = left + c * (BW + GAP)
            finished = f"{sec}:{n}" in DONE
            picked = (r == row and c == col)
            attr = green if finished else normal
            if picked:
                attr = (curses.color_pair(1) if finished else curses.color_pair(5)) \
                    | curses.A_REVERSE | curses.A_BOLD
            safe_add(win, y + 1, x, "┌" + "─" * (BW - 2) + "┐", attr)
            safe_add(win, y + 2, x, "│" + f"{n:^{BW - 2}}" + "│", attr)
            safe_add(win, y + 3, x, "└" + "─" * (BW - 2) + "┘", attr)
        y += 5
    sec, nums = layout[row]
    meta = lvlmod.SECTIONS[sec][nums[col]]
    mark = "  ✓ done" if f"{sec}:{nums[col]}" in DONE else ""
    center(win, y, meta["name"] + mark, green if mark else normal)
    center(win, y + 1, f"{meta['description']}  ({len(meta['items'])})", dim)
    center(win, y + 3, "←→ level   ↑↓ section   ENTER play   Q quit", dim)
    if last:
        center(win, y + 5, last, curses.color_pair(6))
    win.refresh()


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    stdscr.nodelay(True)
    stdscr.keypad(True)
    apply_theme(stdscr, 0)

    theme, last_result = 0, ""
    layout = menu_layout()
    row, col = 0, 0
    g = None  # None = menu
    last = time.time()
    while True:
        h, w = stdscr.getmaxyx()
        now = time.time()
        dt = min(now - last, 0.1)
        last = now
        try:
            while True:
                ch = stdscr.get_wch()
                if g is None:
                    key = ch.lower() if isinstance(ch, str) else ch
                    nums = layout[row][1]
                    if key in (curses.KEY_UP, "k"):
                        row = (row - 1) % len(layout)
                        col = min(col, len(layout[row][1]) - 1)
                    elif key in (curses.KEY_DOWN, "j"):
                        row = (row + 1) % len(layout)
                        col = min(col, len(layout[row][1]) - 1)
                    elif key in (curses.KEY_LEFT, "h"):
                        col = (col - 1) % len(nums)
                    elif key in (curses.KEY_RIGHT, "l"):
                        col = (col + 1) % len(nums)
                    elif key in ("\n", "\r", curses.KEY_ENTER, " "):
                        g = new_level_game(layout[row][0], nums[col])
                        g["last_spawn"] = now
                        last_result = ""
                    elif key in ("q", "\x1b"):
                        return
                    continue
                if g.get("level_complete"):
                    # Any key press on the complete screen returns to the menu
                    if ch:
                        save_progress()
                        last_result = (
                            f"{g['level_meta']['name']} complete!  "
                            f"Score {g['score']}  Missed {g['missed']}  "
                            f"Best combo {g['best_combo']}")
                        g = None
                        theme = 0
                        apply_theme(stdscr, 0)
                    continue
                if g.get("help"):
                    g["help"] = False
                elif ch == "?":
                    tw = sequence_word(g)
                    if tw is not None:
                        if tw.recall and not tw.revealed:
                            tw.revealed = True
                            MASTERY[tw.key] = 0
                        g["help"] = True
                elif ch == "\x1b":
                    save_progress()
                    last_result = (f"Left {g['level_meta']['name']}: "
                                   f"{len(g['level_seen'])}/{g['level_total']} words, "
                                   f"score {g['score']}")
                    g = None
                    theme = 0
                    apply_theme(stdscr, 0)
                elif ch in ("+", "="):
                    g["speed"] = min(3.0, round(g["speed"] + 0.25, 2))
                elif ch in ("-", "_"):
                    g["speed"] = max(0.25, round(g["speed"] - 0.25, 2))
                elif ch in ("/", curses.KEY_F0 + 2):
                    audio.get_speaker().toggle()
                elif ch == "\t":
                    if g["target"]:
                        g["target"].typed = 0
                        g["target"] = None
                else:
                    handle_key(g, ch)
        except curses.error:
            pass
        if g is None:
            draw_menu(stdscr, h, w, layout, row, col, last_result)
        elif g.get("help"):
            draw_help(stdscr, g, h, w)   # paused: no update, no word movement
        elif g.get("level_complete"):
            draw(stdscr, g, h, w)         # show complete screen, no physics
        else:
            if h > 8 and w > 30:
                update(g, dt, now, h, w)
            idx = g["killed"] // BG_EVERY
            if idx != theme:
                theme = idx
                apply_theme(stdscr, theme)
            draw(stdscr, g, h, w)
        time.sleep(0.016)


if __name__ == "__main__":
    locale.setlocale(locale.LC_ALL, "")
    os.environ.setdefault("ESCDELAY", "25")
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
