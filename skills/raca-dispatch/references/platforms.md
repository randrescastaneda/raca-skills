# Starting a helper with a chosen model and effort

Check what this agent offers before the first dispatch. If a model does not
accept an effort level, run it at its default and write "default (not
supported)" in the log. Never guess token counts; write "unknown".

## Claude Code

Start each helper with the Agent tool:
- `model`: `haiku`, `sonnet`, `opus` or `fable`;
- `effort`: `low` or `high` when the routing says so. Leave it out for
  the model's default. (This skill counts as an explicit instruction to set
  effort.)
- `prompt`: the brief.

Independent parts go out in one message, so they run at once. The finish
notice gives total tokens, time and tool uses; log them then.

Two things to know:
- A helper also loads the project rules and the owner's own instructions,
  so the brief need not repeat them.
- Agent definition files can also fix a model and effort in their
  frontmatter (`model:`, `effort:`). If the project has such agents for a
  kind of work, they are part of its routing; use them.

## Codex

If Codex can start helpers with a chosen model, use that. Otherwise start
a separate program per part with the Codex CLI, in the part's work folder:
`codex exec -m <model> --json "<brief>"`. Reasoning effort is a setting of
the CLI; check `codex exec --help` and the Codex configuration docs for the
current flag before the first run. The JSON events report token usage.

For Claude models from any agent with a shell, the Claude Code CLI works
the same way: `claude -p "<brief>" --model <model> --output-format json`,
with the effort flag `--effort <level>` (check `claude --help`). Use the
narrowest permission mode that lets it edit the work folder.

## Kilo Code and other agents

Check whether the agent can start sub-tasks on a chosen model (for
example a mode tied to a model) and whether it reports their tokens. If
yes, use that. If it has a shell and a CLI agent is installed, use the
command-line route above. If neither, do the parts yourself in order, and
say that dispatching was not available.
