# Scorecard and report

## Scorecard

Count the same way every time, so that reviews can be compared. Count only
files git tracks (`git ls-files`). Leave out lock files and the folders
`renv/`, `node_modules/`, `.venv/`, `dist/`, `_site/` and `.quarto/`. If you
leave out anything else (data, for example), write it in the **Scorecard
leaves out** line of `PROCESS-REVIEW.md` and leave out the same next time.

| Measure | How to count |
|---|---|
| Files | tracked files |
| Lines | lines in tracked text files (`grep -Ic ''` skips binary files) |
| Agent instructions | lines in agent instruction files read every session (`AGENTS.md`, `CLAUDE.md` and the like, plus files they include) |
| Checks | hooks + CI jobs + check, lint and test scripts + review steps that agent instructions require |
| Plan files | roadmaps, todo lists, progress logs, handoff notes |

## Recommendation

Only items that pass all six tests reach the report.
- **Do it:** the checker confirmed it, and the risk is low or medium.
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

When no item passes, the report is only the scorecard, the track record,
"Nothing worth changing", and the "Considered and dropped" list.
