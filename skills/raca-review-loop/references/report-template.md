# Report template

Read this before writing `report.md`. It has the label rules and the layout.

## The second check

Before labeling, check each change item yourself against `criteria.md` and
`version-0/`:
- Is the problem the reviewer named real? Read the quoted passage in the
  original. For a problem introduced during review, check the earlier
  round’s copy and judge the final change against the original.
- Does the new text still say what the original meant?
- Does it respect every guardrail?

Mark the item **confirmed** if all three hold without doubt. Mark it
**judgment call** if a reasonable author could disagree. Mark it
**failed** if any of the three clearly does not hold.

## The four labels

| Label | Use when |
|---|---|
| **Strongly recommend** | Confirmed, fixes a major problem, meaning unchanged. |
| **Recommend** | Confirmed, fixes a minor problem, meaning unchanged. |
| **Your call** | Judgment call; or it changes tone or voice; or it trades one criterion against another; or it ping-ponged. |
| **Do not accept** | Failed, always, even if another label also fits. This includes a change to meaning, a number or a claim without support, a broken guardrail, or evidence that does not hold up. |

If a change mixes a good fix with a bad side effect, split it into two
items when you can. If you cannot, label it Do not accept if any check failed, otherwise
Your call. Explain why.

## Layout of report.md

```markdown
# Review report: <object name>

## Summary
- Set: <one file: its path | n files (k edit, m context), see set.md>
- Criteria: <path of criteria.md> (<number> criteria, effort <level>)
- Rounds: <n> (<model per round>). Stopped because <reason>.
- Changes: <a> Strongly recommend, <b> Recommend, <c> Your call,
  <d> Do not accept.
- Per file: <path>: <number of changes>; one line per edit file.
- Left for you: <number> problems marked "Needs author" (at light effort,
  plus <number> minor problems not fixed).
- Final version: <path of working/>

## Look at these first
Changes to meaning, numbers or claims, whatever their label. One line each,
with the item number. Write "None" if there are none.

## All changes
| # | File | Where | What changed | Criterion | Round | Check | Label |
|---|---|---|---|---|---|---|---|

Then the details, grouped: first "### Whole set" for items that span
files (moves, consistency fixes), then one "### <file path>" heading per
edit file, in set.md order. Under each heading, items in table order:

#### <#>. <short title> — <Label>
- Before: "<shortest quote that shows the change>"
- After: "<same>"
- Why: <the problem, in one or two sentences, tied to the criterion>
- Check: <confirmed | judgment call | failed>, and why if not confirmed.

## Left for you
Every problem marked "Needs author", such as one the reviewers could not fix
without new facts or without touching a context file. File, where, what is
missing, and which criterion it affects. List every `[NEEDS AUTHOR ...]`
note too, with its file and place. At light effort, also list here, once
each, the minor problems the reviewers named but did not fix.

## Restored during the rounds
Changes the coordinator undid between rounds, and why (guardrail broken,
lost text, ping-pong, a context file changed, a file added or removed).

## Notes on the process
Anything that limits trust in the result: rounds not independent, a model
unavailable, a reviewer that failed (and the model that replaced it), files
or parts a reviewer did not read, a converted file format, the round cap
reached before the finish line, files left out of the set.
```

Keep quotes short: the changed sentence, not the paragraph. Number items
by label (Strongly recommend first), then by file in set.md order, then by
position in the file. For a set of one file, leave out the File column, the
Per file line and the per-file headings.
