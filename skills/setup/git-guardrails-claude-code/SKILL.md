---
name: git-guardrails-claude-code
description: Set up Claude Code hooks that block git commands an agent should not run on its own - commit and push unless the user switches them on for a few minutes, and reset --hard, clean, branch -D, checkout . and force push always. Use when the user wants to stop an agent committing or pushing unasked, prevent destructive git operations, add git safety hooks, or let an agent commit now and then without taking the guardrail out. Triggers - "block git push", "stop the agent committing", "git safety hook", "git-ok", "the git hook keeps blocking me".
license: MIT
metadata:
  author: bpappin
  version: "1.2"
  derived-from: https://github.com/mattpocock/skills (MIT, (c) 2026 Matt Pocock) - modified
---

# Setup Git Guardrails

Sets up one script on two hooks. On `PreToolUse` it reads every Bash command before it runs and refuses the git commands below. On `UserPromptSubmit` it looks for the override word at the start of what the user typed.

## What gets blocked

Always, override or not:

- `git reset --hard`
- `git clean -f` / `git clean -fd`
- `git branch -D`
- `git checkout .` / `git restore .`
- `git push --force` / `git push -f`

Unless the user has switched the override on:

- `git commit`
- `git push`

The match is on the text of the whole command, so a command that only mentions one of these - inside a `grep` pattern, an `echo`, a commit message - is refused as well. When a command is blocked, the agent is told the user has prevented it.

## The override

The user starts a message with the word `git-ok` - alone, or as in `git-ok commit this`. Commit and push are then allowed in that session for 10 minutes. Everything in the first list stays blocked.

- **Only the user can switch it on.** The word counts at the start of a message the user typed. Notes the app itself puts in front of that message - `<system-reminder>` blocks - are skipped, and a word inside one does nothing. The same word in a file, in a command's output or in another agent's message does nothing either.
- **It is per session.** The marker is an empty file named for the session, under `~/.claude/hooks/.git-ok/`. It is outside the repository, so there is nothing to ignore or commit.
- **An agent cannot create it.** Any command that mentions the marker directory is refused.
- **It removes the block and nothing else.** With the override on, commit and push only what the user asked for in that message. Do not ask the user to type the word; say what was blocked and let them decide.

The length of the window is `MINUTES` in the script.

## Steps

### 1. Ask scope

Ask the user: install for **this project only** (`.claude/settings.json`) or **all projects** (`~/.claude/settings.json`)?

### 2. Copy the hook script

The bundled script is at: [block-dangerous-git.sh](scripts/block-dangerous-git.sh)

Copy it to the target location based on scope:

- **Project**: `.claude/hooks/block-dangerous-git.sh`
- **Global**: `~/.claude/hooks/block-dangerous-git.sh`

Make it executable with `chmod +x`. It needs `jq` on the `PATH`; without it the script cannot read the command and lets everything through.

### 3. Add both hooks to settings

Add to the appropriate settings file:

**Project** (`.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ]
  }
}
```

**Global** (`~/.claude/settings.json`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ],
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/hooks/block-dangerous-git.sh"
          }
        ]
      }
    ]
  }
}
```

If the settings file already exists, merge the hooks into the existing `hooks.PreToolUse` and `hooks.UserPromptSubmit` arrays - don't overwrite other settings.

Without the `UserPromptSubmit` entry nothing ever switches the override on, and commit and push are simply blocked.

### 4. Check for a second copy

Every wired copy checks every command, so a command runs only if all of them allow it. An older copy of this hook with no override - in the project when the new one is global, or the other way round - goes on refusing after the user has typed the word. Look in both `.claude/settings.json` and `~/.claude/settings.json`, and replace any older script with this one.

Copies at both scopes share the marker, so the override switched on by one is honoured by the other. Wiring `UserPromptSubmit` at one scope is then enough; at both, the confirmation line is printed twice and nothing else changes.

### 5. Ask about customization

Ask if the user wants to add or remove any patterns. `DENY_PATTERNS` is refused always, `OVERRIDE_PATTERNS` is refused until the override is on. Edit the copied script accordingly.

### 6. Verify

Run a quick test:

```bash
echo '{"tool_input":{"command":"git push origin main"}}' | <path-to-script>
```

Should exit with code 2 and print a BLOCKED message to stderr.
