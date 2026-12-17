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

**Model** depends on what the helper must know and decide (D + K):
- 0 to 1: `haiku`
- 2: `sonnet`
- 3 to 4: `opus`. Use `fable` only if the routing table says so, or after
  Opus fails on knowledge.

**Effort** depends on how much work and checking it needs (S + C + R):
- 0 to 2: `low`
- 3 to 4: the model's default (leave effort unset)
- 5 to 6: `high`

These defaults follow published guidance on effort: smaller models suit
precisely described, routine work; larger ones suit ambiguous or
unfamiliar work; more effort means more checking and more tokens; start at
the default and move one step at a time. They are a starting point. A
project's tested routing table always wins.

Example: "rename three columns in clean.R as listed, run the tests" with
the steps all in the brief: D0 K0 → haiku; S0 C0 R1 → low.

## The ladder (on Fail)

1. Same model, one effort level up (low → default → high).
2. Next model up (haiku → sonnet → opus → fable), at its default effort.

At most two steps per part. Never skip straight to the top: each step is
cheaper than the next.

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
`verdict` is pass, fix or fail.

## The routing table (shared with raca-model-fit)

A project section in AGENTS.md (or MODEL-GUIDE.md) in this shape:

```
## Models for helpers
Tested on <date> with /raca-model-fit (<size>, <runs> runs each).
| Work | Model | Effort | Step up when |
| Small doc edits | haiku | low | the text needs judgement across files |
Work not listed: score it with raca-dispatch.
```

`raca-model-fit` writes it from tests. `raca-dispatch` reads it and may
propose changes from its log, always with the owner's OK.
