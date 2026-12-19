# Qnotes (Obsidian + Claude Code, tuned for a small local model)

## Install
    git clone https://github.com/AbdelrahmanAbdelmagid/Qnotes2.1.git ~/Qnotes
    cd ~/Qnotes && bash install.sh # creates vault folders, asks for habits and your secret calendar link

Already have a Qnotes vault? Upgrade it without touching your notes:

    git clone https://github.com/AbdelrahmanAbdelmagid/Qnotes2.1.git /tmp/qn
    bash /tmp/qn/install.sh --into ~/Qnotes

Then open the folder in Obsidian ("Open folder as vault"), turn off Restricted mode under
Settings > Community plugins, and check that "Tasks" is enabled.

## Daily use
- `qnotes` starts Claude Code in the vault. Then:
  - `/gcal-plan` plans today around your calendar (`/gcal-plan tomorrow` or a date works too).
    It fills the note's **Schedule** (📌 calendar events + 🔵🟣⚪ planned blocks, sorted by time) and writes
    `Meta/gemini/<date>.md`, a file to paste into Gemini so it adds the planned blocks to Google Calendar.
  - `/muslim` (fetches Cairo prayer times via local SearXNG MCP at `http://127.0.0.1:8000/mcp` and saves them to `Meta/scratch/prayers.md` for planning; `/muslim tomorrow` or a date works too).
  - `/today` / `/tomorrow` (interactive 7-question planner that fills Focus, Morning–Night plan, Schedule, new tasks, and focus habits).
  - `/week`, `/tasks`, `/add-task <text>`, `/review <what I did>`.
- `qday` (terminal) syncs the calendar and refreshes today's Schedule without Claude. Obsidian's own
  "Open today's note" button also works; run `qday` afterwards to fill in the calendar.
- Daily notes are named like `Mon 12, Dec 2026.md` inside `Daily/YYYY-MM/` (change `DAY_FMT` in
  `Meta/scripts/new_note.py` and the format in `.obsidian/daily-notes.json` together).
- Change habits: `bash install.sh --habits`. New notes use the new habits.

## Colours
Study = blue (Blueberry), meals and gym = violet (Grape), other = default. Edit `COLORS` at the top of
`Meta/scripts/schedule.py`. Gemini may not be able to set colours; titles also start with 🔵/🟣 as a fallback.

## Why it is fast on a small model
- `CLAUDE.md` is short and contains the full folder map, so the model never has to explore.
- Scripts do the discovery and the date/time work: open tasks, calendar sync, merging blocks, conflict checks.
- Slash commands inject the note, task list, calendar and goals straight into the prompt.
- The model only writes one small file (`Meta/scratch/blocks.md`); a script puts it into the note.
- `Reference/`, `Archive/`, `Attachments/` and `Meta/` are excluded from searches (`.ignore`).
- Use `/clear` between jobs so the context stays small.

## Notes
- Task format: `- [ ] text 📅 2026-12-14 ⏫`. Weekly goals carry the tag `#goal`.
- Daily habits are clickable `- [ ]` / `- [x]` checkboxes under `## ✅ Habits` (excluded from every Tasks query via `heading does not include Habits`). Weekly habit grids use `⬜` / `✅` tables.
- Your calendar link lives in `Meta/.ics_url` (git-ignored, unreadable by Claude). Only events whose title
  contains the text in `Meta/my_events.txt` are used; everything else counts as free time.
- Files named by date sort alphabetically in Obsidian's file list; sort by "modified time" there if you prefer.
