---
name: raca-zotero-setup
description: Install, check, repair, verify, switch or roll back the Zotero research setup (Zotero, Pyzotero, Better BibTeX, Quarto and their connections) for both Codex and Claude Code. Use when I ask to set up or fix this environment, or another raca research skill reports a missing part. Not for finding papers, editing the library or writing, nor because Zotero is mentioned.
---

# Set up the Zotero research environment

I am an economist, not a software engineer. Use simple words, explain
technical terms, and say why before each step. "I" and "me" mean the owner
of the computer. "The agent" means the AI that runs this skill.

Goal: Codex and Claude Code reach the same Zotero library, through the same
connection, with one program allowed to make changes. Installing the
raca skills only links instructions. This skill installs the programs.

## What I may type after the name

| Request | What the agent does |
|---|---|
| `status`, `doctor`, or nothing | Step 1 only. Report what works and what is missing. Change nothing. |
| `install` | Steps 1 to 6. Keep every healthy part; add only what is missing. |
| `repair` | Steps 1 to 6, limited to the parts that Step 1 shows as broken. |
| `verify` | Step 1, then Step 6. |
| `check official` or `compare` | Read `references/providers.md`, "Check the official server". Change nothing. |
| `switch pyzotero`, `switch hybrid`, `switch official` | `references/providers.md`, "Switch". |
| `rollback` | `references/providers.md`, "Roll back". |

These are requests to the agent, not commands for a terminal.

## The helper script

`references/zotero_env.py` does the exact work: it looks, changes both
clients together, tests the result, and restores the old settings if a test
fails. Run it like this, with full paths in quotes:

```bash
python3 "<folder of this SKILL.md>/references/zotero_env.py" status
```

It needs Python 3.11 or newer. With an older one, or none, use
`uv run --no-project --python '>=3.11'` in place of `python3`. Without `uv`
too, check by hand with `command -v` and start at the top of
`references/install.md`.

`zotero_env.py group` lists my group libraries and reads one of them;
`group-change` changes one, and its job `untag` also takes a tag off a record of
my personal library. For "can you reach my groups?", list them and make
one reading call in each. To find or change something in a group, follow
`raca-zotero`.

Codex runs shell commands in a sandbox that blocks Zotero's local address:
ask for approval to run this script outside it. If I say no, run it inside.
It then reports everything except Zotero, which counts as **untested**.

## Step 1: Look, change nothing

Run `status`. Read the "Gaps" list. Then check what the script cannot know:

1. **Is this the computer that runs Zotero?** If the script shows remote
   signs, or this is a cloud session, WSL or a container, stop installing.
   Prepare what can be prepared and tell me which steps to run on the
   computer with Zotero. Never open Zotero's port to a network.
2. **Does another tool compete?** An old `zotero-research` skill, OpenAI's
   Zotero plugin or another Zotero server may answer the same requests or
   write to the same bibliography. Do not remove it. Tell me what overlaps
   and let me choose (`references/install.md` has the switch for OpenAI's
   plugin). Until then, only the writer recorded here makes changes.
3. **Does the current session have the tools?** A registered connection
   appears only in sessions started after it was added.

For `status`, report now in this order: what works, what is missing, the
active mode and writer, and the one command that fixes the gaps.

## Step 2: Say what will change

Show one short table: part, why it is needed, from where, new or kept.
List the native approvals I will have to give. A typed `install` or
`repair` already authorizes the listed parts, so continue without waiting.
Ask first only if a step could harm existing data, replace something I
customized, upgrade Zotero to a new major version, or cost money.

## Step 3: Protect

- Settings: the script saves a private copy of both clients' settings
  before each change. Never print settings files: they can hold secrets.
- Library: before the first write ever, or a bulk change, confirm a recent
  backup as `references/install.md`, "Library backup", says. Sync is not a
  backup.
- Never edit Zotero's database.

## Step 4: Install or repair, in order

Follow `references/install.md` from top to bottom and skip healthy parts.
It lists each part's source, commands for macOS and Windows, check and
repair. If a part needs me, note it and continue with the parts that do
not depend on it. Give me all manual steps together, with exact clicks.

If this step installs the second client, run `./install.sh` from the
repository again so that the new client gets the skill links.

## Step 5: Connect both clients

```bash
... zotero_env.py switch pyzotero --writes on     # or --writes off for reading only
```

On a working installation, leave out the mode change: keep the recorded
mode and writer unless I ask for another one. Use `--writes on` only when
I want agents to change the library. Then
`references/install.md`, "Permission to write", explains Zotero's approval.
If I decline it, keep reading only and say so.

Never register a server by hand after this: in Codex, adding it again
silently removes the block on merging.

## Step 6: Verify

1. Run `status` again. The gaps must be gone or explained.
2. Prove a real call in a **new** session of each client. A registration
   list proves only the settings. Use the short check in
   `references/acceptance.md`.
3. `install` for the first time on a computer: offer the full test there.
   It creates one marked test collection, so it needs my yes. Never create
   test data during `status`, `repair` or `verify`.

Report **passed**, **failed**, **blocked**, **simulated** or **untested**
for each part and client. Never call a simulation a live success.

## When another raca skill reports a missing part

Another skill sends only the job it needs and the request to resume.

1. Run `status` once and look only at the parts that job needs.
2. If my request already asks to install what is missing ("install whatever
   is needed and add this DOI"), do Steps 3 to 5 for those parts only. A
   request to add or change a record needs `--writes on`.
   Otherwise explain the smallest change and wait for my yes. For a lookup,
   offer a safe reading path first, such as `pyzotero search`.
3. Test the needed part. Then return to the first request and run it
   **once**. The open session does not have the new tools yet, so use:

   ```bash
   ... zotero_env.py call codex pyzotero search '{"query": "poverty"}'
   ```

   After the job's name come its arguments, which `providers.json` lists. For
   long text, write `-` there and send the JSON through a pipe. The call goes
   through the connection just registered and keeps its blocks. Use it only in
   this case, and only for a request I already authorized. Never use it
   because a client refused a tool.
4. Before repeating a request that may have run already, search the library
   for its result.

The skill that asked keeps the lead. Do not start another setup from here.

## Limits

- Never turn on `--enable-deletes`, and never unblock merging, unless I ask
  for exactly that.
- Never turn off permission prompts, add broad allow rules, open a network
  port, create a cloud connector or buy a service.
- Never pin, change or regenerate citation keys, or change a key formula.
- Never leave a scheduled check behind. Look for updates only when I ask.
- Test data, settings copies and logs stay outside the repository.

## Outside calls

Downloads come from the official sites in `references/install.md`. Release
checks go to GitHub, which allows few anonymous requests per hour for the
whole network address.

- The agent that runs this skill makes all the calls. Helpers make none.
- One release check per part, only for `install`, `repair`, `check
  official` or an update I asked for. Reuse the answer in the session.
- If a site refuses because of a limit, stop calling it, keep the finished
  parts and tell me when to retry. Do not look for a mirror.
- After an interrupted install or registration, run `status` before
  repeating anything.
- Zotero accepts at most five approval windows per minute. Ask for one and
  wait for me. If I say no, do not ask again.
