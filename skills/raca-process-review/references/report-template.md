# Scorecard and report

## Scorecard

Count the same way every time, so that reviews can be compared. Count only
files in the reviewed commit (project files for a review without git). Leave out lock files and the folders
`renv/`, `node_modules/`, `.venv/`, `dist/`, `_site/` and `.quarto/`. If you
leave out anything else (data, for example), record it in `scorecard.md`.
In Step 6 only, save it in the **Scorecard leaves out** line of
`PROCESS-REVIEW.md`. Leave out the same next time.

| Measure | How to count |
|---|---|
| Files | tracked files |
| Lines | lines in tracked text files (`grep -Ic ''` skips binary files) |
| Agent instructions | lines in agent instruction files read every session (`AGENTS.md`, `CLAUDE.md` and the like, plus files they include) |
| Checks | hooks + CI jobs + check, lint and test scripts + review steps that agent instructions require |
| Plan files | distinct files containing a project roadmap, task list, progress log or handoff plan |

Count each path once, including old plans and planning sections inside
other files such as a README. A passing mention, review history, reminder
or list of past decisions alone does not qualify. List the paths and the
qualifying section for each in `scorecard.md`. If the earlier method is
unknown or differs, flag the totals as potentially incomparable. Do not
infer a change in workload from that difference.

## Recommendation

Only items that pass all six tests reach the report.
- **Do it:** the checker confirmed it, the risk is low or medium, and
  no choice is left for the owner alone.
- **Your call:** the checker is doubtful, the risk is high, or it depends on
  a choice only the owner can make (the roadmap, taste, other people).

## Report layout

```markdown
# Process review: <project>, <YYYY-MM-DD>

Focus: <the area and instructions I gave, or "whole project">

## In short
<Three to five sentences: is the project getting more complex, where most
of the extra weight sits, and the three changes that save the most.>

## Scorecard
| Measure | Last review (<date>) | Now | After all Do it items (estimate) |
|---|---|---|---|

Track record of the last review: <N proposed, N applied, N undone since>.

## Items
<Ranked: items that cost something every session or every change first,
then by saving.>

### 1. <Remove | Merge | Simplify>: <short name> (**<Do it | Your call>**)
- Where:
- Why it is extra:
- Evidence: <the reviewer's, then the checker's>
- Saving:
- Risk if wrong:
- Checker: <confirmed | doubtful, and why>
- Six tests: all pass
- Changes with it: <other files that must change too>

## Considered and dropped
<One line each, numbered D1, D2 and so on, so the owner can bring one back:
the item, and the test it failed or why the checker proved it wrong. This
shows the bar was applied.>

## Signs to watch
<History signs with no concrete proposal: hot spots, fixes on fixes, the
process share of commits. With a focus, also heavy parts outside it.>

## Questions for you
<From the reviewers, each with the item numbers it affects.>

## Not checked
<Lenses that failed, folders not read, anything a reviewer skipped.>
```

When no item passes, keep the focus, scorecard, track record,
"Considered and dropped" list and any questions about past decisions.
Say "Nothing worth changing" for a complete review. Otherwise say what
could not be checked under "Not checked".
