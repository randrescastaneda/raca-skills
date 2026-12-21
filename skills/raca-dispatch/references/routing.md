# Scoring, default routing, ladder and log

## Score the part (after the brief)

Give each item 0, 1 or 2.

| Item | 0 | 1 | 2 |
|---|---|---|---|
| **D: decisions left** | none; the brief says exactly what to do | small choices (names, wording) | design choices, trade-offs, unclear goal |
| **K: knowledge needed** | common knowledge, or all in the files named | project details spread over several files | unfamiliar domain, subtle logic, hard bugs |
| **S: size** | one file or a few steps | a few files | many files, long reading or long output |
| **C: how hard to check** | a test or command decides | partly checkable | only careful reading can tell |
| **R: cost of a mistake** | easy to undo | some rework | data loss, published text, errors hard to spot |

**Size class** depends on what the helper must know and decide (D + K).
`models.md` turns the class into a model for each provider (Claude names
shown here):
- 0 to 1: small (`haiku`)
- 2: mid (`sonnet`)
- 3 to 4: large (`opus`). Use the top class (`fable`) only if the routing
  table says so, or after the large class fails on knowledge.

**Effort** depends on how much work and checking it needs (S + C + R).
Without a tested row in the routing table, effort never starts below the
model's **default**: `low` is not a scoring outcome here, only something
the routing table can grant for a kind of work it has actually tested.
- 0 to 4: the model's default (leave effort unset)
- 5 to 6: `high` (one level above that model's default; see `models.md`)

These defaults follow published guidance on effort: smaller models suit
precisely described, routine work; larger ones suit ambiguous or
unfamiliar work; more effort means more checking and more tokens; start at
the default and move one step at a time. They are a starting point. A
project's tested routing table always wins, and only it can set `low`.

Example: "rename three columns in clean.R as listed, run the tests" with
the steps all in the brief: D0 K0 → haiku; S0 C0 R1 → haiku's own
**default** effort, unless the routing table has a tested row for this
kind of work that says `low`.

## The ladder (on Fail)

1. Same model, one effort level up: low → default → high. Most parts
   start at default (see above), so this step is usually default → high;
   only a part the routing table set to `low` moves to default first.
2. Next class up from the same provider (small → mid → large → top; for
   Claude haiku → sonnet → opus → fable), at its default effort. Stop
   before the top class unless the table calls for it or the large class
   lacked the knowledge. Use the actual settings available in
   `platforms.md`.

At most two steps per part. If effort is already high or the next setting
would repeat the actual run, go to the model step. When no step remains,
do the part yourself or ask the owner. Keep the R = 2 review.

## The log

One line per helper in `.dispatch/log.tsv`, tab-separated, header first:

```
date	project_part	kind	D	K	S	C	R	model	effort	tokens	seconds	verdict	step	note
2026-12-18	clean-names	R edit	0	0	0	0	1	haiku	low	74210	31	pass	0	
2026-12-18	weights-fn	R code	1	2	1	1	1	sonnet	default	96400	70	fail	0	wrong trimming
2026-12-18	weights-fn	R code	1	2	1	1	1	sonnet	high	121300	95	pass	1	
```

`kind` is a short name for the kind of work, the same names the routing
table uses. `step` is 0 for the first try, 1 and 2 for ladder steps.
`verdict` is pass, fix or fail. Mark unscored fields on a tested row as
`unknown`. Record tool calls in `note` when available.

When more than one provider can run, write `model` with its provider:
`claude:haiku`, `codex:gpt-6.1-terra`, `copilot:<model>`. A name without a provider means
Claude, as in older lines. `effort` is the rung (`low`, `default`,
`high`); add the level actually sent in brackets when it differs, such as
`high (xhigh)`. Write "same provider" in `note` when the worker or
reviewer could not come from the other provider (`models.md`). When I
changed the plan, add `owner: <old> → <new>` to `note`
(`preferences.md`).

A hidden-error review (Step 5, parts scored R = 2) logs its own line:
same `project_part` and `kind`, the reviewer's actual model and effort
(`models.md`, "The R = 2 reviewer"),
the executor's `step` (0 for work done by the coordinator), and `note` starting with "hidden-error review:"
followed by what it found, or "nothing found". When judging a kind of
work for a step up or down (below), count only executor lines; a
hidden-error review line is evidence for that part's verdict, not a try
of its own.

## The routing table (shared with raca-model-fit)

A project section in AGENTS.md (or MODEL-GUIDE.md) in this shape:

```
## Models for helpers
Tested on <date> with /raca-model-fit (<size>, <runs> runs each).
| Work | Model | Effort | Step up when |
| Small doc edits | haiku | low | the text needs judgement across files |
| Small doc edits | codex:gpt-6-luna | default | the text needs judgement across files |
Work not listed: score it with raca-dispatch.
```

A kind of work may have one row per provider. A model without a provider
means Claude. `raca-model-fit` writes it from tests. `raca-dispatch` reads it and may
propose changes from its log, always with the owner's OK.
