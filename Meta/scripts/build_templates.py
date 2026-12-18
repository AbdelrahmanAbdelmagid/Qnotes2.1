#!/usr/bin/env python3
"""build_templates.py [--remove "2 5"] [--add "💧 Water, Sleep 7h"]

Builds Meta/Templates/Daily.md and Weekly.md from Meta/src/*.tpl and Meta/habits.txt.
Edit Meta/habits.txt (one habit per line) and run this again to change your habits.
"""
import argparse, sys
from pathlib import Path

VAULT = Path(__file__).resolve().parents[2]
HABITS = VAULT / "Meta" / "habits.txt"
DEFAULT = ["🚶 Walking", "🏋️ Gym", "📚 Reading", "📖 Reading Quran",
           "🕌 Fajr", "🕌 Dhuhr", "🕌 Asr", "🕌 Maghrib", "🕌 Isha"]

ap = argparse.ArgumentParser()
ap.add_argument("--remove", default="")
ap.add_argument("--add", default="")
a = ap.parse_args()

habits = [h.strip() for h in HABITS.read_text(encoding="utf-8").splitlines() if h.strip()] if HABITS.exists() else list(DEFAULT)

drop = {int(x) for x in a.remove.replace(",", " ").split() if x.isdigit()}
habits = [h for i, h in enumerate(habits, 1) if i not in drop]

for item in a.add.split(","):
    item = item.replace("|", " ").strip()
    if not item:
        continue
    first = item[0]
    if first.isascii() or first.isalnum():      # no emoji given: add a neutral one
        item = "🔹 " + item
    if item not in habits:
        habits.append(item)

if not habits:
    sys.exit("No habits left; keep at least one.")
HABITS.write_text("\n".join(habits) + "\n", encoding="utf-8")

daily_rows = "\n".join(f"- [ ] {h}" for h in habits)
week_rows = "\n".join(f"| {h} | " + " | ".join(["⬜"] * 7) + " |" for h in habits)
out = VAULT / "Meta" / "Templates"
out.mkdir(parents=True, exist_ok=True)
for name in ("Daily", "Weekly"):
    src = (VAULT / "Meta" / "src" / f"{name}.tpl").read_text(encoding="utf-8")
    src = src.replace("{{HABIT_ROWS}}", daily_rows).replace("{{HABIT_GRID_ROWS}}", week_rows)
    (out / f"{name}.md").write_text(src, encoding="utf-8")

print(f"{len(habits)} habits:")
for i, h in enumerate(habits, 1):
    print(f"  {i}. {h}")
