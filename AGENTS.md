# raca-skills: rules for agents

This repo holds one person's own agent skills. This file is the one
place where the rules live. Claude Code reads it through `CLAUDE.md`.

## Rules

1. Every skill lives in `skills/raca-<name>/SKILL.md` and starts with `raca-`.
   The folder name and the `name:` in `SKILL.md` must be identical.
2. Skills are written in English.
3. The `description:` says what the skill does, when to use it, and when not
   to. Maximum 60 words. It decides when agents trigger the skill.
4. A skill meant to run only when the owner types its name gets
   `disable-model-invocation: true` (Claude Code) and `agents/openai.yaml`
   with `allow_implicit_invocation: false` under `policy:` (Codex). Every
   example prompt in its public guide starts with `/raca-<name>`.
5. Keep `SKILL.md` short (200 lines or fewer). Put long material in a
   `references/` folder next to it.
6. No secrets, passwords, personal paths, work email or private project
   details in any skill or other tracked file. The repo is public.
7. Add each new skill to the table in `README.md`.
8. Never copy skills into agent folders. `./install.sh` links them.
9. The repo is public: anyone can read every pushed file, commit message
   and release, old versions included. Do not change its visibility, and do
   not push to any other remote. Commits use the GitHub private email
   already set in this repo's git config. Do not change it.
10. No model version numbers in any skill. Write the name alone (`opus`,
    `sol`) and let the agent look up the newest version when it runs, as
    raca-dispatch's `references/models.md` says. The same goes for a
    model's default effort, which changes between versions.

## Checking

Run `./check.sh` after any change to `skills/` or `README.md`. It tests
rules 1, 3, 4, 5, 6, 7 and 10 (version numbers only), and builds the skill
catalog from each skill's public guide. Fix every FAIL before you commit.

## Shipping

Ship route: main. The version lives only in git tags and GitHub releases.

## Creating or changing a skill

Use the `raca-new-skill` skill. It sets the location and the name, hands the
writing to the agent's own skill creator, then runs `./check.sh` and
`./install.sh`.

## Adding a rule

Add a rule only after something goes wrong. If the rule can be tested by a
script, add the test to `check.sh` as well.
