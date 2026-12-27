#!/bin/bash
# Blocks git commands an agent should not run casually.
#
# Override: start a message with the word git-ok. Commit and push are then allowed
# in that session for 10 minutes. Destructive commands stay blocked regardless.
#
# Runs for two events: PreToolUse (Bash) checks the command, UserPromptSubmit
# looks for the override word in what the user typed.

INPUT=$(cat)
EVENT=$(echo "$INPUT" | jq -r '.hook_event_name // "PreToolUse"')
SESSION=$(echo "$INPUT" | jq -r '.session_id // "none"' | tr -cd 'A-Za-z0-9_-')
TOKEN_DIR="$HOME/.claude/hooks/.git-ok"
TOKEN="$TOKEN_DIR/${SESSION:-none}"
MINUTES=10

if [ "$EVENT" = "UserPromptSubmit" ]; then
  # The word must open the message. Another agent's words reach a session as a
  # prompt too, but always behind a header the harness or the listener writes,
  # so text a peer sends can never start with it.
  PROMPT=$(echo "$INPUT" | jq -r '.prompt // ""')

  # The app can put notes of its own in front of what the user typed, each a
  # <system-reminder> block with its tags on lines of their own. Skip those and
  # read the word from what follows. A reminder tag anywhere after them means
  # the prompt is not the shape the app writes - a note whose own text closed
  # the block early, or a pasted one - and the override stays off. So does a
  # block that never closes.
  if printf '%s\n' "$PROMPT" | head -n 1 | grep -qE '^<system-reminder>[[:space:]]*$'; then
    PROMPT=$(printf '%s\n' "$PROMPT" | awk '
      state == 0 && /^[[:space:]]*$/ { next }
      state == 0 && /^<system-reminder>[[:space:]]*$/ { state = 1; next }
      state == 1 { if ($0 ~ /^<\/system-reminder>[[:space:]]*$/) state = 0; next }
      { state = 2; print }
    ')
    if printf '%s' "$PROMPT" | grep -qF 'system-reminder>'; then PROMPT=""; fi
  fi

  LINE=$(printf '%s\n' "$PROMPT" | head -n 1)

  # A message the user sends from a project thread does not arrive bare: the
  # server wraps it in a <wake> envelope and marks who wrote it. Read the word
  # from that message instead, but only where nothing a third party wrote can
  # stand: the envelope must open the prompt, and the message must be the first
  # thing inside it, marked as the triggering one, from a person, the principal.
  # Anything else in an envelope leaves the override off.
  if printf '%s\n' "$LINE" | grep -qE '^<wake reason="mention"[ >]'; then
    LINE=$(printf '%s\n' "$PROMPT" | tail -n +2 | grep -vE '^[[:space:]]*<(project|thread)( [^<>]*)?>[[:space:]]*$' | head -n 1)
    TAG=$(printf '%s\n' "$LINE" | grep -oE '^[[:space:]]*<message [^<>]*>')
    if [ -n "$TAG" ] && printf '%s' "$TAG" | grep -qF ' trigger="true"' \
       && printf '%s' "$TAG" | grep -qF ' from="human"' && printf '%s' "$TAG" | grep -qF ' trust="principal"'; then
      LINE=${LINE#"$TAG"}
    else
      LINE=""
    fi
  fi

  if printf '%s\n' "$LINE" | grep -qiE '^[[:space:]]*git-ok($|[^A-Za-z0-9_-])'; then
    mkdir -p "$TOKEN_DIR" && touch "$TOKEN"
    echo "Git override is on: commit and push are allowed in this session for $MINUTES minutes."
  fi
  exit 0
fi

COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command')

block() {
  echo "BLOCKED: matches dangerous pattern '$1'. The user has prevented you from doing this." >&2
  exit 2
}

# The override belongs to the user: no command may create or touch it.
if echo "$COMMAND" | grep -qF -- ".git-ok"; then block ".git-ok"; fi

# Refused outright, override or not.
DENY_PATTERNS=(
  "git reset --hard"
  "git clean -f"
  "git branch -D"
  "git checkout \."
  "git restore \."
  "push --force"
  "push -f"
  "reset --hard"
)

# Refused unless the user turned the override on in this session.
OVERRIDE_PATTERNS=(
  "git commit"
  "git push"
)

for pattern in "${DENY_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -qE -- "$pattern"; then block "$pattern"; fi
done

for pattern in "${OVERRIDE_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -qE -- "$pattern"; then
    if [ -n "$(find "$TOKEN" -mmin "-$MINUTES" 2>/dev/null)" ]; then exit 0; fi
    echo "BLOCKED: matches dangerous pattern '$pattern'. The user has prevented you from doing this. They can allow it for $MINUTES minutes by starting a message with the word git-ok; do not ask for that unless they asked for this command." >&2
    exit 2
  fi
done

exit 0
