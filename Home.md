# Qnotes Dashboard

## Quick Links
- [[Goals/Goals|🎯 Goals & Constraints]]
- [[Tasks/Inbox|📥 Task Inbox]]
- Folders: `Daily/` · `Weekly/` · `Projects/` · `Notes/` · `Reference/` · `Archive/`

## Due Today or Overdue
```tasks
not done
heading does not include Habits
tags do not include #habit
path does not include Meta/
due before tomorrow
sort by due
sort by priority
```

## All Undone Tasks
```tasks
not done
heading does not include Habits
tags do not include #habit
path does not include Meta/
sort by due
sort by priority
```

## Tasks Older Than 2 Weeks
```tasks
not done
heading does not include Habits
tags do not include #habit
path does not include Meta/
due before 14 days ago
sort by due
```

## Weekly Goals
```tasks
not done
path includes Weekly/
tags include #goal
heading does not include Habits
tags do not include #habit
sort by due
```

## Done Today
```tasks
done today
heading does not include Habits
tags do not include #habit
```

## Daily Workflow
- `/muslim` — fetch Cairo prayer times via local SearXNG MCP (`http://127.0.0.1:8000/mcp`) and plan around them.
- `/today` & `/tomorrow` — interactive 7-question planner (fills Focus, Morning–Night plan, Schedule, tasks, focus habits, and backup blocks).
- `/gcal-plan` — quick calendar-based plan + Gemini export (`Meta/gemini/<date>.md`).
- `/review` — end-of-day check-in (ticks done tasks/habits, marks canceled tasks `[-]`, logs feedback).
- `/week` — Saturday-to-Friday weekly review and planning.
- `qday` (terminal) — sync calendar and refresh today's Schedule without Claude.
- Daily habits are clickable `- [ ]` / `- [x]` checkboxes under `## ✅ Habits` and are excluded from every Tasks query via `heading does not include Habits`.
