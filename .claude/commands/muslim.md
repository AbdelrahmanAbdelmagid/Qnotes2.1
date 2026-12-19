---
description: Fetch Cairo prayer times via local SearXNG MCP (prayer_times.py), save to Meta/scratch/prayers.md, and add to the day's plan
argument-hint: [today | tomorrow | YYYY-MM-DD. Default today]
allowed-tools: Read, Edit, Bash(python3 Meta/scripts/prayer_times.py:*)
---
## Cairo prayer times (fetched from SearXNG MCP at http://127.0.0.1:8000/mcp and saved to Meta/scratch/prayers.md)
!`python3 Meta/scripts/prayer_times.py $ARGUMENTS`

---
If the output above starts with `ERROR:`, stop and show me that error. Do NOT guess or invent prayer times.

Otherwise, update the **Daily note** printed above:
1. `Read` the Daily note path first.
2. `Edit` ONLY inside `<!-- plan:begin -->` ... `<!-- plan:end -->` to add or update these prayer times as **plain bullets** (NO `- [ ]` checkboxes) in **12-hour format (AM/PM)**:
   - `### Morning ☀️` → `- **H:MM AM** 🕌 Fajr`, `- **H:MM AM** 🌅 Sunrise` (if listed), and `- **H:MM AM** 🕌 Dhuhr` if before `12:00 PM`
   - `### Afternoon ☀️` → `- **H:MM PM** 🕌 Dhuhr` (if `12:00 PM` or later), `- **H:MM PM** 🕌 Asr`
   - `### Evening 🌆` → `- **H:MM PM** 🕌 Maghrib`, `- **H:MM PM** 🕌 Isha`
3. Keep all other existing bullets inside `<!-- plan:begin -->` ... `<!-- plan:end -->`.
4. Do NOT touch `## ✅ Habits`, any ` ```tasks ` query block, `<!-- schedule:... -->`, `<!-- focus:... -->`, or `Meta/scratch/blocks.md`.
5. Finish with a short summary showing the saved 12-hour times (AM/PM), the source URL, and that `/today`, `/tomorrow`, and `/gcal-plan` will leave a 15-minute buffer around them.
