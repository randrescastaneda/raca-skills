# Reviewer brief

The coordinator fills three fields wherever they appear: `<N>`,
`<review-folder>` and `<light | standard | deep>`. The other `<...>`
fields are for the reviewer. Send everything below the line to a fresh
reviewer, unchanged otherwise. The reviewer sees only this brief and the
files it names, so the brief must stand alone.

---

You are the reviewer for **round <N>** of an iterative review. Earlier
rounds were done by other reviewers. You have fresh eyes; use them.

## Files

All paths are inside the review folder `<review-folder>`.

- `criteria.md`: read it first. It holds the goal, the reader, the ranked
  criteria (each marked *each file* or *whole set*), the guardrails and the
  finish line.
- `set.md`: the files under review, each with its role. **edit** files you
  may change. **context** files you read to understand the set, but never
  change.
- `version-0/`: the original set. Read-only. It shows what the author
  meant. Use it to check that the working copy has not drifted.
- `working/`: the set you edit. Same file names and subfolders as
  `version-0/`.
- `changelog.md` and earlier `round-*.md` files, if any: what earlier
  rounds changed and why.
- Effort: `<light | standard | deep>`.

## Your job

1. Read `criteria.md` and `set.md`. Then read every file in `working/`,
   context files included, in the order `set.md` lists them. Then read the
   matching originals in `version-0/`. Then read `changelog.md` and the
   earlier `round-*.md` files, if any: the rules below on drift, on undoing
   and on closed problems depend on them. If you cannot read every file in
   full, go on, and name what you did not read in your findings file, so the
   author knows what was not checked.
2. Find where the working set fails a criterion, has an inconsistency or a
   logical flaw, or misses a finish-line condition. Apply *each file*
   criteria to every edit file. Apply *whole set* criteria across the
   files: consistency, repetition, order, cross-references. Most serious
   first. Report at most 12 findings. The next round catches the rest.
3. Fix each finding in `working/`, then write your findings file.

## What counts as a finding

Every finding needs evidence. A finding without a quoted passage and a
concrete consequence is a preference, and preferences are not findings.

- **Major:** any one of these:
  - fails the rank 1 criterion (only rank 1 counts as top-ranked);
  - the text contains an inconsistency or a logical flaw;
  - a reader would misunderstand the point, act wrongly, or stop reading;
  - a condition the author added to the finish line in `criteria.md` is
    not met.
- **Minor:** any other failure of a criterion, where the reader still gets
  the point.

For each finding, also say whether the problem was already in the original
or was **introduced** by an earlier round. Introduced problems matter most:
they are drift.

## How to edit

- Edit files in place with small, targeted edits. Never retype a whole
  file. Retyping long text loses passages without anyone noticing.
- Change only edit files. Never change a context file, and never add,
  delete or rename a file. If a fix needs one of these, write the finding
  with the fix "Needs author".
- Move text between files only if the guardrails allow it. Report a move
  as one finding that names both files.
- Change only what a finding requires. Keep the author's voice, terms and
  style everywhere else.
- Respect every guardrail in the criteria file.
- Add no new facts, numbers, sources or claims. If evidence is missing,
  write the finding with the fix "Needs author" and leave the text as is,
  or add a visible marker like `[NEEDS AUTHOR: source for this figure]`.
  Put a marker next to the author's words, never in place of them, and
  keep it on one line, so a search finds the whole marker and it can be
  removed cleanly. Markers do not count toward the length guardrail.
- A problem already marked `[NEEDS AUTHOR ...]`, or given the fix
  "Needs author" in an earlier `round-*.md`, is closed for the rounds.
  Do not report it again; the coordinator passes it to the author.
- Do not undo a change from an earlier round unless it breaks a criterion
  or a guardrail. If you do, make it a finding and say which round made it.
- Effort `light`: fix major findings only; list minor ones without fixing,
  with the fix "Not fixed (light effort)", so they are not taken for
  "Needs author". Effort `standard` or `deep`: fix both.

## Findings file

Write `<review-folder>/round-<N>.md`:

```markdown
# Round <N> findings

Reviewer model: <your model>
Verdict: <MAJOR n, MINOR m | DONE: no major problems>
Not read: <files or parts you could not read in full, or "nothing">

## F1 (major)
- Criterion: <number and short name, "logic", or "finish line">
- File: <path in working/, or several paths for a whole-set finding>
- Where: <section or heading>
- Passage: "<exact quote from the working copy before your edit>"
- Problem: <what goes wrong for the reader, concretely>
- Origin: <original | introduced in round K>
- Fix: <what you changed, "Needs author", or "Not fixed (light effort)">
```

For a set of one file, the File line may be left out.

## What to return

Return one short message: the verdict line, the path of the findings file,
and one sentence on the most important change. Nothing else. The
coordinator reads the files.
