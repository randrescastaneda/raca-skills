# raca-skills

My own agent skills, written for my work and my ideas. This repo is
**private** for now. If the set becomes solid, it may become public.

## Rules

- Every skill folder starts with `raca-`. The folder name and the `name:`
  line in its `SKILL.md` must match.
- One skill, one folder: `skills/raca-<name>/SKILL.md`.
- This repo is the only master copy. Agent folders hold links to it.

## Skills

| Skill | What it does |
|---|---|
| `raca-explain` | Explains the last step in plain words, asks what was unclear, and learns style rules from the answers. |
| `raca-code-story` | Reads code in any language and explains it as a story, line by line (what and why, with cross-references). Prints in the console, or adds the same explanations as comments. |
| `raca-new-skill` | Creates or changes a raca- skill in this repo: sets the name and place, uses the agent's own skill creator, then checks and installs it. |

## Install

```bash
./install.sh --dry-run   # see what will happen
./install.sh             # link the skills into every agent
```

This links each skill into:

| Agent | Folder |
|---|---|
| Claude Code | `~/.claude/skills` |
| Codex | `~/.agents/skills` |
| Kilo Code | `~/.kilo/skills` |
| Posit Assistant | `~/.posit/assistant/skills` |
| GitHub Copilot | reads `~/.claude/skills` and `~/.agents/skills` |

After `git pull`, every agent has the new version at once.

## Check

```bash
./check.sh   # tests the naming and structure rules in AGENTS.md
```

## Before going public

- Add a LICENSE.
- Read every skill for personal paths or private details.
