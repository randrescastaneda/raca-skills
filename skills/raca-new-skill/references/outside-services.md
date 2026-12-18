# Skills that call outside services

Use this checklist when a skill reads from or writes to a service outside
the computer: an MCP server, a web API, a task tracker, GitHub, a website.
Such services often limit how many calls an account may make. The limit
is usually shared by every app and agent on that account, so one skill's
waste can block all the others for the rest of the day.

Write the answers into the skill, in a short section called "Outside
calls" (or a reference file it points to). Keep service-specific numbers
in that skill, never in shared rules.

1. **Know the limit.** Is it a daily cap or a short-term slowdown
   (throttling)? Who shares it: other apps, other agents, teammates? What
   does the service say when it refuses? Write down what is uncertain.
2. **One owner of the calls.** When several agents work together, one
   coordinator makes the outside calls and gives helpers the data they
   need. Switching to another AI provider or a new chat gives no new
   allowance.
3. **Estimate before big jobs.** For a large operation, count the reads,
   pages, writes and checks per item, then multiply, before starting. Do
   not spend extra calls only to make the estimate. An unknown balance
   stays unknown.
4. **Reuse reads safely.** Reuse a recent read for planning within the
   same account, scope and permissions. Read again right before a write
   and after it to confirm it. Never skip a required page or miss a
   person's edit in between.
5. **Batch and pause.** Group work in batches whose size and warning
   level the user can change. Report progress at natural checkpoints.
   Combine compatible edits into one call.
6. **Stop cleanly on refusal.** On a daily refusal, stop new calls, note
   the retry time and finish safe local work. Retry only reads, a few
   times, and only after a short-term slowdown. Keep finished, pending and
   uncertain work apart. On resuming, check uncertain writes before trying
   again. Never duplicate a write, and never switch account, connection
   or provider to get around a limit.
7. **Count honestly.** Count the skill's own calls in the session and
   label estimates as estimates. Do not depend on another app's private
   files or on one operating system. Users without any log must still
   benefit.
8. **Test without the live service.** Test with simulated replies:
   one ordinary update, a long paged list, a person's edit between reads,
   a refusal in the middle of a batch, a short-term slowdown and an
   interrupted write. Make no live calls during tests.
