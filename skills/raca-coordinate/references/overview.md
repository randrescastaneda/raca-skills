# The overview: super-coordinator and report

The **super-coordinator** is a role, not a permanent agent. A fresh session
takes it for a short time, reads the records of all workstreams, and leaves.
A permanent one would fill its own memory and add a layer where detail is
lost.

Take the role when:
- a report is due, or the owner asks for one;
- a note between workstreams has no answer, or two workstreams disagree;
- a workstream has ended, or work must be divided again.

With one workstream there is nothing to reconcile. The coordinator skips
"Reconcile" and writes the report.

Claim it like any work: `coordinate.sh take <project> overview ...`. During a
pause, `status` shows the version number of the agreement. If it is refused,
somebody else is writing the report; an old claim is taken over as
`session.md` section 2 says. After you have it, look again whether the
report is still due, and release it when you finish.

## Reconcile (two or more workstreams)

Read the state file, `coordinate.sh status`, and the session records since the
last report. Verify what matters in the files. Then ask:

1. Do all workstreams still serve the same objective?
2. Does a decision in one change what another one relies on?
3. Do two of them do the same work, or need the same files?
4. Does a finding in one reopen a decision in another?
5. Is the order of work still right, given what is now known?

You may reorder ready items, move an item to another workstream, add a
note, and change which files a **free** workstream owns, all inside the
approved scope. Never edit the work of a workstream that is taken, or take
its claim. Leave it a note in the state file.

Settle a disagreement with evidence: which claim can be reproduced? When it
turns on a method, a reported number, an interpretation or the scope, it is
a question for the owner, also when the coordinators agree with each other.

Suggest a new workstream only when two pieces of work can go on without
waiting for each other and without sharing files. More workstreams mean
more to reconcile.

## The report

One report for the whole project, on one page without the questions. Write for a reader who has
seen nothing since the last report. Save it in the log as
`report-<UTC date and time>.md`, so that it never replaces another one. Note
it under "Last report" in the state file (with the claim `records`), and give
the same text as your reply. Keep the headings, also when the owner's
instructions ask for another closing part; add that part after the report.

```markdown
# <project>: report of <date>
**Toward the objective:** <what is closer now, and what is still missing>

**Your answers needed** (reply for example "Q3 A, Q4 no")
<every open question in full, as `coordinate.sh ask` prints it; new ones first>

**Decided for you**
- <decision>. Why: <root cause>. Effect: <what it changes>. Undo: <the
  exact step, such as the commit to revert>.

**Failed or not run:** <what, and why>. **Checked:** <what passed>
**Not certain:** <what could still be wrong>
**Disagreements:** <who, about what, how it was settled> or none
**Cost:** <starts, retries, usage and remaining limits by provider, unknowns>
**Next:** <task IDs, current stages, next checks and dependencies>
**Questions asked:** <this period> (<last period> before)
**Records covered:** <the finished session records used>
```

- Cover every finished session record that no earlier report lists. Do not
  list a draft: its session would be missing from the next report.
- An answer counts for the whole text of a question, so the owner must see it:
  options, risks and what cannot be undone. Show it in every report until it is
  answered. Nobody can know whether an earlier report was read.
- For the rest, only what is new. If nothing changed, say so in one line.
- For a question of the kind "one action", say that the yes is carried out in
  the conversation where the owner gives it.
- Put a failure before a success.
- Say "proposed", "done" and "verified" exactly. They are not the same.
- The count of questions shows whether the owner is needed less over time.

## Suggest a standing permission

When the owner has given the same answer to the same kind of question three
times, add one line to the report: the exact words to type
(`/raca-coordinate change: <new line>`), what it would allow and what could
go wrong. Go on asking until the agreement has changed. Never suggest it for
what is always the owner's (`session.md`, section 5).

Suggest the reverse too: a permission that led to a wrong result should be
tightened. Until the owner answers, stop using it.
