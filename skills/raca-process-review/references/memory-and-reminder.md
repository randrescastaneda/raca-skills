# Memory file and reminder

## PROCESS-REVIEW.md

This file is the memory between reviews. It sits at the project root and is
committed, so the counts and decisions travel with the project. Keep it
short: it is part of the project too.

```markdown
# Process review

Last review: 2026-12-15, commit 2583a00
Due after: 25 commits, 3000 changed lines or 30 days
Scorecard leaves out: data/

## Kept
- `check.sh` secret scan: guards against a rare but costly leak. (2026-12-15)
- Kind: wording changes to the README. Declined twice. (2026-12-15)

## History
| Date | Scope | Files | Lines | Agent instructions | Checks | Plan files | Proposed | Applied | Undone later |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-15 | whole | 41 | 3210 | 180 | 6 | 3 | 9 | 7 | 0 |
```

How to update it in Step 6:
- **Last review:** today's date and the commit just before the one that
  updates this file (on the review branch, the last applied item). Keep the
  first two lines in exactly this form, with numbers written without
  commas: the reminder script reads them. After a focused review, leave
  this line as it was, so the next full review is not postponed; write it
  only if the file is new.
- **Due after:** keep my limits. On a first review, write the defaults
  above.
- **Kept:** one line per item I declined: what, why, and the date. When I
  decline the same kind of item in two reviews, add the kind itself, so it
  is not proposed again.
- **History:** one new row per review, with the scorecard after applying.
  **Scope** is "whole" or the focus area in a few words.
  **Proposed** and **Applied** count this review's items. **Undone later**
  goes in the previous row, once Step 3 of the next review has checked it.

These columns are the skill's own test over time. If I apply less than half
of what is proposed, or anything applied is undone later, the bar is too
low: say so in the report, and be stricter with the six tests.

If I delete the review branch instead of merging it, this update goes too.
Say so when you show me the merge and delete commands.

## Reminder (Claude Code only)

**What it does.** At the start of each new Claude Code session in the
project, Claude Code runs `references/due.sh` from this skill. The script reads
`PROCESS-REVIEW.md` and git. It prints nothing unless a review is due. When
one is due, it prints one line, and Claude mentions it once at the end of
its first reply and asks whether to run `/raca-process-review`. It never
starts the review itself.

**What could go wrong.** The question may come at a busy moment; it is
asked once per session. If the skill folder moves, the script is not found
and the reminder quietly stops. A careless edit of the settings file could
break other settings, so merge, never overwrite.

**Install,** only after I say yes:
1. Check whether `.claude/settings.local.json` in the project already runs
   `due.sh`. If it does, the reminder is installed: say so and stop.
2. Add the block below. If the file exists, merge it into the `hooks` that
   are there and keep everything else. Show me the change before saving.
3. This file holds personal settings and must not be committed. Check with
   `git check-ignore -q .claude/settings.local.json`. If git does not
   ignore it, add that path to `.git/info/exclude`.
4. Test: run the command from the project folder. Right after a review it
   should print nothing and end without error.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/skills/raca-process-review/references/due.sh 2>/dev/null || true"
          }
        ]
      }
    ]
  }
}
```

`startup` means new sessions only, not resumed ones, so the question does
not repeat within the same piece of work.

**Undo:** delete that block from `.claude/settings.local.json`.

**Change the limits:** edit the **Due after** line in `PROCESS-REVIEW.md`.

**Other agents:** no reminder. Each review ends by saying when the next one
is due.
