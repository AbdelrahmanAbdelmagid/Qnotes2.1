#!/usr/bin/env python3
"""Export MY Google Calendar events (secret iCal link in Meta/.ics_url) for the next N days.

Writes  Meta/calendar/events.json   (used by schedule.py)
        Meta/calendar/upcoming.md   (easy reading, weeks run Saturday to Friday)
Meta/my_events.txt holds the text that must appear in an event's title for it to count as yours
('all' or an empty file keeps every event). Needs: icalendar, recurring-ical-events (Meta/.venv).
"""
import datetime as dt, json, os, re, sys, tempfile, urllib.request
from pathlib import Path
import icalendar, recurring_ical_events

META = Path(__file__).resolve().parents[1]
DAYS = int(os.environ.get("DAYS", "14"))
norm = lambda s: re.sub(r"[\s.]+", "", s).lower()

url_file = META / ".ics_url"
if not url_file.exists():
    sys.exit("No Meta/.ics_url yet. Run ./install.sh to add your secret calendar link.")
url = url_file.read_text().strip()
pat_file = META / "my_events.txt"
needle = norm(pat_file.read_text(encoding="utf-8").strip()) if pat_file.exists() else ""
if needle == "all":
    needle = ""

now = dt.datetime.now().astimezone()
start = now.replace(hour=0, minute=0, second=0, microsecond=0)
end = start + dt.timedelta(days=DAYS)
first_day, last_day = start.date(), (end - dt.timedelta(days=1)).date()

cal = icalendar.Calendar.from_ical(urllib.request.urlopen(url, timeout=20).read())
events, skipped = [], 0
for e in recurring_ical_events.of(cal).between(start, end):
    title = re.sub(r"\s+", " ", str(e.get("SUMMARY", "(no title)"))).strip()
    if needle and needle not in norm(title):
        skipped += 1
        continue
    s = e["DTSTART"].dt
    en = e["DTEND"].dt if e.get("DTEND") else None
    if isinstance(s, dt.datetime):
        s = s.astimezone()
        en = en.astimezone() if isinstance(en, dt.datetime) else s + dt.timedelta(hours=1)
        events.append({"date": s.date().isoformat(), "start": s.strftime("%H:%M"),
                       "end": en.strftime("%H:%M") if en.date() == s.date() else "23:59",
                       "title": title, "allday": False})
    else:                                   # all-day event; DTEND is exclusive
        last = (en - dt.timedelta(days=1)) if isinstance(en, dt.date) and not isinstance(en, dt.datetime) else s
        d = s
        while d <= last:
            if first_day <= d <= last_day:
                events.append({"date": d.isoformat(), "start": "", "end": "", "title": title, "allday": True})
            d += dt.timedelta(days=1)
events.sort(key=lambda x: (x["date"], not x["allday"], x["start"]))

out_dir = META / "calendar"
out_dir.mkdir(parents=True, exist_ok=True)

def atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)

atomic(out_dir / "events.json", json.dumps({"synced": now.strftime("%Y-%m-%d %H:%M"), "days": DAYS, "events": events},
                                           ensure_ascii=False, indent=1))
lines = [f"Today is {now:%A %Y-%m-%d}. Synced {now:%Y-%m-%d %H:%M} (local time). Read-only.",
         "Only MY events are listed. Any time not listed is FREE. Weeks run Saturday to Friday.", ""]
for i in range(DAYS):
    d = (start + dt.timedelta(days=i)).date()
    if d.weekday() == 5 or i == 0:
        lines += [f"# Week starting Saturday {d - dt.timedelta(days=(d.weekday() - 5) % 7):%Y-%m-%d}", ""]
    lines.append(f"## {d:%A %Y-%m-%d}")
    todays = [x for x in events if x["date"] == d.isoformat()]
    lines += [f"- {'all day' if x['allday'] else x['start'] + '-' + x['end']}  {x['title']}" for x in todays] or ["- (free all day)"]
    lines.append("")
atomic(out_dir / "upcoming.md", "\n".join(lines))
print(f"ok: kept {len(events)} of my events, ignored {skipped} others")
