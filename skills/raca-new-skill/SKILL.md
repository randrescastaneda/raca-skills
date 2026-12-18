---
name: raca-new-skill
description: Create or change a skill in the private raca-skills repo, with the raca- prefix and the repo's rules. Use when I say "let's create a new skill" or ask to add or edit a raca- skill. Not for skills in other projects.
---

# Create or change a raca- skill

I am an economist, not a software engineer. Use simple words, explain
technical terms, and say why before each step.

The rules for every skill live in `AGENTS.md` at the root of the raca-skills
repo. This skill only runs the routine. It does not repeat the rules.

## Step 1: Find the repo

This skill folder is a link into the repo. Find the repo root with
`cd -P <this skill folder>/../.. && pwd`. The root has `AGENTS.md`,
`check.sh` and `install.sh`. Do not type a fixed path. If you cannot find
the root, stop and tell me.

Read `AGENTS.md` and `README.md` in the repo before anything else.

## Step 2: Agree on the idea

Before writing, agree with me on:
1. What the skill should do, in one sentence.
2. When it should run: when I type its name only, or also when I describe
   the task in words.
3. The name: `raca-` plus a short name. Check the repo has no skill with
   that name or a very close one. If one is close, ask whether to change
   that skill instead.

Ask no more than two questions at a time.

## Step 3: Write it with the agent's own skill creator

Use the skill creator of the agent you are running in. It knows the best
way to write a skill; this repo only decides where it goes.

- Claude Code: use the `anthropic-skills:skill-creator` skill.
- Codex: use its built-in `skill-creator` skill.
- Any other agent, or if the creator is not available: write the skill
  yourself and follow `AGENTS.md`.

Give the creator these limits. They win over its own defaults:
- Create the skill only at `<repo>/skills/raca-<name>/`. Never write into
  an agent's skills folder.
- The folder name and `name:` are exactly the name I approved.
- Keep it light. Skip evaluation runs, benchmarks and description tuning
  unless I ask for them. A small skill needs a draft and one example run.
- Create only `SKILL.md`, plus `references/` files if really needed, and
  `agents/openai.yaml` for a skill that runs only when typed (rule 4 in
  `AGENTS.md`). Do not make a packaged `.skill` file.
- If the skill reads from or writes to an outside service (an MCP server,
  web API, task tracker, GitHub or a website), follow
  `references/outside-services.md` from this skill. Its limits are often
  shared by every app on the account, so one wasteful skill can block the
  others.

## Step 4: Finish

1. Add a row to the skills table in `README.md`, or update the existing row.
2. Write or update `references/public-guide.json`, as the README section
   "Public skill catalog" says. Compare it with the skill, then run
   `python3 site/build.py --review raca-<name>`.
3. Run `./check.sh` in the repo. It also builds the catalog. Fix every FAIL.
4. Run `./install.sh` so every agent sees the skill.
5. Tell me in plain words what was created, and how to try it.
6. Do not commit or push until I say so. When I do, suggest a short
   commit message.

## Changing an existing skill

Follow the same steps. In Step 2, confirm the existing name and trigger
instead of looking for a new name. Say what is wrong. In Step 3, improve
the skill in place with the creator or the fallback above. Keep its name.
