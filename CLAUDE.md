# Qnotes vault (Obsidian). Help me plan days, tasks and habits. Be brief.

## Map (this is the whole layout; do not run ls or find)
- Home.md                         vault dashboard (links + live task queries)
- Daily/YYYY-MM/Ddd DD, Mon YYYY.md   daily notes, e.g. "Fri 11, Dec 2026.md" (frontmatter has the ISO date)
- Weekly/YYYY-MM-DD.md          weekly notes, named by the SATURDAY that starts the week (Sat to Fri)
- Tasks/Inbox.md                quick-capture tasks
- Goals/Goals.md                my goals and constraints
- Notes/  Projects/             knowledge and projects
- Reference/ Archive/ Attachments/   big or old, never read unless I name a file
- Meta/calendar/upcoming.md     my calendar events (auto-synced, read-only)
- Meta/scratch/blocks.md        where /gcal-plan blocks are written
- Meta/scratch/prayers.md       Cairo prayer times saved by /muslim (read when planning)
- Meta/                         everything else is templates and scripts, do not edit

## Tools (use these instead of searching)
- python3 Meta/scripts/new_note.py day|week --print   create/open a note and show it
- python3 Meta/scripts/tasks.py 40                    open tasks, soonest due first
- python3 Meta/scripts/gcal_prep.py [date]            sync calendar, open that day's note
- python3 Meta/scripts/prayer_times.py [date]         fetch Cairo prayer times via SearXNG MCP into Meta/scratch/prayers.md
- python3 Meta/scripts/schedule.py <date> --blocks Meta/scratch/blocks.md
                                                      merge planner blocks + calendar into the note, write the Gemini file

## Task format (Obsidian Tasks plugin)
- [ ] text 📅 YYYY-MM-DD ⏫        (⏫ high, 🔼 medium, 🔽 low)
Finished: change [ ] to [x] and append ✅ YYYY-MM-DD. Canceled: change [ ] to [-]. Weekly goals get the tag #goal.
Daily habits live under `## ✅ Habits` as plain `- [ ]` / `- [x]` checkboxes (excluded from all Tasks queries via `heading does not include Habits` and skipped by `tasks.py`).

## Rules
- Read a note before editing it. Make small edits. Never invent tasks, dates, events or habits.
- Always display and talk about times in 12-hour format (e.g. `8:00 AM`, `4:00 PM`), except inside `Meta/scratch/blocks.md` if a script requires 24-hour `HH:MM`.
- Never touch the ```tasks query blocks or the Schedule/Focus markers. In Planned Day Schedule use plain bullets (no `- [ ]` checkboxes).
- Under `## ✅ Habits`, never add sub-headings (that would break the `heading does not include Habits` filter). When planning, keep habits `[ ]` and append `(focus)` if chosen; in `/review`, tick `[x]`. In weekly habit grid tables only change ⬜ to ✅.
- The calendar export lists only my events. All other time is free.
- Schedule tags: #study 🔵, #meal and #gym 🟣, #other ⚪. Calendar events are #fixed 📌.
- If Meta/scratch/prayers.md matches the target date, leave a 15-min gap around each prayer time when planning and show them as plain bullets in Planned Day Schedule (do not add them to blocks.md / Google Calendar).
- Weeks start on Saturday. Write math as $inline$ and $$display$$.
