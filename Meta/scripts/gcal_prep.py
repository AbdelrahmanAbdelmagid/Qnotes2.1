#!/usr/bin/env python3
"""gcal_prep.py [YYYY-MM-DD | today | tomorrow]

Syncs the calendar (never fails), creates the day's note if missing, puts your calendar events
into its Schedule section (keeping any planner blocks already there) and prints what the planner needs.
"""
import datetime as dt, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import new_note as nn
import schedule as sc

arg = " ".join(sys.argv[1:]).strip().lower()
today = dt.date.today()
if arg in ("", "today"):
    d = today
elif arg == "tomorrow":
    d = today + dt.timedelta(days=1)
else:
    try:
        d = dt.date.fromisoformat(arg)
    except ValueError:
        sys.exit("Use a date like 2026-12-12, or 'today' / 'tomorrow'.")

META = nn.VAULT / "Meta"
py = META / ".venv" / "bin" / "python"
if (META / ".ics_url").exists() and py.exists():
    try:
        r = subprocess.run([str(py), str(META / "scripts" / "sync_calendar.py")], capture_output=True, text=True, timeout=90)
        out = (r.stdout.strip().splitlines() or [""])[-1]
        err = (r.stderr.strip().splitlines() or ["unknown error"])[-1]
        sync = out if r.returncode == 0 else f"sync FAILED ({err}); using the last export"
    except Exception as e:
        sync = f"sync FAILED ({e}); using the last export"
else:
    sync = "calendar not linked yet (run ./install.sh); the schedule shows planner blocks only"

res = sc.build(d, None, gemini=False)
now = dt.datetime.now()
print(f"TARGET DATE: {d:%Y-%m-%d} ({d:%A})   <- use exactly this date in the commands below")
print(f"Today is {now:%A %Y-%m-%d}, {now.strftime('%I:%M %p').lstrip('0')}.")
print(f"Daily note: {res['path'].relative_to(nn.VAULT).as_posix()}")
print(f"Calendar: {sync}")
print("My calendar events on that day (these are ALL my events; any other time is free):")
rows = [f"  all day      {e['title']}" for e in res["allday"]]
rows += [f"  {sc.hm(b['s'])}-{sc.hm(b['e'])}  {b['title']}" for b in sorted(res["fixed"], key=lambda b: b["s"])]
print("\n".join(rows) if rows else "  (none: the whole day is free)")
print(f"Planner blocks already in the note: {len(res['planner'])} (a new plan replaces them)")
