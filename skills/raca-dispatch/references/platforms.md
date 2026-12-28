# Starting a helper with a chosen model and effort

Check which models and settings this session can actually use before
dispatch. For each part, use a helper or command below only if it can
select that model. Never pass a Claude model to a Codex command. If
neither route can run it, report that and follow approved alternatives
only. The host's rules win. Never bypass them with another program. For the required
R = 2 review, check for its fresh reviewer first (`models.md`). If a model does not
accept an effort level, run it at its default and write "default (not
supported)" in the log. Never guess token counts; write "unknown".

Name the model for every helper you start, including helpers that only
read or search while you plan. A helper started without one copies your
model, so an Opus coordinator would start another Opus without anyone
choosing it.

## Claude Code

Start each helper with the Agent tool:
- `model`: `haiku`, `sonnet`, `opus` or `fable`;
- `effort`: the level for the rung (`models.md`, "What the effort words
  mean"). Leave it out for the model's default. (This skill counts as an
  explicit instruction to set effort.)
- `prompt`: the brief.

Independent parts go out in one message, so they run at once. The finish
notice gives total tokens, time and tool uses; log them then.

**Check that the short name gives the newest version.** `opus` runs the
newest version *this installed program knows*, which can lag behind a
release. Signs that it lags: you run on a newer version yourself, a live
list shows a newer one, or an earlier helper's record shows an older one.
If it lags:
1. start the helper by its full id instead: `delegate_task` in T3 Code, or
   `claude -p --model <full id>` from a shell;
2. if neither works, flag `older version` in the plan and tell me to run
   `claude update` and restart.

The version that really ran is the `model` field in the helper's saved
transcript, or `modelUsage` in the JSON result of `claude -p`. Log that one.

Two more things to know:
- A helper also loads the project rules and the owner's own instructions,
  so the brief need not repeat them.
- Check the role's permissions (which tools it can use) and available
  settings. Record the actual model and effort, including a default.

## Codex

If Codex can start helpers with a chosen model, use that. Otherwise start
a separate program per part with the Codex CLI, in the part's work folder:
`codex exec -m <full id> --json "<brief>"`. `codex debug models` prints
the live list: each full id, whether it is hidden or retiring, its effort
levels and its default. Reasoning effort is a setting of
the CLI; check `codex exec --help` and the Codex configuration docs for the
current flag before the first run. The JSON events report token usage.

For Claude models from any agent with a shell, the Claude Code CLI works
the same way: `claude -p "<brief>" --model <full id> --output-format json`,
with the effort flag `--effort <level>` (check `claude --help`). Use the
narrowest permission mode that lets it edit the work folder.

## T3 Code (both providers)

T3 Code can start helpers from Claude and from Codex, so `models.md`
"Choosing the provider" applies. T3's own launch rules in the session
win where they differ from this section.

- Once per session, before the first launch, call
  `orchestrator_capabilities`. This is the live list: each provider, its
  models by full id, the effort levels each accepts and its default. It
  can be a short list. If it says models were omitted, call it again with
  `search` set to the model's name before deciding which is newest.
- A helper from your own provider, the R = 2 reviewer included: use your
  own helper tool, as in the Claude Code or Codex section above, when it
  starts the version in the plan. If its short name gives an older one,
  use `delegate_task` with the full id.
- A helper from the other provider: `delegate_task` with `task` = the
  brief, and `target` = the provider (`providerInstanceId`), the full
  `model` id from the live list, and `options` with the effort. Claude calls the effort option `effort`;
  Codex calls it `reasoningEffort`. Use `role: review` for a reviewer.
- Use the current plan's live catalog for all rows. Only query again
  when required or stale. Prefer a short follow-up for a permitted
  continuation if it avoids reloading the same files. Never reuse an
  author or previous reviewer where a fresh review is required.
- A GitHub Copilot helper (only as `preferences.md` allows):
  `delegate_task` with Copilot's `providerInstanceId` from the live list,
  the exact model id (never `auto`), and its effort option
  (`reasoning_effort` when this was written; check the live list). Leave
  its other options at their defaults. On its first use, check that it
  could do what the brief asked (edit files, run checks); if not, report
  and ask.
- **Always send the effort level, default included.** A T3 helper that
  gets no effort option inherits yours, so "leave it out" would run it at
  the coordinator's effort. Send the model's default value from the live
  list and log it as `default`.
- A Codex helper reads the project's AGENTS.md but not instructions
  written only for Claude, and the reverse. Put anything it needs in the
  brief.
- The helper starts with no history, only the brief, which is what a
  tight brief needs anyway. Parts that change different files share the
  checkout. Use `isolation: worktree` (a separate copy of the project)
  only when parts could touch the same files; you then merge the results.
- Do not poll a running helper. Follow what `delegate_task` returns about
  waiting. Record tokens and time if T3 reports them; otherwise write
  "unknown".
- If one provider reports an exhausted usage limit, continue with the
  other alone, as `models.md` rule 3 says.

## Kilo Code, GitHub Copilot and Posit Assistant

Check whether the agent can start sub-tasks on a chosen model (for
example a mode tied to a model) and whether it reports their tokens. If
yes, use that. If it has a shell and a CLI agent is installed, use the
command-line route above. If neither, report the limitation and proceed alone only if approved. Hold high-risk parts if the
required reviewer is unavailable.
