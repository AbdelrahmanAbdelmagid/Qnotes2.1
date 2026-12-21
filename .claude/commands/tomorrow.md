---
description: Interactive plan for tomorrow: asks 7 questions, then fills tomorrow's note, schedule, tasks, and focus habits
allowed-tools: Read, Edit, Write, Bash(python3 Meta/scripts/gcal_prep.py:*), Bash(python3 Meta/scripts/schedule.py:*), Bash(python3 Meta/scripts/tasks.py:*)
---
## Prepared (calendar synced, tomorrow's note ready)
!`python3 Meta/scripts/gcal_prep.py tomorrow`

## Open tasks
!`python3 Meta/scripts/tasks.py 40`

## My habits
@Meta/habits.txt

## My goals and constraints
@Goals/Goals.md

## Saved prayer times (from /muslim)
!`test -f Meta/scratch/prayers.md && cat Meta/scratch/prayers.md || echo "(none saved yet — run /muslim tomorrow)"`

---
Fill tomorrow's note (the TARGET DATE and Daily note path shown above) in TWO phases.

### PHASE 1 — Ask 7 questions, ONE AT A TIME
Do NOT edit or write any file during Phase 1.
Ask **only ONE question per message**, labeled `**Question X/7:**`, then **STOP and wait for my reply** before asking the next question. Never bundle multiple questions in one message. If I reply "skip" or "none", move straight to the next question. Start with Question 1/7 now:
1. **Calendar events:** List my calendar events for tomorrow from above (or say "none"). Are all of these still happening as listed, or should any be skipped?
2. **Extra events:** Do you want to add any other events tomorrow? (title + start-end in 12h time with AM/PM, or "none")
3. **Day hours & routine:** What time do you start and end tomorrow, and should I block breakfast, lunch, dinner, or gym?
4. **Tasks:** Which open tasks above will you do tomorrow, and what new tasks do you want to add? (include due date/priority if any)
5. **Top 3 focus:** Which 1-3 items should go in "Today's focus" for tomorrow?
6. **Habits to focus on:** Which habits from the list above do you want to focus on tomorrow? (optional short note)
7. **End-of-day backup:** If you don't finish your tasks during the daytime tomorrow, should I add catch-up/backup event(s) at the end of the day? (title + start-end time, or "none")

### PHASE 2 — Only AFTER I answer Question 7/7 (or say "done"), fill tomorrow's note
Do NOT invent tasks, events, dates, or habits. Use only my answers + the lists above.

**STEP 1. Write `Meta/scratch/blocks.md`** (replace if it exists) using the Write tool:
- First, up to 3 `focus:` lines from answer 5 (or top picks from answer 4).
- Next, one block per line for: extra events (2), meals/gym if wanted (3), task blocks (4), and end-of-day backup/catch-up blocks if wanted (7).
- Use EXACTLY this format (12-hour times with AM/PM, bold, normal hyphen, one tag at the end):
  ```
  focus: Finish the PHYS111 report intro
  🟣 **8:00 AM-8:30 AM** Breakfast #meal
  🔵 **9:00 AM-10:30 AM** PHYS111 report intro #study
  🟣 **6:00 PM-7:00 PM** Gym #gym
  ⚪ **9:00 PM-10:00 PM** Backup: finish unfinished tasks #other
  ```
- Tags & emojis: `#study` 🔵 (study, reading, labs, reports, coding) · `#meal` 🟣 · `#gym` 🟣 · `#other` ⚪ (backup/catch-up/anything else).
- Rules: Do NOT copy my calendar events into `blocks.md` (the script adds them). Respect my fixed work schedule from `Goals/Goals.md` (Sun–Wed) without asking for it, and do NOT schedule overlapping blocks. If saved prayer times above match TARGET DATE, leave a 15-min gap around each prayer time (do NOT put prayer blocks in `blocks.md`; `schedule.py` keeps them out of Google Calendar). Do NOT overlap calendar events (unless I said in Q1 to skip one). Keep 10 min between blocks. Stay inside my start/end hours from Q3.

**STEP 2. Update Schedule & Focus** with the Bash tool (use the exact TARGET DATE from above):
```
python3 Meta/scripts/schedule.py <TARGET DATE> --blocks Meta/scratch/blocks.md
```
If the output shows `IGNORED`, or a `CONFLICT` with a calendar event I did NOT skip in Q1, fix `Meta/scratch/blocks.md` with Write and run STEP 2 again.

**STEP 3. Edit tomorrow's note** (Read it first so you have the latest content after Step 2):
1. **Planned Day Schedule:** Fill inside `<!-- plan:begin -->` ... `<!-- plan:end -->` using plain bullets (`-`) — NO `- [ ]` checkboxes — grouped into `### Morning ☀️`, `### Afternoon ☀️`, `### Evening 🌆`, and `### Night 🌙`, using **12-hour format (AM/PM)** for all times. Include calendar events with `@location` (from `gcal_prep.py tomorrow`), any matching saved prayer times from `/muslim` (plain bullets like `- **H:MM AM** 🕌 Fajr`), focus tasks with priority words, and any Q7 backup items marked `_(if not done)_` in Evening/Night.
2. **Daily tasks:** Under `## ✅ Daily tasks` (above `**Due today or overdue**`), add ONLY the NEW tasks I gave in Q4 (do not duplicate existing open tasks). Format: `- [ ] text 📅 YYYY-MM-DD ⏫` (use `<TARGET DATE>` if I didn't give a due date; keep priority only if I gave one or clearly implied it). Never add habits as `- [ ]` tasks.
3. **Habits:** Under `## ✅ Habits`, keep every habit as `- [ ]` (do NOT mark them `[x]`). For the habits I chose in Q6, append `(focus)` or my short note at the end of the line (e.g. `- [ ] 🚶 Walking (focus)`). Keep all habits under `## ✅ Habits` with no sub-headings so Tasks queries exclude them.
4. **Notes & Productivity Feedback:** Under `## 💡 Notes & Productivity Feedback`, fill `- **Notes:**` only if I skipped a calendar event in Q1 or added an end-of-day backup block in Q7 (e.g. `Backup if daytime slips: 9:00 PM-10:00 PM ...`).
5. Do NOT touch any ` ```tasks ` query blocks, `<!-- schedule:... -->` markers, or `<!-- focus:... -->` markers.

**STEP 4. Reply** with a concise 4-line summary (focus, blocks count, new tasks + focus habits, backup block if any, and Gemini file path if created), using 12-hour format (AM/PM) for any times mentioned. Do not paste the full schedule again.

$ARGUMENTS
