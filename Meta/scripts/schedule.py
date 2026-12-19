#!/usr/bin/env python3
"""schedule.py YYYY-MM-DD [--blocks FILE] [--no-gemini]

Fills the "Schedule" section of that day's note with
  📌 your Google Calendar events (Meta/calendar/events.json) and
  🔵 🟣 ⚪ the planner's blocks (from --blocks FILE, or the ones already in the note),
sorted by time, checks for overlaps, and writes the Gemini file Meta/gemini/<date>.md.
Lines starting with "focus:" in the blocks file fill "Today's focus" (max 3).

Block line format:   🔵 **9:00 AM-10:30 AM** Physics problem set #study      (#study #meal #gym #other)
Accepts both 12-hour (AM/PM) and 24-hour times; outputs 12-hour format.
Colours are decided here from the tag, never by the AI.
"""
import argparse, datetime as dt, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_note as nn

VAULT = nn.VAULT
EVENTS = VAULT / "Meta" / "calendar" / "events.json"

# ---- edit these if you change your mind ---------------------------------------
COLORS = {                      # tag: (Google Calendar colour name, emoji)
    "study": ("Blueberry (blue)", "🔵"),
    "meal":  ("Grape (violet)",   "🟣"),
    "gym":   ("Grape (violet)",   "🟣"),
    "other": (None,               "⚪"),
}
EMOJI_IN_TITLE = os.environ.get("NO_EMOJI") != "1"   # NO_EMOJI=1 removes 🔵/🟣 from Gemini titles
# --------------------------------------------------------------------------------
FIXED = "📌"
PRAYER = re.compile(r"\b(pray(?:er|ers)?|salah|salat|fajr|dhuhr|zuhr|duhr|asr|maghrib|isha|ishaa|tahajjud|taraweeh)\b", re.I)
BLOCK = re.compile(r"^\s*(?:[-*]\s+)?(?:[^\w\s*#]+\s+)?\*\*(\d{1,2}:\d{2}(?:\s*[AaPp][Mm])?)\s*[-\u2013\u2014]\s*(\d{1,2}:\d{2}(?:\s*[AaPp][Mm])?)\*\*\s+(.+?)\s*$")
TAG = re.compile(r"\s+#(\w+)\s*$")
RULES = [
    ("meal",  r"\b(breakfast|lunch|dinner|meal|snack|eat|suhoor|iftar)\b"),
    ("gym",   r"\b(gym|workout|exercise|training|run|jog|lifting)\b"),
    ("study", r"\b(study|revise|revision|read|reading|homework|assignment|lab|labs|physics|phys\d*|report|problem|problems|lecture|exam|project|research|write|writing|code|coding)\b"),
]
SEC = re.compile(r"<!-- schedule:begin -->.*?<!-- schedule:end -->", re.S)
FOC = re.compile(r"<!-- focus:begin -->.*?<!-- focus:end -->", re.S)


def mins(s):
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2}):(\d{2})(?:\s*([AaPp][Mm]))?", s)
    if not m:
        raise ValueError(f"Bad time: {s}")
    h, mm, ampm = int(m.group(1)), int(m.group(2)), m.group(3)
    if not (0 <= mm < 60):
        raise ValueError(f"Bad minute: {s}")
    if ampm:
        if not (1 <= h <= 12):
            raise ValueError(f"Bad 12h hour: {s}")
        if ampm.upper() == "AM":
            h = 0 if h == 12 else h
        else:
            h = 12 if h == 12 else h + 12
    else:
        if not (0 <= h <= 24) or (h == 24 and mm > 0):
            raise ValueError(f"Bad 24h hour: {s}")
    return h * 60 + mm


def hm(m):
    if m >= 24 * 60:
        return "12:00 AM"
    h, mm = divmod(m, 60)
    ampm = "AM" if h < 12 else "PM"
    h12 = h % 12 or 12
    return f"{h12}:{mm:02d} {ampm}"


def classify(title):
    for tag, rx in RULES:
        if re.search(rx, title, re.I):
            return tag
    return "other"


def parse_block(raw):
    """dict for a valid block line, None if the line is not a block line, 'bad' if the times are invalid."""
    m = BLOCK.match(raw)
    if not m:
        return None
    a, b, rest = m.groups()
    t = TAG.search(rest)
    tag = t.group(1).lower() if t else None
    title = re.sub(r"\s+", " ", (TAG.sub("", rest) if t else rest)).strip()
    try:
        s, e = mins(a), mins(b)
    except ValueError:
        return "bad"
    if not (0 <= s < e <= 24 * 60):
        return "bad"
    if tag != "fixed" and tag not in COLORS:
        tag = classify(title)
    return {"s": s, "e": e, "title": title, "tag": tag}


def tzname():
    try:
        p = os.path.realpath("/etc/localtime")
        if "zoneinfo/" in p:
            return p.split("zoneinfo/", 1)[1]
    except Exception:
        pass
    return dt.datetime.now().astimezone().tzname()


