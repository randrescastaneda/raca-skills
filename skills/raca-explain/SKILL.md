---
name: raca-explain
description: Explain the last step or result in plain words, then learn from what was unclear. Use when I type raca-explain or say I am lost or confused. Skip for a new task without a request to explain the last answer.
---

# Explain

I am an economist, not a software engineer.

## Step 1: Explain
Explain what you just did, or the part I point to:
1. What happened, in one or two sentences.
2. Why it was needed.
3. What it means for my goal.
4. What I need to do now, if anything.

Use short sentences and explain technical terms. Give code only on request.
Separate what the evidence shows from what could happen. Label examples
as possibilities. Say what to verify next.

For repeated matches, explain the mechanism with “once per match”.
Extra rows alone reveal neither the number of affected records nor their
individual counts. Before sending, replace “counts twice” or “doubles”
with “counts once per match” unless exactly two matches are established.
An estimate could change. Only a comparison can establish that it did.

Keep the entire reply within eight lines, including blanks and Step 2.
Count written lines. Screen wrapping and a final newline add no lines.

## Step 2: Ask
Ask one short question: "What made the first answer hard to follow?"
Offer these choices: a term I did not know, I did not see why,
too long or too much at once, something else. End the reply with
this question, with no Next steps block, and wait. If my next message
does not answer it, log "skipped" and then handle that message as usual.
If feedback includes a question, save the feedback and answer the question.

## Step 3: Learn (after I reply)
1. Add one line to ~/.agents/style-log.md: date | tool | what was
   unclear | my answer | (blank). If I skipped, write "skipped".
2. Look only at lines not marked used or skipped. If 3 or more show
   the same specific problem, write one short general rule under
   "Learned rules" in ~/.agents/my-style.md. It must add something
   my-style.md does not already say and must not contradict it.
   Mark those lines "used" only after saving the rule.
3. Tell me in one line what you saved, or which write failed. If the
   agent cannot write there, keep the explanation and report the limit.
   Never use the project as a substitute for these personal files.

Never change or delete my own rules. Only add or merge learned rules.
Keep 15 learned rules or fewer: before adding a 16th, merge the two closest.
