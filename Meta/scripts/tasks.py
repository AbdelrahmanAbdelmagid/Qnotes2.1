#!/usr/bin/env python3
"""tasks.py [N]   List open tasks in the vault, soonest due first (default: 60).

One cheap call instead of the model searching the whole vault.
Tasks use the Obsidian Tasks format:  - [ ] text 📅 2026-12-12 ⏫
"""
import datetime as dt, re, sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[2]
SCAN = ["Daily", "Weekly", "Tasks", "Goals", "Notes", "Projects"]   # Reference/Archive/Attachments/Meta are skipped
TASK = re.compile(r"^\s*[-*]\s+\[ \]\s+(.*\S)\s*$")
DUE = re.compile(r"📅\s*(\d{4}-\d{2}-\d{2})")
PRI = {"🔺": 0, "⏫": 1, "🔼": 2, "🔽": 4, "⏬": 5}

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
HABIT_TAG = re.compile(r"(?:^|\s)#habit\b", re.I)

limit = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 60
today = dt.date.today().isoformat()
rows = []
for folder in SCAN:
    for f in sorted((VAULT / folder).rglob("*.md")):
        in_code = False
        in_plan = False
        habit_level = None
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            if "<!-- plan:begin -->" in line:
                in_plan = True
                continue
            if "<!-- plan:end -->" in line:
                in_plan = False
                continue
            hm = HEADING.match(line)
            if hm:
                level, title = len(hm.group(1)), hm.group(2)
                if habit_level is not None and level <= habit_level:
                    habit_level = None
                if "habit" in title.lower():
                    habit_level = level
                continue
            if in_plan or habit_level is not None:
                continue
            m = TASK.match(line)
            if not m:
                continue
            text = m.group(1)
            if HABIT_TAG.search(text):
                continue
            due = DUE.search(text)
            pri = next((v for k, v in PRI.items() if k in text), 3)
            rows.append((due.group(1) if due else "9999-99-99", pri, f.relative_to(VAULT).as_posix(), n, text))
rows.sort()
print(f"Open tasks: {len(rows)} (showing {min(limit, len(rows))}). Today is {today}.")
for due, pri, path, n, text in rows[:limit]:
    flag = "OVERDUE " if due < today else ("TODAY   " if due == today else "")
    print(f"{flag}{path}:{n}  {text}")
