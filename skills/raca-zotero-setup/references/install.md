# Parts: install, check, repair

Work from top to bottom. Skip a part that `status` shows as healthy. Look
up the current stable version when this runs; the versions below are the
last ones tested. "Tested" means on macOS. The Windows steps come from the
official instructions and nobody has run them here: say so in the report.

## Order

| # | Part | Why it is needed | Official source |
|---|---|---|---|
| 1 | Git and Bash | Get the skills and link them | git-scm.com |
| 2 | uv | Installs Pyzotero and Python for it, only for this user | docs.astral.sh/uv |
| 3 | Python 3.11 or newer | Runs Pyzotero and the helper script | through uv |
| 4 | Codex and Claude Code | The two clients | learn.chatgpt.com/docs/codex/cli, code.claude.com/docs/en/setup |
| 5 | Skill links | Both clients read this repository | `./install.sh` |
| 6 | Zotero | The library | zotero.org/download |
| 7 | Local access | Lets the clients reach Zotero | a Zotero setting |
| 8 | Library backup | Safety before the first change | zotero.org/support/zotero_data |
| 9 | Pyzotero | The connection (CLI and MCP server) | github.com/urschrei/pyzotero |
| 10 | Permission to write | Only if agents may change the library | a Zotero window |
| 11 | Both connections | Same server in both clients | the helper script |
| 12 | Better BibTeX | Stable citation keys, automatic bibliography | github.com/retorquere/zotero-better-bibtex |
| 13 | Quarto | Renders papers; brings Pandoc | quarto.org |
| 14 | `quarto-authoring` skill | Quarto syntax for both clients | github.com/posit-dev/skills |
| 15 | Better Notes (optional) | Richer notes in Zotero | github.com/windingwind/zotero-better-notes |

An MCP server is a small program that gives an AI client a list of tools.

## Programs (parts 1 to 4, 6 and 13)

| Part | macOS | Windows (PowerShell) | Check |
|---|---|---|---|
| Git, Bash | `xcode-select --install` | `winget install --id Git.Git -e` | `git --version` |
| uv | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `winget install --id astral-sh.uv -e` | `uv --version` |
| Python | `uv python install` (only if none is 3.11+) | same | `uv python find '>=3.11'` |
| Codex | `curl -fsSL https://chatgpt.com/codex/install.sh \| sh` | `irm https://chatgpt.com/codex/install.ps1 \| iex` | `codex --version` |
| Claude Code | `curl -fsSL https://claude.ai/install.sh \| bash` | `irm https://claude.ai/install.ps1 \| iex` | `claude --version` |
| Zotero | download from zotero.org, or `brew install --cask zotero` | `winget install --id DigitalScholar.Zotero -e` | `status` shows its version |
| Quarto | download from quarto.org, or `brew install --cask quarto` | `winget install --id Posit.Quarto -e` | `quarto --version`, `quarto pandoc --version` |

- Use Homebrew or winget only if already present. If a company tool manages
  the app (Jamf, Intune), let that tool update it.
- Open a new terminal after installing, so that the new program is found.
- **Sign-in** to Codex or Claude Code is mine to do.
- **Repair:** if a program is present but does not start, reinstall it from
  the same source it came from. Do not add a second copy.

**Do not upgrade Zotero to a new major version as part of a repair.** First
compare the installed plugins with it (see "Zotero plugins"). A plugin that
does not support the new version is switched off by Zotero. On 2026-12-23
Better BibTeX supported Zotero 11, and Better Notes did not. Writing needs
Zotero 10 or newer; reading works from Zotero 7.

A company tool may upgrade Zotero by itself. When `status` shows another
major version than before, check the plugins again and repeat the short live
check of `acceptance.md`. Do not go back to the older version.

## Skill links (part 5)

From the repository: `./install.sh --dry-run --agents claude,codex`, read
the list, then the same without `--dry-run`. Claude Code reads
`~/.claude/skills`, Codex reads `~/.agents/skills`. `status` must show each
skill as `linked`, which means it points to this very repository.

**Windows:** in Git Bash, `ln -s` may silently make a copy. Turn on Windows
Developer Mode and run `export MSYS=winsymlinks:nativestrict` before
`./install.sh`. If links are not allowed, make a junction (a folder link
that needs no special rights) for each skill in PowerShell:
`New-Item -ItemType Junction -Path "$HOME\.claude\skills\<name>" -Target "<repo>\skills\<name>"`,
and the same under `$HOME\.agents\skills`. If `status` says `another copy`,
it is a copy: move it to a backup folder and make the link.

**Plain words in Codex.** By default Codex shows its model only the names of
the skills, not their descriptions. A strong model still opens the right
one. A small model or a low effort often starts working without any skill.
Typing the name, for example `$raca-zotero`, always works. If I want plain
words to work with every model, offer to add this note to my own Codex
instructions (`~/.codex/AGENTS.md`; follow the link if it is one). Show me
the text and wait for my yes, because it is my file. Put it near the top: in
the middle of a long file a small model skips it. Claude Code may read the
same file, so keep the sentence about the Skill tool. Then try a few plain
requests in new sessions, because a note that is present may still not work:

