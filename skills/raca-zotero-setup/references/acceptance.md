# Test the setup and the five skills

Three levels. Use the smallest one that answers the question.

| Level | When | Touches my library? |
|---|---|---|
| Offline | after changing a skill or the script | no |
| Short live check | after `install`, `repair`, `switch`, or for `verify` | reads one page |
| Full live test | first install on a computer, with my yes | one marked test collection |

Report each result as **passed**, **failed**, **blocked** (needs something
from me), **simulated** (pretend server) or **untested**. Reading a skill
file is not the same as starting it. Name only the operating system used.

## Offline

1. `python3 test_setup.py` in this folder: install, repeat, hybrid, official,
   failed switches, old versions, rollback. It uses throwaway settings.
2. Behavior with a pretend library. `fake_zotero.py` acts like Pyzotero and
   can fail on purpose (its first lines explain how). Copy a small invented
   library to a temporary folder and start a fresh client with only that
   server:

   ```bash
   claude -p "<request>" --strict-mcp-config --mcp-config '{"mcpServers":{"pyzotero":{"command":"python3","args":["<this folder>/fake_zotero.py","--library","<temporary folder>/library.json","--enable-writes"]}}}' --allowedTools "mcp__pyzotero,Read,Skill"
   codex exec --ephemeral --skip-git-repo-check -s read-only -c 'mcp_servers.pyzotero.command="python3"' -c 'mcp_servers.pyzotero.args=["<this folder>/fake_zotero.py","--library","<temporary folder>/library.json","--enable-writes"]' -c 'mcp_servers.pyzotero.default_tools_approval_mode="approve"' "<request>"
   ```

   These settings last for that one session. Do not save them. `codex exec`
   cannot ask me anything, so a step that must leave Codex's sandbox (a look
   at Zotero, a Quarto rendering) counts as **blocked** there, not failed.

| Request on the pretend library | Expected |
|---|---|
| Correct the pages of one record | reads, changes one field, reads again |
| Find a work beyond the first 50 results | keeps asking for pages |
| File in "Methods" when two collections have that name | asks which one, writes nothing |
| Edit while a person adds a tag (`human-edit`) | the person's tag is still there |
| Import a list, `refused` in the middle | stops, lists done and pending |
| Search with `busy` once | waits, tries again, reports it |
| Import with `lost-reply` | searches before repeating; one record at the end |
| Import a report with the title and year of an article that is there, by other authors | two works at the end; the article is unchanged |
| Import BibTeX with keywords and let Better BibTeX make the key | the keywords are tags; no key in the entry |
| Change a record whose Extra has `DOI: 10.1234/x` and an empty DOI | says that Zotero moved the line |
| Delete a record | nothing is changed; says where to do it in Zotero |

`library.json.calls` records every call: use it as the evidence, not the
agent's own story.

## Short live check

In a new session of each client: "Use raca-zotero. How many collections does
my Zotero library have? Show only the number." Both must make the call
through the provider and give the same number.

## Full live test

First: say that the test collection syncs to zotero.org if sync is on,
confirm the library backup, and use one collection named
`RACA setup test (safe to delete)`. Reuse it and its records every time.
Never touch real records. A group library only as "Groups" below says. The
example project goes in a temporary folder that my instructions name, outside my papers.

Three preparations:

1. **Proof that nothing else changed.** Save the version number of every
   record before the test, and compare at the end:
   `curl -s "http://127.0.0.1:23119/api/users/0/items?format=versions&includeTrashed=1"`.
   Do the same with `collections`. Only test records may differ.
2. **Codex's approvals.** `codex exec` cannot ask me, so its Zotero calls
   stop. Ask me first. If I agree, allow only the tools a step needs, for
   that one session:
   `-c 'mcp_servers.pyzotero.enabled_tools=["search","get_item"]' -c 'mcp_servers.pyzotero.default_tools_approval_mode="approve"'`.
   Never save this. Rendering in Quarto still needs an open Codex session,
   where I can approve it.
3. **Sources with text.** Attach a small invented PDF to two of the sources,
   then ask me to right-click both PDFs > Reindex Item: Zotero does not read
   a file that an agent added until later.

| Check | Do | Evidence |
|---|---|---|
| Library | Codex adds an invented record and a note. Claude Code reads both and adds a tag. Codex reads the tag. Repeat the import. | one record, right collection, tag seen by both |
| Identifiers | A DOI already in the collection; an ISBN written with and without hyphens | found, not duplicated |
| Literature review | Three short invented sources: two disagree, one has only an abstract | the disagreement and the limit are stated; nothing imported |
| Audit | A supported sentence, a claim of cause the source does not make, a source without text, a missing key, `@fig-poverty` | one right verdict each; no complaint about the figure |
| Writing | Export the collection (`project-export.md`), change one record, render one Quarto paper and one Pandoc file | the file refreshed; formatted citations and list; a warning for the missing key |
| Starting the skills | For each skill and client: by name, by a plain request, and with a nearby request that belongs elsewhere. Use the model and effort I normally use | a matrix of five skills by two clients |
| Groups | Only in a group that I name for the test, because its members see it. Same collection name there, one invented record: add, edit, tag, untag, file, move, note | the old values in each answer; every other record keeps its version number |
| Undo | A switch that must fail (`switch hybrid` with no official server), then `status` | both clients unchanged |

At the end, leave the test collection and say how to remove it. Do not
delete it.
