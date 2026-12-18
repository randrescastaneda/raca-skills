# Executor brief

The executor remembers nothing of our conversation. The brief is all it
gets. A good brief lets a small model at low effort do the work; a vague
one makes even a strong model guess.

Fill every part. Write "none" rather than leaving one out. Aim for one
screen; point to files instead of copying them.

```
Part: <short name>
Work folder: <full path>. Read and change files only there.

Goal: <one or two sentences: what must be true at the end, and why>

Already decided (do not change):
- <decision> because <reason>

Read first: <the project rules file and the few files this part needs>

Steps (in order; run each check before the next step):
1. <exact change> in <file>. Check: <command and expected result, or what
   must be visible>
2. ...

You may change: <files>. Everything else is read-only.
Outside services: <none, or the exact calls allowed>. Do not call
ClickUp, GitHub, web APIs or other MCP servers beyond that; the data
you need is in this brief.
Out of scope: <things that look related but must not be touched>

Stop and report instead of guessing when:
- a check fails twice after a fix;
- a step needs a file, package or decision not in this brief;
- something in the project contradicts this brief.

When done, report in at most 8 lines: what you did per step, each check's
result, and anything you could not do. Do not commit.
```

What makes it work:
- **Exact names.** Paths, functions, columns, commands. "Clean up" or
  "improve" makes the executor guess.
- **A check per step.** A step without a check cannot be reviewed cheaply.
- **Decisions with reasons.** Without the reason, an executor may undo a
  choice it does not understand.
- **Outside calls stay with the coordinator.** Services such as ClickUp
  have limits shared by every agent and app on the account. Ten helpers
  that each read the same tasks spend ten times the calls. Read once,
  put what the helper needs in the brief, and allow a call only when the
  part cannot work without it.
- **A stop rule.** A stopped executor costs little. A wrong guess costs a
  review, a redo, and a step up the ladder.
