# Report template

Read this before writing `report.md`. It has the label rules and the layout.

## The second check

Before labeling, check each change item yourself against `criteria.md` and
`version-0`:
- Is the problem the reviewer named real? Read the quoted passage in the
  original.
- Does the new text still say what the original meant?
- Does it respect every guardrail?

Mark the item **confirmed** if all three hold without doubt. Mark it
**judgment call** if a reasonable author could disagree.

## The four labels

| Label | Use when |
|---|---|
| **Strongly recommend** | Confirmed, fixes a major problem, meaning unchanged. |
| **Recommend** | Confirmed, fixes a minor problem, meaning unchanged. |
| **Your call** | Judgment call; or it changes tone or voice; or it trades one criterion against another; or it ping-ponged. |
| **Do not accept** | It changes meaning, a number or a claim without support; breaks a guardrail; or its evidence does not hold up. |

If a change mixes a good fix with a bad side effect, split it into two
items when you can. If you cannot, label it Your call and explain.

## Layout of report.md

```markdown
# Review report: <object name>

## Summary
- Object: <path of the original>
- Criteria: <path of criteria.md> (<number> criteria, effort <level>)
- Rounds: <n> (<model per round>). Stopped because <reason>.
- Changes: <a> Strongly recommend, <b> Recommend, <c> Your call,
  <d> Do not accept.
- Left for you: <number> problems marked "Needs author".
- Final version: <path of working copy>

## Look at these first
Changes to meaning, numbers or claims, whatever their label. One line each,
with the item number. Write "None" if there are none.

## All changes
| # | Where | What changed | Criterion | Round | Check | Label |
|---|---|---|---|---|---|---|

Then, for each item, in table order:

### <#>. <short title> — <Label>
- Before: "<shortest quote that shows the change>"
- After: "<same>"
- Why: <the problem, in one or two sentences, tied to the criterion>
- Check: <confirmed | judgment call>, and why if a judgment call.

## Left for you
Problems the reviewers could not fix without new facts. Where, what is
missing, and which criterion it affects.

## Restored during the rounds
Changes the coordinator undid between rounds, and why (guardrail broken,
lost text, ping-pong).

## Notes on the process
Anything that limits trust in the result: rounds not independent, a model
unavailable, a converted file format, the round cap reached before the
finish line.
```

Keep quotes short: the changed sentence, not the paragraph. Order items by
label (Strongly recommend first), then by position in the object.
