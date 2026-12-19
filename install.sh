#!/usr/bin/env bash
# install.sh - set up (or upgrade) the Qnotes vault.
#
#   bash install.sh                      set up the vault in the folder this file lives in
#   bash install.sh --into ~/Qnotes      UPGRADE an existing vault: new scripts, commands and templates are copied in,
#                                        your notes, goals, tasks and habits are kept (replaced files are saved as .bak)
#   bash install.sh --habits             only the habits step
#   bash install.sh --yes                no questions (env: HABITS_REMOVE, HABITS_ADD, CALENDAR_URL, MY_EVENTS)
#
# It asks which habits to track, asks for your secret Google Calendar link EVERY run
# (Enter keeps the saved one), builds your templates and creates the launchers qnotes and qday.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VAULT="$SRC"
PORT="${LLAMA_PORT:-9931}"
ASK=1; ONLY_HABITS=0; INTO=""
while [ $# -gt 0 ]; do
  case "$1" in
    --yes) ASK=0 ;;
    --habits) ONLY_HABITS=1 ;;
    --into) shift; INTO="${1:?--into needs a folder}" ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
  shift
done
[ -t 0 ] || ASK=0

say()  { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m  %s\n' "$*"; }
command -v python3 >/dev/null || { echo "python3 is required (sudo pacman -S python)"; exit 1; }

if [ -n "$INTO" ]; then
  [ -d "$INTO" ] || { echo "Folder not found: $INTO"; exit 1; }
  VAULT="$(cd "$INTO" && pwd)"
fi

managed_copy() {   # always update; keep the previous copy as .bak when it differs
  local rel="$1" s="$SRC/$1" t="$VAULT/$1"
  mkdir -p "$(dirname "$t")"
  if [ -e "$t" ] && ! cmp -s "$s" "$t"; then cp "$t" "$t.bak"; fi
  cp "$s" "$t"
}
keep_copy() {      # only when missing (your data)
  local rel="$1"
  [ -e "$SRC/$rel" ] || return 0
  [ -e "$VAULT/$rel" ] || { mkdir -p "$(dirname "$VAULT/$rel")"; cp "$SRC/$rel" "$VAULT/$rel"; }
}

if [ "$VAULT" != "$SRC" ]; then
  say "Upgrading the vault at $VAULT (your notes, goals, tasks and habits are kept)"
  (cd "$SRC" && find CLAUDE.md README.md .ignore .claude/commands .claude/settings.json .obsidian/daily-notes.json \
       Meta/scripts Meta/src -type f -not -name '*.pyc' -not -path '*/__pycache__/*') | while read -r rel; do managed_copy "$rel"; done
  for rel in Home.md Meta/habits.txt .obsidian/app.json .obsidian/templates.json \
             .obsidian/community-plugins.json .obsidian/plugins/obsidian-tasks-plugin/main.js \
             .obsidian/plugins/obsidian-tasks-plugin/manifest.json .obsidian/plugins/obsidian-tasks-plugin/styles.css \
             Meta/scratch/.gitkeep; do keep_copy "$rel"; done
  touch "$VAULT/.gitignore"
  while read -r line; do grep -qxF "$line" "$VAULT/.gitignore" || echo "$line" >> "$VAULT/.gitignore"; done < "$SRC/.gitignore"
fi

# Always ensure the full vault folder structure and starter files exist (for any user / fresh clone).
mkdir -p "$VAULT"/{Daily,Weekly,Tasks,Goals,Notes,Projects,Reference,Archive,Attachments,Meta/scratch}
if [ ! -e "$VAULT/Goals/Goals.md" ]; then
  cat > "$VAULT/Goals/Goals.md" <<'EOF'
# Goals

## Long-term (1-5 years)
- 

## This term
- 

## This month
- 

## Constraints
- Sleep (bed / wake):
- Best focus hours:
- Fixed commitments (classes, labs):
- Max deep-work hours per day:
EOF
fi
if [ ! -e "$VAULT/Tasks/Inbox.md" ]; then
  cat > "$VAULT/Tasks/Inbox.md" <<'EOF'
# Inbox
Quick capture. One task per line, e.g.  `- [ ] Email the supervisor 📅 2026-12-14 🔼`
Claude can move these into daily or weekly notes when planning.
EOF
fi

cd "$VAULT"
chmod +x Meta/scripts/*.py install.sh 2>/dev/null || true
say "Vault: $VAULT"
case "$VAULT" in
  *" "* | *"("* | *")"*)
    warn "This path has spaces or brackets. Small local models often mangle such paths in shell commands."
    warn "A path like ~/Qnotes is safer (you can move the folder and re-run this script)." ;;
esac

# ---------- habits ----------
say "Habits"
python3 Meta/scripts/build_templates.py >/dev/null    # make sure Meta/habits.txt exists
REMOVE="${HABITS_REMOVE:-}"; ADD="${HABITS_ADD:-}"
if [ "$ASK" = 1 ]; then
  echo "Your habits right now:"
  nl -w3 -s'. ' Meta/habits.txt
  echo
  read -rp "Remove any? Type their numbers separated by spaces (Enter = keep all): " REMOVE || true
  echo "Add new habits, separated by commas. Start with an emoji if you like."
  read -rp "e.g.  💧 Water, 😴 Sleep before midnight, Stretching  (Enter = none): " ADD || true
fi
python3 Meta/scripts/build_templates.py --remove "$REMOVE" --add "$ADD"
echo "   templates rebuilt: Meta/Templates/Daily.md and Weekly.md (new notes use them; existing notes are not changed)"
echo "   Change habits later with: bash install.sh --habits"
[ "$ONLY_HABITS" = 1 ] && exit 0

# ---------- Obsidian Tasks plugin ----------
say "Obsidian Tasks plugin"
P=".obsidian/plugins/obsidian-tasks-plugin"; mkdir -p "$P"
if [ -s "$P/main.js" ] && [ -s "$P/manifest.json" ]; then
  echo "   already in the vault"
else
  for f in main.js manifest.json styles.css; do
    curl -fsSL --max-time 60 -o "$P/$f" "https://github.com/obsidian-tasks-group/obsidian-tasks/releases/latest/download/$f" \
      && echo "   downloaded $f" || warn "could not download $f (install Tasks from Obsidian's Community plugins instead)"
  done
fi

# ---------- Google Calendar ----------
say "Google Calendar (secret iCal link)"
CUR=""; [ -s Meta/.ics_url ] && CUR="$(tr -d '[:space:]' < Meta/.ics_url)"
URL="${CALENDAR_URL:-}"
if [ "$ASK" = 1 ]; then
  echo "On a computer: Google Calendar > Settings > your calendar > Integrate calendar >"
  echo "copy 'Secret address in iCal format'. Treat it like a password: it stays on this machine only."
  for attempt in 1 2; do
    if [ -n "$CUR" ]; then
      echo "A link is already saved (ends ...${CUR: -6})."
      read -rp "Paste your secret iCal link (Enter = keep the saved one): " URL || true
    else
      read -rp "Paste your secret iCal link (Enter = skip for now): " URL || true
    fi
    URL="$(printf '%s' "$URL" | tr -d "[:space:]\"'")"
    case "$URL" in
      "" | https://*) break ;;
      *) warn "That does not look like a link (it should start with https://). Try again."; URL="" ;;
    esac
  done
fi
if [ -n "$URL" ]; then printf '%s\n' "$URL" > Meta/.ics_url; chmod 600 Meta/.ics_url; CUR="$URL"; echo "   saved Meta/.ics_url"; fi

MINE="${MY_EVENTS:-}"
if [ "$ASK" = 1 ] && [ -n "$CUR" ]; then
  echo "Which calendar events are yours? Only events whose title contains this text are used;"
  echo "all other time counts as free. Current: $(cat Meta/my_events.txt 2>/dev/null || echo all)"
  read -rp "New text (Enter = keep, 'all' = every event): " MINE || true
fi
[ -n "$MINE" ] && printf '%s\n' "$MINE" > Meta/my_events.txt

if [ -n "$CUR" ]; then
  case "$CUR" in
    https://*)
      code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$CUR" || true)"
      [ "$code" = "200" ] || warn "Google answered HTTP ${code:-none} for that link. 404 = wrong or reset link, 403 = blocked by your account admin." ;;
  esac
  [ -x Meta/.venv/bin/python ] || python3 -m venv Meta/.venv
  Meta/.venv/bin/pip install -q --upgrade pip icalendar recurring-ical-events || warn "could not install the calendar libraries (offline?)"
else
  warn "No calendar link yet: the schedule will show planner blocks only. Run this script again to add it."
fi

# ---------- launchers ----------
say "Launchers: qnotes and qday"
mkdir -p "$HOME/.local/bin"
TMP="$(mktemp)"
cat > "$TMP" <<'EOS'
#!/usr/bin/env bash
# qnotes: check the local model server and auth key, then start Claude Code inside the vault.
VAULT="@VAULT@"
PORT="${LLAMA_PORT:-@PORT@}"
KEY_FILE="$VAULT/Meta/.llama_key"
cd "$VAULT" || exit 1
if ! curl -fs --max-time 3 "http://127.0.0.1:$PORT/health" >/dev/null; then
  echo "llama-server is not answering on port $PORT. Start it first." >&2; exit 1
fi
# Values you already exported win over the saved key file and defaults.
: "${ANTHROPIC_BASE_URL:=http://127.0.0.1:$PORT}"
if [ -z "${ANTHROPIC_AUTH_TOKEN:-}" ] && [ -s "$KEY_FILE" ]; then
  ANTHROPIC_AUTH_TOKEN="$(tr -d '[:space:]' < "$KEY_FILE")"
fi
: "${ANTHROPIC_AUTH_TOKEN:=local}"
unset ANTHROPIC_API_KEY

# Preflight auth check against /v1/models (zero token cost).
check_auth() {
  curl -s -o /dev/null -w '%{http_code}' --max-time 3 \
    -H "Authorization: Bearer $ANTHROPIC_AUTH_TOKEN" \
    "$ANTHROPIC_BASE_URL/v1/models" || echo "000"
}
code="$(check_auth)"
if [ "$code" = "401" ]; then
  if [ -t 0 ]; then
    echo "llama-server on $ANTHROPIC_BASE_URL rejected the API key (401 Invalid API Key)." >&2
    read -rsp "Enter your llama-server API key (saved to Meta/.llama_key): " NEW_KEY
    echo >&2
    NEW_KEY="$(printf '%s' "$NEW_KEY" | tr -d '[:space:]')"
    if [ -z "$NEW_KEY" ]; then
      echo "No key entered. Aborting." >&2; exit 1
    fi
    ANTHROPIC_AUTH_TOKEN="$NEW_KEY"
    code="$(check_auth)"
    if [ "$code" = "401" ]; then
      echo "That key was also rejected (401). Not saving it." >&2; exit 1
    fi
    printf '%s\n' "$NEW_KEY" > "$KEY_FILE"
    chmod 600 "$KEY_FILE"
    echo "Saved working key to Meta/.llama_key (HTTP $code)." >&2
  else
    echo "llama-server on $ANTHROPIC_BASE_URL rejected ANTHROPIC_AUTH_TOKEN (401 Invalid API Key)." >&2
    echo "Export ANTHROPIC_AUTH_TOKEN or save it to $KEY_FILE." >&2
    exit 1
  fi
fi

: "${ANTHROPIC_MODEL:=qwen3.5-9b}"
: "${ANTHROPIC_SMALL_FAST_MODEL:=$ANTHROPIC_MODEL}"
: "${ANTHROPIC_DEFAULT_HAIKU_MODEL:=$ANTHROPIC_MODEL}"
export ANTHROPIC_BASE_URL ANTHROPIC_AUTH_TOKEN ANTHROPIC_MODEL ANTHROPIC_SMALL_FAST_MODEL ANTHROPIC_DEFAULT_HAIKU_MODEL
export CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 DISABLE_TELEMETRY=1 DISABLE_AUTOUPDATER=1
exec claude "$@"
EOS
sed -i "s|@VAULT@|$VAULT|; s|@PORT@|$PORT|" "$TMP"
cat "$TMP" > "$HOME/.local/bin/qnotes"; chmod +x "$HOME/.local/bin/qnotes"
cat > "$TMP" <<'EOS'
#!/usr/bin/env bash
# qday [date|tomorrow]: sync the calendar and refresh a day's note (calendar events appear in its Schedule)
exec python3 "@VAULT@/Meta/scripts/gcal_prep.py" "$@"
EOS
sed -i "s|@VAULT@|$VAULT|" "$TMP"
cat "$TMP" > "$HOME/.local/bin/qday"; chmod +x "$HOME/.local/bin/qday"; rm -f "$TMP"
echo "   ~/.local/bin/qnotes   ~/.local/bin/qday"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) warn "Add ~/.local/bin to your PATH to use them";; esac
command -v claude >/dev/null || warn "Claude Code ('claude') is not on PATH yet."

# ---------- first notes ----------
say "Creating today's note (with your calendar) and this week's note"
python3 Meta/scripts/gcal_prep.py today | sed -n '1,4p'
python3 Meta/scripts/new_note.py week

cat <<EOM

Done.
  1. Obsidian: "Open folder as vault" -> $VAULT
     Settings > Community plugins > turn off Restricted mode, then make sure "Tasks" is enabled.
  2. Terminal:  qnotes      then  /muslim   /today   /tomorrow   /gcal-plan   /week   /tasks   /review
  3. Refresh a day's calendar without Claude:  qday   (or  qday tomorrow)
  4. Change habits any time:  bash install.sh --habits
EOM