def build(d, blocks_file=None, gemini=True):
    iso = f"{d:%Y-%m-%d}"
    path, _ = nn.ensure("day", d)
    text = path.read_text(encoding="utf-8")
    notes, planner, focus = [], [], []

    if blocks_file:
        for raw in Path(blocks_file).read_text(encoding="utf-8").splitlines():
            s = raw.strip()
            if not s:
                continue
            if s.lower().startswith("focus:"):
                if s[6:].strip():
                    focus.append(s[6:].strip())
                continue
            r = parse_block(raw)
            if isinstance(r, dict):
                planner.append(r)
            else:
                notes.append(f"IGNORED line (wrong format or bad times): {s}")
    else:
        m = SEC.search(text)
        for raw in (m.group(0).splitlines() if m else []):
            r = parse_block(raw)
            if isinstance(r, dict):
                planner.append(r)

    planner = [b for b in planner if b["tag"] != "fixed"]
    kept = []
    for b in planner:
        if PRAYER.search(b["title"]):
            notes.append(f"DROPPED (prayer times are never scheduled): {hm(b['s'])}-{hm(b['e'])} {b['title']}")
        else:
            kept.append(b)
    planner = kept

    events, synced = [], None
    if EVENTS.exists():
        data = json.loads(EVENTS.read_text(encoding="utf-8"))
        synced = data.get("synced")
        events = [e for e in data.get("events", []) if e["date"] == iso]
    allday = [e for e in events if e["allday"]]
    fixed = [{"s": mins(e["start"]), "e": mins(e["end"]), "title": e["title"], "tag": "fixed"}
             for e in events if not e["allday"]]

    everything = sorted(fixed + planner, key=lambda b: (b["s"], b["e"]))
    for i, a in enumerate(everything):
        for b in everything[i + 1:]:
            overlap = a["s"] < b["e"] and b["s"] < a["e"]
            both_calendar = a["tag"] == "fixed" and b["tag"] == "fixed"
            if overlap and not both_calendar:
                notes.append(f"CONFLICT: {hm(a['s'])}-{hm(a['e'])} {a['title']}  overlaps  {hm(b['s'])}-{hm(b['e'])} {b['title']}")

    emoji = lambda t: FIXED if t == "fixed" else COLORS[t][1]
    lines = [f"- {FIXED} all day · {e['title']} #fixed" for e in allday]
    lines += [f"- {emoji(b['tag'])} **{hm(b['s'])}-{hm(b['e'])}** {b['title']} #{b['tag']}" for b in everything]
    if not lines:
        lines = ["_Nothing scheduled._"]
    foot = f"_Calendar synced {synced}" if synced else "_No calendar data yet"
    lines.append(f"{foot} · {len(planner)} planned block(s)_")
    body = "<!-- schedule:begin -->\n" + "\n".join(lines) + "\n<!-- schedule:end -->"

    if SEC.search(text):
        text = SEC.sub(lambda m: body, text, count=1)
    else:                                   # older note without the section: add it before the daily tasks
        block = "## 🗓️ Schedule\n" + body + "\n\n"
        i = text.find("## ✅ Daily tasks")
        text = text[:i] + block + text[i:] if i >= 0 else text.rstrip("\n") + "\n\n" + block

    if focus:
        fbody = "<!-- focus:begin -->\n" + "\n".join(f"{i}. {f}" for i, f in enumerate(focus[:3], 1)) + "\n<!-- focus:end -->"
        if FOC.search(text):
            text = FOC.sub(lambda m: fbody, text, count=1)
        else:
            notes.append("NOTE: this note has no focus markers, so the focus lines were not written.")
    path.write_text(text, encoding="utf-8")

    gem = None
    if gemini and planner:
        gem = write_gemini(d, planner)
    return {"path": path, "fixed": fixed, "allday": allday, "planner": planner, "notes": notes,
            "gemini": gem, "synced": synced}


def write_gemini(d, planner):
    out = [f"# Gemini file for {d:%A %Y-%m-%d}", "",
           "Copy EVERYTHING below the line into Gemini (with the Google Calendar extension on).",
           "Colours: Blueberry = blue (study), Grape = violet (meals and gym). Titles also start with",
           "🔵 / 🟣 so you can see the category even if a colour does not get applied.", "", "---", "",
           "Please add these events to my Google Calendar (my primary calendar).",
           f"Date: {d:%A, %Y-%m-%d}. Timezone: {tzname()}.",
           "Create each event exactly as listed: same title, same start, same end, and the colour given.",
           "The colour names are Google Calendar's event colours. Do not add, change or delete any other event.",
           "Do not add prayer times.", ""]
    for i, b in enumerate(sorted(planner, key=lambda b: (b["s"], b["e"])), 1):
        color, emoji = COLORS[b["tag"]]
        shown = f"{emoji} {b['title']}" if EMOJI_IN_TITLE else b["title"]
        out += [f"{i}. Title: {shown}", f"   Start: {d:%Y-%m-%d} {hm(b['s'])}", f"   End: {d:%Y-%m-%d} {hm(b['e'])}",
                f"   Color: {color if color else 'default (do not set a colour)'}", ""]
    out += ["When finished, reply with a table of the events you created and the colour set on each.",
            "If you cannot set a colour, tell me which events it failed on instead of skipping them silently."]
    dest = VAULT / "Meta" / "gemini" / f"{d:%Y-%m-%d}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("date")
    ap.add_argument("--blocks")
    ap.add_argument("--no-gemini", action="store_true")
    a = ap.parse_args()
    try:
        d = dt.date.fromisoformat(a.date)
    except ValueError:
        sys.exit(f"Bad date: {a.date} (use YYYY-MM-DD)")
    if a.blocks and not Path(a.blocks).exists():
        sys.exit(f"Blocks file not found: {a.blocks}")
    r = build(d, a.blocks, gemini=not a.no_gemini)
    print(f"Schedule updated: {r['path'].relative_to(VAULT).as_posix()}")
    print(f"  calendar events: {len(r['fixed']) + len(r['allday'])}, planner blocks: {len(r['planner'])}")
    if r["gemini"]:
        print(f"  Gemini file: {r['gemini'].relative_to(VAULT).as_posix()}")
    for n in r["notes"]:
        print("  " + n)
    if any(n.startswith(("CONFLICT", "IGNORED")) for n in r["notes"]):
        print("FIX the lines above in the blocks file and run the same command again.")


if __name__ == "__main__":
    main()
