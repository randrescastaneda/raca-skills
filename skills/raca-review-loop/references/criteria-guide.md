# Criteria guide

Read this before the criteria interview. It holds the six tests for good
criteria, menus to draw from, and the template for `criteria.md`.

## The six tests

A review criterion is good when it passes all six. Use them to judge what
I suggest and what you propose.

1. **Serves a goal and a reader.** Start from: who reads this, and what
   should they do or believe after? A criterion that does not serve that
   goal is dropped, however reasonable it sounds.
2. **Checkable.** A reviewer can point to a passage and say yes or no, and
   two reviewers would agree. One idea per criterion.
3. **Few and ranked.** Three to six. The rank settles conflicts, for
   example short versus complete. Rank 1 wins.
4. **Comes with guardrails.** Say what must not change: conclusions,
   numbers, voice, length range, scope, sections. In a loop this matters
   most, because each round pushes a little further.
5. **Has a finish line.** Say what "good enough" means, so the loop knows
   when to stop. By default: no criterion has a major problem. Reviewers
   treat an unmet condition you add as a major problem.
6. **Fits the stage.** Early draft: argument, logic, structure. Middle:
   evidence, completeness, order. Near final: precision, consistency,
   wording. Polishing sentences in a draft whose argument may change
   wastes rounds.

## Turning vague wishes into checkable questions

| I say | Rewrite as |
|---|---|
| Make it clearer | Does each section open with its main point in one sentence? |
| Make it more convincing | Is every claim in the summary backed by evidence or a source in the body? |
| Make it shorter | Is the text within N words, with no paragraph that repeats an earlier one? |
| Make it more professional | Are terms defined at first use, and is the tone consistent throughout? |
| Better structure | Does the order of sections follow the order of the argument in the summary? |
| More actionable | Does each recommendation say who acts, what they do, and by when? |

If a wish cannot be made checkable, tell me and leave it out.

## Menus by type

Propose three to six, ranked, from the menu that fits. Adapt the wording to
the object. Mix menus when the object mixes types.

**Paper, policy note, memo**
- Can a reader state the main message after reading only the summary?
- Does each section open with its main point?
- Is every claim backed by evidence, a source, or a clear "we assume"?
- Are limits and caveats stated where they matter, not hidden?
- Are terms defined at first use for this reader?
- Do numbers, tables and text agree with each other?

**Plan (project, work plan, research plan)**
- Is the objective stated so that we could tell later whether it was met?
- Does each activity trace to the objective?
- Does each task have an owner, a deliverable and a date?
- Are dependencies and the critical path visible?
- Are the main risks named, each with a response?
- Do the resources (people, money, time) match the activities?

**Strategy**
- Is the diagnosis (the problem or opportunity) stated before the choices?
- Are the choices explicit, including what we will not do?
- Does each choice follow from the diagnosis?
- Are the actions coherent with each other, not a list of good intentions?
- Is there a way to tell whether it is working (signals, indicators)?
- Are the main assumptions named, and what happens if one fails?

**Proposal (grant, funding, project concept)**
- Does it answer every question the funder or reader asks?
- Is the problem shown with evidence, not only asserted?
- Is the link from activities to results to impact explicit?
- Is the budget consistent with the activities?
- Is it clear why this team and why now?

**Presentation outline or slides**
- Does each slide have one message, stated in its title?
- Does the title sequence alone tell the story?
- Is every chart or table needed for its slide's message?
- Does the deck fit the time slot?

**Email or letter that matters**
- Is the ask, or the main point, in the first two sentences?
- Does the reader know exactly what to do next and by when?
- Is the tone right for this reader and this relationship?

**Whole set (several files read together: a series, chapters, a skill)**

Mark these *whole set*. Combine them with *each file* criteria from the
menus above. A set of files read separately (independent pieces) gets only
*each file* criteria.
- Do all files use the same terms, names and numbers for the same things?
- Does any file repeat what another already says, without a reason?
- Does the order build: does each part rely only on what came before it?
- Can each part stand alone for a reader who lands on it directly?
  (For a series. For a skill or a manual, ask instead: does each file say
  when to read the others?)
- Are cross-references between files correct: names, paths, section titles?
- Does each file have a clear job that no other file does?

## Guardrail menu

Offer these and let me pick:
- Do not change conclusions or recommendations.
- Do not change numbers, dates, names or citations.
- Keep my voice: change wording only where a criterion requires it.
- Keep length within ±10% (or a range I give).
- Do not add or remove sections.
- Only for a set with several edit files: text may move between files.
  Off unless I turn it on, because a move is where drift hides best.

These always apply, even if I do not pick them:
- Do not add facts, sources or claims. Missing evidence is flagged for me.
- Stay in scope: do not extend the topic.
- Do not change context files, and do not add, delete or rename files.

## Template for criteria.md

```markdown
# Review criteria: <object name>

Set: <one file | n files, see set.md> (<read together | read separately>)
Type: <paper | plan | strategy | proposal | slides | email | series | skill | other>
Stage: <early | middle | near final>
Effort: <light | standard | deep>

## Goal and reader
<Who reads it, and what they should do or believe after.>

## Criteria (ranked; rank 1 wins conflicts)
1. <Yes/no question> (each file)
2. <Yes/no question> (whole set)
3. <Yes/no question> (each file)

## Guardrails (must not change)
- <...>
- Text may move between files: <no | yes>
- Do not add facts, sources or claims. Flag missing evidence instead.
- Stay in scope.
- Do not change context files; do not add, delete or rename files.

## Finish line
No criterion has a major problem.
<Add anything else I said "good enough" means.>
```
