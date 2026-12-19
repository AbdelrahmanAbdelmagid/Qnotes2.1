---
description: Plan the day around my Google Calendar; fills the note's Schedule and writes a Gemini file
argument-hint: [date YYYY-MM-DD, or tomorrow. Default today]
allowed-tools: Read, Write, Bash(python3 Meta/scripts/gcal_prep.py:*), Bash(python3 Meta/scripts/schedule.py:*), Bash(python3 Meta/scripts/tasks.py:*)
---
## Prepared (calendar synced, daily note created)
!`python3 Meta/scripts/gcal_prep.py $ARGUMENTS`

## Open tasks
!`python3 Meta/scripts/tasks.py 40`

## My goals and constraints
@Goals/Goals.md

## Saved prayer times (from /muslim)
!`test -f Meta/scratch/prayers.md && cat Meta/scratch/prayers.md || echo "(none saved yet — run /muslim)"`

---
Plan the TARGET DATE shown above.

RULES
1. Use ONLY the calendar events listed above. They are all my events; any other time is free. Never invent events.
2. Never overlap a calendar event. Keep 10 min between blocks. Stay inside my sleep and focus hours from the goals.
3. At most 3 priorities: OVERDUE and TODAY tasks first, then the earliest due date, each tied to a goal.
4. If saved prayer times above match TARGET DATE, leave a 15-min gap around each prayer time. Do NOT put prayer blocks into `blocks.md` (they stay out of Google Calendar).
5. Include breakfast, lunch and dinner, and the gym if my goals list it.
6. Every block ends with exactly one tag, and starts with its emoji:
   #study (study, homework, reading, labs, reports, research)  🔵
   #meal (breakfast, lunch, dinner, snacks)                      🟣
   #gym (workout)                                                🟣
   #other (anything else)                                        ⚪

STEP 1. Use the Write tool to create Meta/scratch/blocks.md (replace it if it exists). Up to 3 "focus:" lines first,
then one block per line, in EXACTLY this format (an example, use the real tasks and times; 24-hour times, bold, normal hyphen):

focus: Finish the PHYS111 report intro (due Thursday)
focus: Revise chapter 4
focus: Send the lab form
🟣 **08:00-08:30** Breakfast #meal
🔵 **09:00-10:30** PHYS111 report intro #study
🟣 **14:30-15:15** Lunch #meal
🟣 **18:00-19:00** Gym #gym
⚪ **21:00-21:15** Plan tomorrow #other

Do NOT write my calendar events in this file; the script adds them.

STEP 2. Run this with the Bash tool (use the TARGET DATE):
python3 Meta/scripts/schedule.py <TARGET DATE> --blocks Meta/scratch/blocks.md

STEP 3. If the output shows CONFLICT or IGNORED lines, fix blocks.md with Write and run STEP 2 again.
Then reply with a 5-line summary and the Gemini file path from the output. Do not paste the schedule again. $ARGUMENTS
