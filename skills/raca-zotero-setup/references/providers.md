# Providers: which program connects to Zotero

A provider is the program that gives the clients their Zotero tools.
`providers.json` says which tool does which job; the skills name only jobs,
so a change of provider does not change the skills.

## Modes

| Mode | Who reads | Who writes | Use when |
|---|---|---|---|
| `pyzotero` (default) | Pyzotero | Pyzotero | No released official server, or it covers less |
| `hybrid` | both | exactly one | The official server adds a tested feature, and Pyzotero still fills a gap such as citation-key lookup |
| `official` | the official server | the official server | It covers every required job in both clients |

- **One writer.** Two programs writing the same request make duplicates. The
  helper script refuses a setup with two writers, or with different writers
  in each client.
- **What is enforced and what is only asked.** Enforced: Pyzotero without
  `--enable-writes` does not have any write tool; blocked tools are hidden
  by Codex (`disabled_tools`) and by Claude Code (a deny rule). Only asked:
  that agents respect my choice of collection, and that other installed
  Zotero plugins stay out of changes. Say which is which when reporting.
- **Group libraries go through the script.** Pyzotero serves one library per
  connection. `zotero_env.py group` and `group-change` start it for one group,
  for one call. Nothing is registered, so a session does not carry one more
  set of tools for each group. Two commands, so that a client can allow the
  reading one without allowing changes. Enforced in `group-change`: writing is
  on and Pyzotero is the recorded writer, the group's full name, no merging,
  deleting or trash, no whole list of tags, collections or relations through
  `edit`, only arguments that fit the job, only a record that Zotero shows under
  exactly that key, the old values in the answer, the new parent when a note or
  file gets one, no success if Zotero did not save a value as sent by `edit`,
  `edit-note`, `untag` or `create`, what differs after a call that failed, no
  new text over a change that somebody made meanwhile, and adding never alters a
  record that exists. Two gaps: Pyzotero cannot protect the name of a collection
  that somebody renames in the same second, and a record that somebody deletes
  for good in the same moment as a change may come back. Only asked: that I
  wanted the change. In `hybrid` with the official server as the writer, and in
  `official`, groups can only be read.
- **One job is the script's own.** Pyzotero 1.18.0 has no tool that takes a tag
  off a record. `group-change NAME untag` does it, with `personal` as the name for
  my own library. If a later Pyzotero has such a tool, use that and remove ours.
  Pyzotero refuses any change of tags on a PDF of my own library that I have
  opened in Zotero (it does not know the field `lastRead`): then I do it there.
- A provider that is not in use stays registered but inactive, so the change
  can be undone. In `official` mode Pyzotero stays installed for that reason.
- A new installation starts in `pyzotero`. A working one keeps its mode
  until I ask.

## Check the official server

Do this only for `install`, `check official` or `compare`. Collect
evidence, in this order, and stop at the first "no":

1. **Released?** Look for the server in the release notes of the newest
   stable Zotero (zotero.org/support/changelog). A merged proposal
   (github.com/zotero/zotero/pull/6111), the separate bridge
   (github.com/zotero/mcp-stdio) or a listing in a registry is not a release.
   A beta counts only if I ask for the beta.
2. **Compatible here?** Compare that Zotero version with the installed
   plugins (`install.md`, "Zotero plugins").
3. **Registered by Zotero itself?** Use the setup that Zotero offers in its
   settings for each client. Do not write an address or a command from a
   proposal.
4. **Tools?** `zotero_env.py tools --json -- <its registered command>`.
   Correct the `official` part of `providers.json` from this live list, with
   the version and today's date.
5. **Works?** Start with Zotero's own write permissions off. Run the reading
   checks of `acceptance.md` in both clients.

Last result, 2026-12-22: **no official server is released.** The proposal
was still open, and the Zotero 11.0 notes do not mention it. Mode:
`pyzotero`.

**Compare** in one table, a row per job in `providers.json` (search, add by
DOI or ISBN, import, edit, collections, notes, source text, duplicates,
citation key, export) plus permissions, undo and Better BibTeX. For each
client and provider write: worked, listed but not tried, missing, or
unknown. A tool in a list is not proof that it works. End with one
recommendation and what would change.

## Switch

`switch official` and `switch hybrid` need the official server registered by
Zotero in both clients, under one name.

1. Show me the change first: `switch <mode> --official <name> --dry-run`,
   with `--writer pyzotero` or `--writer official` for hybrid.
2. Stop all changes to the library, in both clients. Finish or check any
   write that is still open.
3. Confirm that both providers show the same library: same collections and
   the same newest record.
4. Run the switch without `--dry-run`. The script saves the settings, changes
   both clients, starts each server, and tests three things: the required
   jobs exist, nothing can delete or merge, and both clients have the same
   single writer. If a test fails it restores both clients by itself.
5. Ask me to close and reopen every Codex and Claude Code session. A session
   that was already open keeps the old writer. No changes to the library
   until both are reopened.
6. Run the live check in `acceptance.md` in both clients. If it fails, roll
   back.

Exit code 1 with "Stopped:" means the earlier settings are in place.

## Roll back

`zotero_env.py rollback` restores the connection and the blocks from the
last saved copy, in both clients. It does not touch the library or other
settings, and `rollback --to <folder>` picks an older copy. A second
`rollback` undoes the first. Copies are in `~/.config/raca-zotero/backups`,
readable only by me. They include complete settings files for emergencies:
never print them.

- **Skill links:** `./install.sh` moves anything it replaces to
  `~/.agents/backup-raca-skills-<date>`. To go back, remove the link and move
  the old folder back.
- **Programs and plugins:** `uv tool uninstall pyzotero`; plugins in Zotero >
  Tools > Plugins. Ask first: other work may use them.
- **Library content** is never rolled back this way. Undo a change in
  Zotero, or restore the library backup with me.

## When a call fails

- **A read fails:** another active provider may answer, if it shows the same
  library. Say so in the answer.
- **A write fails or times out:** look for the result in the library first.
  Never send the change again through another provider.
- **A tool is blocked:** stop and tell me. Do not look for a way around.
- **Another community server:** only for a job that no provider here covers
  and that I need. Before installing, show me who maintains it, what it can
  read and change, its last release and the test it must pass.
