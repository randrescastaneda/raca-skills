# Size classes, providers and the R = 2 reviewer

The score in `routing.md` gives a **size class**: small, mid, large or
top. This file turns the class into a model for each **provider** (the
company behind the model: Claude or Codex), and says which version runs
and what `low`, `default` and `high` mean for it. It names models without
version numbers on purpose, so a new release needs no edit here.

## The map

| Class | Claude | Codex |
|---|---|---|
| small | haiku | luna |
| mid | sonnet | terra |
| large | opus | sol |
| top | fable | astra |

- **The Codex column is provisional.** Its order is a judgement, not a
  test. A `/raca-model-fit` test with both providers replaces it with
  tested results. Until then, treat a Codex choice from this map as
  untested and review it with that in mind.
- If a name here is gone from the live list, or a new name appears there,
  say so in the plan and suggest updating this map. Do not place a new
  name in a class on your own.
- Use the top class (Fable, Astra) only when a tested routing row or my
  model preferences say so, or after the large class failed for lack of
  knowledge. A specific owner choice in the plan also qualifies. Top-class models use the most of the usage limit; explain
  the need first.
- GitHub Copilot and other providers have no column here. Use them only
  as `preferences.md` says.

## Which version runs: the newest, unless I ask for another

A model name without a version (`opus`, `sol`) always means its newest
version. Find it each time you make a plan:

1. **Look it up live** (`platforms.md` says where for each agent). Never
   take a version from memory, from an example or from an old log: your
   own knowledge may be older than the latest release.
2. **Pick the highest version number under that name.** Compare the
   numbers part by part: 6.10 is newer than 6.9. Skip versions marked
   preview, hidden or retiring. Never compare numbers across names: Fable
   with a lower number than Opus is still the top class.
3. **Start that exact version, and show it in the plan.** A short name can
   point to an older version when the installed program is older than the
   release (`platforms.md`, "Claude Code").
4. **If the newest cannot be started or confirmed here,** use the newest
   that can, and flag it `older version: <reason>` or `version not
   confirmed`. Never do this in silence.

Use another version only when I name one, in my reply, my model
preferences or the project's rules. Then use exactly that one. If a newer
one exists, flag it `your version (newest: <id>)`, so an old choice does
not stay by accident. If my version is gone, ask.

## What the effort words mean

Each version has its own effort scale and its own default, and a new
release can change both. Read them from the same live list:
- `default`: the level the list gives as that version's default. Leave
  effort unset where the platform applies the default by itself.
- `high`: one level above that default. This skill's own picks go no
  higher.
- `low`: the level called `low`. If the default is already `low`, there is
  no lower rung, so `low` is the default.

If you cannot see the default, send nothing for `default` and the level
called `high` for `high`, and log `default unknown`.

## Choosing the provider (only when both can run)

This applies when the session can start helpers from both Claude and
Codex, as in T3 Code. With one provider, use its column and skip this.
My model preferences (`preferences.md`) come after these rules and can
replace their pick.

1. A tested routing row for this kind of work wins. If rows exist for both
   providers, choose between them with rule 2.
2. The worker comes from the provider that is **not** the coordinator.
   Your normal review in Step 5 is then a second provider's look at the
   work, at no extra cost. Models from different companies tend to make
   different mistakes, so one catches what the other misses.
3. If that provider is at its own usage limit, or cannot run the planned
   model, mark the affected parts in the plan and propose your own
   provider's model for the class, unless my preferences say otherwise.
   Write "same provider" in the plan and in the log note. This is about the AI's usage
   only. Never switch provider to get around an outside service's limit
   (ClickUp, GitHub): those limits are shared by every app on the account.
4. The class always comes from the score or the table. Never move to a
   costlier class to make the pairing work.

## The R = 2 reviewer

The fresh hidden-error reviewer (SKILL.md Step 5) is the large class at
its `high` level, from the provider that did **not** do the work: Opus
for Codex work, the Codex large class for Claude work. For Copilot,
identify the model maker. For Google or Microsoft work, prefer a fresh
eligible reviewer from a different maker according to owner preferences.
For OpenAI or Anthropic work apply the same pairing as above, regardless
of which service ran it. If you did the
part yourself, the reviewer comes from the other provider than yours.

Name the reviewer in the plan. `preferences.md` says when to suggest a
reviewer from a third company instead, and my preferences or reply may
choose one.

If that provider is unavailable and the plan and owner permit it, use a fresh large-class reviewer from
the same provider and write "same provider" in the log note. In Claude
Code alone this is the usual case: `opus` at `high`. Hold the part if no approved eligible reviewer can run.
