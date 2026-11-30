---
name: raca-explain
description: Explain the last step or result in plain words, then learn from what was unclear. Use when I type raca-explain or say I am lost or confused.
---

# Explain

I am an economist, not a software engineer.

## Step 1: Explain
Explain what you just did, or the part I point to:
1. What happened, in one or two sentences.
2. Why it was needed.
3. What it means for my goal.
4. What I need to do now, if anything.

Simple words, short sentences, eight lines or fewer. Explain every
technical term. Use an example from data analysis if it helps.
No code unless I ask.

## Step 2: Ask
Ask one short question: "What made the first answer hard to follow?"
Offer these choices: a term I did not know, I did not see why,
too long or too much at once, something else. End the reply with
this question, with no Next steps block, and wait. If my next message
does not answer it, log "skipped" and then handle that message as usual.

## Step 3: Learn (after I reply)
1. Add one line to ~/.agents/style-log.md: date | tool | what was
   unclear | my answer | (blank). If I skipped, write "skipped".
2. Look only at lines not marked used or skipped. If 3 or more show
   the same specific problem, write one short general rule under
   "Learned rules" in ~/.agents/my-style.md. It must add something
   my-style.md does not already say and must not contradict it.
   Mark those lines "used".
3. Tell me in one line what you saved, or that a write failed.

Never change or delete my own rules. Only add or merge learned rules.
Keep 15 learned rules or fewer: before adding a 16th, merge the two closest.