```markdown
## Research skills
Before the first tool call or command of one of these jobs, open the skill
and follow it, also when I do not name it and when a Zotero tool is already at
hand. Use your Skill tool; if you have none, read
`~/.agents/skills/<skill>/SKILL.md`.
- a record in my Zotero library: raca-zotero
- what several sources say: raca-literature-review
- whether citations are right or support the text: raca-citation-audit
- writing or rendering a paper with citations: raca-research-writing
- installing, checking or repairing the Zotero connection: raca-zotero-setup
```

**OpenAI's Zotero plugin in Codex.** It answers the same requests as these
skills. If I choose to switch it off, copy `~/.codex/config.toml` to a private
place, then add the lines below and run `status` in a new session. The plugin
stays installed; removing the lines switches it on again. The switch works
only in the saved file, not as a `-c` option of one run.

```toml
[plugins."zotero@openai-curated-remote"]
enabled = false
```

## Local access (part 7)

`status` says `access off` when Zotero refuses other programs. Ask me to
click, and give the whole way, because the box is easy to miss:

1. With Zotero in front: **Zotero > Settings** in the menu bar at the top of
   the screen, on some computers called Preferences, or press Command and
   comma (Windows: Edit > Settings).
2. In the list on the left, **Advanced**. It is Zotero's own page, not the
   page of Better BibTeX or another plugin.
3. In the first group, **Miscellaneous**, tick **Allow other applications on
   this computer to communicate with Zotero**.

If I cannot find it, tell me to type `communicate` in the search box of the
Settings window. Zotero in another language shows these words translated.
If the box is grey, the button **Enable and Restart** is under it. Checked
in the files of Zotero 11.

Say what it means: any program on this computer can then read the library
without asking. Do not change Zotero's settings files to skip the click.

## Library backup (part 8)

Look for one that covers Zotero's data folder (Settings > Advanced > Files
and Folders shows it): Time Machine, File History or a manual copy. If
there is none from the last week, ask me to close Zotero, copy the whole
data folder to another place, and open Zotero again. Never copy the folder
while Zotero is open. Zotero's own `zotero.sqlite.bak` is a daily copy of
the records without the PDF files: enough before a small marked test, not
before a bulk change.

## Pyzotero (part 9)

Tested: 1.18.0. Check the current release and its notes at
pypi.org/project/pyzotero. Take the newest stable version, unless its notes
list a break that touches these tools; then keep the tested one.

```bash
uv tool install "pyzotero[cli,mcp]==<version>"
pyzotero --version && pyzotero test
```

If the command is not found, run `uv tool update-shell` and open a new
terminal. The registered connection uses the full path, so it does not
depend on this. Several packages have similar names, for example
`zotero-mcp-server`. They are other projects: do not install them.

**After an update** compare `zotero_env.py tools -- <full path>
--enable-writes` with `providers.json` and correct that file if a name
changed. **Repair:** `uv tool install --force` with the same version.

## Permission to write (part 10)

Skip this for reading only, or when `status` shows `write key stored True`.
Tell me first: a window opens in Zotero. **Always Allow** stores a key on
this computer that lets agents change every library I can edit, group
libraries included. **Allow** covers one change only. Then run:

```bash
pyzotero authorize --app-name "Pyzotero for local research" > /dev/null
```

Keep `> /dev/null`: the command prints the key, and it must never reach a
chat or a log. Afterwards `status` must show the key as stored. Never open
the key file. To take the permission back: Zotero > Settings > Advanced >
Clear Write Authorizations.

## Both connections (part 11)

`zotero_env.py switch pyzotero` registers the server for all projects in both
clients with its full path, blocks `merge_items` in both, starts it, and
checks that both clients have the same writer. It leaves every other
setting alone. It needs the `claude` command, because Claude Code rewrites
its own settings file while it runs. If one client is missing, say so
and finish after installing it.

## Zotero plugins (parts 12 and 15)

A plugin is a `.xpi` file from the project's GitHub release page. Take the
release marked "Latest", never a pre-release.

1. Check it before installing. The file is a zip; its `manifest.json` has
   `strict_min_version` and `strict_max_version` for Zotero. Compare the
   file's SHA-256 with the one GitHub shows for the release:
   `gh release view <tag> -R <owner/repo> --json assets`.
2. Ask me to install it: **Zotero > Tools > Plugins > gear icon > Install
   Plugin From File**, choose the file, restart Zotero if it asks.
3. `status` must show the plugin as active.

- **Better BibTeX:** if already installed, leave its version, its key
  formula and all keys alone. On a first install, keep the defaults and
  decline any offer to regenerate keys. Its automatic export settings are
  in `project-export.md`.
- **Better Notes:** optional. Leave its two-way sync with a folder off until
  I choose a folder, and never point it at a manuscript. If it does not
  support my Zotero version, report "optional, not compatible" and go on.
- **Repair:** a plugin that turned inactive after a Zotero update usually
  needs its newer release. If none exists, say which feature is lost.

## `quarto-authoring` skill (part 14)

Written by Posit. Install only this skill, outside this repository. If both
clients already have it, keep it.

```bash
npx skills add posit-dev/skills --skill quarto-authoring --agent claude-code --agent codex --global
```

If `npx` is missing or refused, use Git. Copy the folder
`quarto/quarto-authoring` of `https://github.com/posit-dev/skills` to
`~/.agents/skills/quarto-authoring`, link it into `~/.claude/skills`, and
note the commit used:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/posit-dev/skills "<temporary folder>"
git -C "<temporary folder>" sparse-checkout set quarto/quarto-authoring
```

Check: `SKILL.md` and its `references/` folder exist in both places.
