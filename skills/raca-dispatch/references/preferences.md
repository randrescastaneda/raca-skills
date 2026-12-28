# The plan, my replies and my model preferences

The plan lets me see which model will do each part, and why, before
anything starts. I can then change it. My standing choices live in my
own instructions, so I do not repeat them in every task.

## My model preferences

Look for a section titled "Model preferences" in my instructions: the
global file my agents load in every project, and the project's AGENTS.md
or CLAUDE.md. Where both have one, the project section wins on the points
where they differ. If neither exists, use the skill as it is.

A preference may set:
- whether you wait for my OK (the default is to wait);
- models never to start as a worker, such as the coordinator's own model;
- a substitute for a class and effort, such as "large at default →
  claude:sonnet at xhigh";
- which provider or model to prefer for a kind of work;
- an exact version to use instead of the newest (`models.md`, "Which
  version runs"); a model name without a version means the newest;
- who the fresh reviewer for R = 2 is, or when to suggest another one;
- what to do when a provider cannot run.

Effort words in my preferences and replies are the levels sent to the
model, not the skill's rungs. A new version can have another default, so
the same word may be a step up on one version and the default on the next.

## Which choice wins

The first match wins:
1. My reply to this plan (this task only).
2. Project preferences.
3. Global preferences.
4. A tested row in the routing table.
5. The score and the map in `models.md`.

When a higher level replaces the pick a lower level would make, show both
in the plan: what you will use, and what the skill alone would use. That
shows me the trade-off.

## What preferences and replies cannot change

These rules protect the work. If a preference or reply would break one,
say so in the plan and keep the rule:
- An R = 2 part keeps its fresh reviewer. I may choose who it is.
- Calls to outside services stay with you (`SKILL.md`, Step 2).
- Every helper gets a named model and effort (`platforms.md`).
- If a chosen model cannot run, say so in the plan and ask. Never switch
  in silence, and never use an outside program to get around it.

A preference that names a top-class model counts as my reason to use it.
Still say it in the "Why" column.

## When the original model is still advised

A substitute is often as good as the original, but not always. When a
preference or my reply replaces a model, check whether the original is
still the better choice for this part. The original is the class's model
from the coordinator's own provider: for an Opus coordinator, Opus for
the large class. Mark the row `<original> advised` with the reason when
one of these holds:
- **D = 2 after the brief.** The part still needs design choices or
  trade-offs. That is thinking and planning work, not execution. Usually
  the best answer is that you settle those choices in the brief first,
  or do the part yourself.
- **K = 2 and C = 2.** The part needs unfamiliar or subtle knowledge, and
  only careful reading can tell whether the result is right.
- **Evidence.** A tested routing row, or two failed lines in the log,
  show the substitute falls short on this kind of work.

Otherwise leave the flag empty: the substitute is fine. If the original
is advised but my preferences forbid starting it, offer "you" (you do
the part yourself, with no new helper) as a choice in that row.

## The fresh reviewer (R = 2)

Name the reviewer in the plan and say why in a few words. The default is
in `models.md`. Suggest a reviewer from a third company (for example a
Gemini model through GitHub Copilot) when the main risk sits in choices
you made in the brief: the method, the design, what counts as right. A
fresh reviewer from your own company may share your blind spots there.
Use the model my preferences name; if they name none, propose one and
say it is your guess. Mark it untested until `raca-model-fit` has tested
it. I decide.

## My replies to the plan

For coordinated work the project's decision procedure wins. A row
edit is a proposed revision there. Never use a short reply to bypass
a required decision, launch cap or review. For standalone dispatch:
- `go`: start as shown.
- `<part>: <model> [effort]`: change one row, such as `tests: astra high`.
  Add a version (`tests: opus <version>`) to use one that is not the
  newest, for this task only.
- `<part>: you`: you do that part yourself.
- `<part> reviewer: <model>`: change only the fresh reviewer.
- `no <model>`: replace it everywhere. Ask with what, unless my
  preferences say.
- `don't wait`: start without asking for the rest of this task.

Apply the changes and show only the changed rows. Then start, unless a
change raised a warning the plan did not already show: it removes a
required review, exceeds the approved calls or cost, uses a model outside the map in `models.md` (such as a
Copilot model), goes below the scored class, or goes to the top class.
In that case say why and wait for `go` again.

## Learning from my changes

Log each change I make in the `note` column as `owner: <old> → <new>`.
If the same change is already in the log, or I make it to two parts of
one plan, offer in the report to add it to my model preferences. Write
it only on my OK, in the file I name.

## Other providers, such as GitHub Copilot

T3 Code can also start helpers from GitHub Copilot, which offers models
from several companies. `models.md` has no column for them, so the skill
has no tested default for them. When preferences allow Copilot, propose
a named candidate for a suitable role (roles.md). A plan may also suggest
one as a third-company reviewer. Start only with approval covering that
exact model and role, including any explicit standing permission. Mark it untested until
`raca-model-fit` has tested it. Name the exact model, in its newest
version unless I name another; never use a provider's automatic choice
(`auto`). For a second look at the work,
what counts is the company that made the model, not the service that
runs it.
