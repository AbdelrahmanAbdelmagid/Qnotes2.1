#!/usr/bin/env python3
"""new_note.py day|week [--date YYYY-MM-DD] [--print]

Creates the daily note (or the weekly note of that day's week) from Meta/Templates, if missing.
Daily notes are named like  Mon 12, Dec 2026.md  inside Daily/YYYY-MM/.
Weeks run Saturday to Friday; weekly notes are named after the Saturday that starts the week.
Prints the note's path; --print also prints its content.
"""
import argparse, datetime as dt, re, sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[2]
WEEK_START = 5                      # Monday=0 ... Saturday=5
DAY_FMT = "ddd DD, MMM YYYY"        # e.g. Mon 12, Dec 2026. Keep in sync with .obsidian/daily-notes.json
TOKEN = re.compile(r"YYYY|YY|MMMM|MMM|MM|M|dddd|ddd|DD|D")


def fmt(d, f):
    m = {"YYYY": str(d.year), "YY": f"{d.year % 100:02d}", "MMMM": d.strftime("%B"), "MMM": d.strftime("%b"),
         "MM": f"{d.month:02d}", "M": str(d.month), "dddd": d.strftime("%A"), "ddd": d.strftime("%a"),
         "DD": f"{d.day:02d}", "D": str(d.day)}
    return TOKEN.sub(lambda x: m[x.group(0)], f)


def week_bounds(d):
    start = d - dt.timedelta(days=(d.weekday() - WEEK_START) % 7)
    return start, start + dt.timedelta(days=6)


def daily_path(d):
    return VAULT / "Daily" / f"{d:%Y-%m}" / f"{fmt(d, DAY_FMT)}.md"


def weekly_path(d):
    return VAULT / "Weekly" / f"{week_bounds(d)[0]:%Y-%m-%d}.md"


def render(text, d, title, start, end):
    text = re.sub(r"\{\{date:([^}]+)\}\}", lambda m: fmt(d, m.group(1)), text)
    text = text.replace("{{date}}", f"{d:%Y-%m-%d}").replace("{{title}}", title)
    return text.replace("{{weekstart}}", f"{start:%Y-%m-%d}").replace("{{weekend}}", f"{end:%Y-%m-%d}")


def ensure(kind, d):
    """Create the note if missing. Returns (path, created)."""
    start, end = week_bounds(d)
    if kind == "day":
        path, tpl, title = daily_path(d), VAULT / "Meta" / "Templates" / "Daily.md", fmt(d, DAY_FMT)
    else:
        path, tpl, title = weekly_path(d), VAULT / "Meta" / "Templates" / "Weekly.md", f"{start:%Y-%m-%d}"
    if path.exists():
        return path, False
    if not tpl.exists():
        sys.exit(f"Missing template: {tpl}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(tpl.read_text(encoding="utf-8"), d, title, start, end), encoding="utf-8")
    return path, True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["day", "week"])
    ap.add_argument("--date")
    ap.add_argument("--print", action="store_true", dest="show")
    a = ap.parse_args()
    d = dt.date.fromisoformat(a.date) if a.date else dt.date.today()
    path, created = ensure(a.kind, d)
    print(("created: " if created else "exists: ") + path.relative_to(VAULT).as_posix())
    if a.show:
        print("-----")
        print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
