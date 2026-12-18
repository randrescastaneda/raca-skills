# Reviewer models and failed reviewers

Read this before starting any reviewer in Step 3.

## Which model reviews

Check that a helper can read the set and write the working copies and
findings. Start a fresh session with only the filled brief. If the agent
cannot provide such a helper, use the no-helper route below.

- **Claude Code:** pass the model on each dispatch, alternating: round 1
  `opus`, round 2 `fable`, round 3 `opus`, and so on. Different models miss
  different things, and a model tends to agree with itself. If you know
  one is unavailable, use the other. If neither is available, use your own
  model. Note substitutions in the report.
- **Other agents (Codex and any other):** first check whether you can see
  which models are available and choose one for a helper. If you can, pick a
  strong one, different from the previous round's when possible. If you
  cannot, the reviewer runs on your own model.
- **No helpers at all:** run the round yourself from the files only, doing
  all the brief asks of the reviewer, and say in the report that the rounds
  were not independent.

## When a reviewer fails

A reviewer has failed if it stops with an error or returns without its
findings file `round-N.md`. Before each new try, restore `working/` from
`version-(N-1)/`, so no half-done edit is kept, and note the failure and the
model in `changelog.md`, so the report can say it.

1. **First replacement:** a fresh reviewer on a different model, so one
   unavailable model does not stop the review. In Claude Code, the other of
   `opus` and `fable`. In other agents, another strong model if you can
   choose one; otherwise your own.
2. **Second replacement,** only if the first fails too: a fresh reviewer on
   your own (the coordinator's) model. It may be weaker, so it is the last
   resort.
3. If that fails too, stop the loop.

A replacement does not shift the alternation: the next round takes the
model for its own round number.
