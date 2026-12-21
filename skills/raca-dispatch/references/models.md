# Size classes, providers and the R = 2 reviewer

The score in `routing.md` gives a **size class**: small, mid, large or
top. This file turns the class into a model for each **provider** (the
company behind the model: Claude or Codex), and says what `low`,
`default` and `high` mean for that model. Each model has its own effort
scale and its own default, so the same word can mean different settings.

## The map

Taken from T3 Code's live model list on 2026-12-18. Before dispatch,
compare it with what this session can run (`platforms.md`). If a model is
gone or its default changed, use the live value, say so in the plan, and
suggest updating this file.

| Class | Claude | low | default | high | Codex | low | default | high |
|---|---|---|---|---|---|---|---|---|
| small | haiku | low | medium | high | gpt-6-luna | low | medium | high |
| mid | sonnet | low | high | xhigh | gpt-6.1-terra | (none) | low | medium |
| large | opus | low | medium | high | gpt-6.2-sol | (none) | low | medium |
| top | fable | low | medium | high | gpt-6.3-astra | low | medium | high |

- `default` means: leave effort unset where the platform allows it. The
  value shown is what that setting was when this map was written.
- `high` means one level above the model's default on its own scale.
  This skill uses nothing above the `high` column.
- `(none)`: the default is already the lowest level, so `low` is the
  default.
- **The Codex column is provisional.** It is ordered by version number,
  not by a test. A `/raca-model-fit` test with both providers replaces it
  with tested results. Until then, treat a Codex choice from this map as
  untested and review it with that in mind.
- Use the top class (Fable, Astra) only when a tested routing row or my
  model preferences say so, or after the large class failed for lack of
  knowledge. Top-class models use the most of the usage limit; explain
  the need first.
- GitHub Copilot and other providers have no column here. Use them only
  as `preferences.md` says.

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
for Codex work, the Codex large class for Claude work. If you did the
part yourself, the reviewer comes from the other provider than yours.

Name the reviewer in the plan. `preferences.md` says when to suggest a
reviewer from a third company instead, and my preferences or reply may
choose one.

If that provider is unavailable, use a fresh large-class reviewer from
the same provider and write "same provider" in the log note. In Claude
Code alone this is the usual case: `opus` at `high`. Hold the part only
when no fresh large-class reviewer can run at all.
