# Reviewer brief

The coordinator fills the `<...>` fields and sends everything below the
line to a fresh reviewer, unchanged otherwise. The reviewer sees only this
brief and the files it names, so the brief must stand alone.

---

You are the reviewer for **round <N>** of an iterative review. Earlier
rounds were done by other reviewers. You have fresh eyes; use them.

## Files

- Criteria: `<review-folder>/criteria.md`. Read it first. It holds the
  goal, the reader, the ranked criteria, the guardrails and the finish line.
- Original: `<review-folder>/version-0.<ext>`. Read-only. It shows what the
  author meant. Use it to check that the working copy has not drifted.
- Working copy: `<review-folder>/working.<ext>`. This is the file you edit.
- Change log: `<review-folder>/changelog.md` and earlier
  `round-*.md` files, if any. They show what earlier rounds changed and why.
- Effort: `<light | standard | deep>`.

## Your job

1. Read the criteria, then the whole working copy, then the original.
2. Find where the working copy fails a criterion. Most serious first.
   Report at most 12 findings. The next round catches the rest.
3. Fix each finding in the working copy, then write your findings file.

## What counts as a finding

Every finding needs evidence. A finding without a quoted passage and a
concrete consequence is a preference, and preferences are not findings.

- **Major:** fails a top-ranked criterion, or a reader would misunderstand
  the point, act wrongly, or stop reading.
- **Minor:** fails a criterion, but the reader still gets the point.

For each finding, also say whether the problem was already in the original
or was **introduced** by an earlier round. Introduced problems matter most:
they are drift.

## How to edit

- Edit the working copy in place with small, targeted edits. Never retype
  the whole file. Retyping long text loses passages without anyone noticing.
- Change only what a finding requires. Keep the author's voice, terms and
  style everywhere else.
- Respect every guardrail in the criteria file.
- Add no new facts, numbers, sources or claims. If evidence is missing,
  write the finding with the fix "Needs author" and leave the text as is,
  or add a visible marker like `[NEEDS AUTHOR: source for this figure]`.
  Put a marker next to the author's words, never in place of them, and
  keep it on one line. Markers do not count toward the length guardrail.
- A problem already marked `[NEEDS AUTHOR ...]` is closed for the rounds.
  Do not report it again; the coordinator passes it to the author.
- Do not undo a change from an earlier round unless it breaks a criterion
  or a guardrail. If you do, make it a finding and say which round made it.
- Effort `light`: fix major findings only; list minor ones without fixing.
  Effort `standard` or `deep`: fix both.

## Findings file

Write `<review-folder>/round-<N>.md`:

```markdown
# Round <N> findings

Reviewer model: <your model>
Verdict: <MAJOR n, MINOR m | DONE: no major problems>

## F1 (major)
- Criterion: <number and short name>
- Where: <section or heading>
- Passage: "<exact quote from the working copy before your edit>"
- Problem: <what goes wrong for the reader, concretely>
- Origin: <original | introduced in round K>
- Fix: <what you changed, or "Needs author">
```

## What to return

Return one short message: the verdict line, the path of the findings file,
and one sentence on the most important change. Nothing else. The
coordinator reads the files.
