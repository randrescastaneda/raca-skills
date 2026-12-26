# raca-skills

My own agent skills, written for my work and my ideas. This repo is
**public**: keep private details out of every file and commit.

## Rules

- Every skill folder starts with `raca-`. The folder name and the `name:`
  line in its `SKILL.md` must match.
- One skill, one folder: `skills/raca-<name>/SKILL.md`.
- This repo is the only master copy. Agent folders hold links to it.

## Skills

| Skill | What it does |
|---|---|
| `raca-explain` | Explains the last step in plain words, asks what was unclear, and learns style rules from the answers. |
| `raca-code-story` | Explains code (R, Python, Stata, Quarto) as a short, clear story in three levels: a one-screen first read, then deeper only where asked. Can add the story as comments to a copy, with a safety check. Runs only when you type its name (`/raca-code-story` in Claude Code). |
| `raca-review-loop` | Reviews a document, plan or strategy (one file, several files or a folder) in rounds against criteria agreed first. Fresh reviewers on different models revise working copies; a report lists every change with its reason and a recommendation. Runs only when you type its name (`/raca-review-loop` in Claude Code). |
| `raca-process-review` | Reviews a project, or the part or stage you name, for creeping complexity (dead code, duplicates, too many agent rules, checks and review steps, parts that no longer fit the roadmap). Parallel reviewers read, a checker challenges each removal, and you get a report of numbered items first. You choose which items to apply, on a new branch; typing "apply all" skips the choice. Can remind you in Claude Code when the next review is due. Runs only when you type its name (`/raca-process-review` in Claude Code). |
| `raca-handoff` | When Claude Code or Codex runs low on its usage limit, it hands work to the other agent. Name the work, or let it propose tasks; settled work goes into self-contained briefs (steps, a check per step, allowed files, decisions already made), and independent tasks can run in parallel, each on its own branch and working copy. Status reads the logs; review judges each step and offers to fix, send a round two, or merge on your OK. Runs only when you type its name (`/raca-handoff` in Claude Code). |
| `raca-model-fit` | Tests which model and effort level fit each kind of work in your project. Builds realistic tasks (often replays of past commits) with detailed briefs, runs them on the newest Haiku, Sonnet and Opus (or a version you name) at each model's own default effort in separate copies, can check whether a pass still holds at low effort, and retries failures at high effort before a bigger model. Blind judges grade each output against a checklist fixed in advance. In a tool with both Claude and Codex (such as T3 Code), can add the Codex models, with one blind judge from each provider, and gives the cheapest fit per provider. Writes the routing table that `raca-dispatch` reads. Costs many tokens; shows an estimate first. Runs only when you type its name (`/raca-model-fit` in Claude Code). |
| `raca-dispatch` | When the main session splits big work among helper agents, writes a tight brief for each part and picks the cheapest model and effort that fits, from the project's routing table or a short score (effort never starts below the model's default except where the table was tested). Reviews against the brief's checks, adding a hidden-error reviewer for high-risk parts, steps up only on failure (effort first, then model), and logs results to tune the routing. In a tool with both Claude and Codex (such as T3 Code), the helper comes from the other provider than the main session, so each checks the other's work. Before any helper starts, it shows the plan (worker, effort, reason, reviewer and a flag where you should look) and waits for your OK; you can change a row in a few words. Standing model preferences in your own instructions (for example, the coordinator never starts its own model) change the pick but not the safety rules, and the plan says when the original model is still advised. GitHub Copilot models run only when you name them, marked untested. Always looks up the newest version of each model, so a release needs no change here; name a version to use another. On trial: runs only when you type its name (`/raca-dispatch` in Claude Code) until a comparison shows it saves tokens or time; after that, the plan is one rule in the global CLAUDE.md pointing to it, not a per-project setting. |
| `raca-coordinate` | Lets short agent sessions move a project forward by themselves, within limits you approve. Setup reads the project and proposes an agreement: what agents decide alone, what needs an independent check, what is always yours. Then each session, started by a timer or by "continue the project", reads a one-page state file, claims one task, does and checks it, and writes down what the next one needs. Questions wait with a number while other work goes on, and one report covers everything. A small script gives each task to one session only, keeps the pause and your answers, and gives out no work if the agreement is not the text you approved. If you allow it there, sessions start helpers through `raca-dispatch`. Works in T3 Code, Claude Code and Codex; without a timer you start each session. Creates no schedule without your yes. Setup runs only when you type its name (`/raca-coordinate` in Claude Code). |
| `raca-ship` | Ships a finished change with one approval. Shows a short plan (commits in logical stages, documentation, version, release, install), waits for your "go", then does it all. Pushes straight to main, or opens a clear pull request, fixes failing checks and says whether it is ready to merge; the project's own rules decide which. Always updates the documentation. Leaves other sessions' changes alone, and ends by proving that the local copy and GitHub match and the folder is clean. `sync` brings both together after a merge. Agents can offer it when a change is finished. |
| `raca-zotero-setup` | Installs, checks, repairs, switches and rolls back the Zotero research setup for Codex and Claude Code: Pyzotero, Better BibTeX, Quarto and one shared connection. A script changes both agents together, tests them, and restores the old settings if a test fails. One provider may write; merging and permanent deletion stay blocked. |
| `raca-zotero` | Finds, reads, adds, files, tags and tidies records in your Zotero library and your group libraries. A project can have a group as its library. Searches before it adds, keeps other collections and tags, reads each record again after a change, and tells you what Zotero changed by itself. |
| `raca-literature-review` | Answers a question from several sources, starting in Zotero: a quick scan, a focused review or a structured one. Gives an evidence table, the disagreements and the gaps, and says what was not read. Imports nothing without asking. |
| `raca-citation-audit` | Checks a draft: does every citation find its entry, and does the source support the claim? Gives a verdict, a page and the smallest fix for each claim. Read-only unless you ask for fixes. |
| `raca-research-writing` | Sets up a paper or book in Quarto or Pandoc Markdown, drafts and revises from verified evidence, uses only citation keys that exist, renders and reads the warnings. |
| `raca-new-skill` | Creates or changes a raca- skill in this repo: sets the name and place, uses the agent's own skill creator, then checks and installs it. |

## Install

```bash
./install.sh --dry-run   # see what will happen
./install.sh             # link the skills into every agent
```

This links each skill into:

| Agent | Folder |
|---|---|
| Claude Code | `~/.claude/skills` |
| Codex | `~/.agents/skills` |
| Kilo Code | `~/.kilo/skills` |
| Posit Assistant | `~/.posit/assistant/skills` |
| GitHub Copilot | reads the Codex folder, `~/.agents/skills` |

After `git pull`, every agent has the new version of each linked skill at
once. If the pull brings a newly added skill, run `./install.sh` again to
link it.

## Research with Zotero

Five skills work together: `raca-zotero-setup`, `raca-zotero`,
`raca-literature-review`, `raca-citation-audit` and `raca-research-writing`.
They support Codex and Claude Code.

**Linking is not installing.** `./install.sh` only links instructions. It
installs no program and never touches Zotero. The programs come from
`raca-zotero-setup`, when you ask for it.

### A new computer

You need Git, Bash and one agent that works. On Windows, use Git Bash and
read "Skill links" in `skills/raca-zotero-setup/references/install.md` first.
Then open a new session and type the request:

```bash
git clone https://github.com/randrescastaneda/raca-skills.git
cd raca-skills
./install.sh --agents claude,codex
```

| Codex | Claude Code | What it does |
|---|---|---|
| `$raca-zotero-setup install` | `/raca-zotero-setup install` | Installs and connects what is missing, for both agents |
| `$raca-zotero-setup status` | `/raca-zotero-setup status` | Checks everything, changes nothing |
| `$raca-zotero status` | `/raca-zotero status` | Checks only the connection to the library |

The words after the name are a request to the agent, not a terminal command.
A few clicks stay with you: signing in, Zotero's setting for other programs,
its approval window, and installing a plugin.

### An ordinary day

1. `/raca-zotero add 10.1234/example.2020 to Papers/Methods`
2. `/raca-literature-review compare two poverty measures in the Methods collection`
3. `/raca-research-writing draft and render a methods section from the evidence table`
4. `/raca-citation-audit audit evidence in paper.qmd without editing`

In Codex, type `$` instead of `/`. Plain requests also work, but a small model
or a low effort in Codex often misses them. Then type the name, or ask
`$raca-zotero-setup` for its short note on plain words.

Agents can also read and change your Zotero group libraries: name the group in
the request, or say once "use the group Survey Team in this project". The other
members see every change after Zotero syncs, so the agent shows the old and new
values. Merging, the trash and permanent deletion stay with you, in Zotero.

### If something breaks

`/raca-zotero-setup repair` replaces only the broken part.
`/raca-zotero-setup rollback` puts the previous connection back. Neither
changes your library.

### Which program connects to Zotero

| Mode | Reads | Writes | Status |
|---|---|---|---|
| `pyzotero` | Pyzotero | Pyzotero | Default |
| `hybrid` | Pyzotero and Zotero's own server | one of them | Prepared, tested only with a pretend server |
| `official` | Zotero's own server | Zotero's own server | Waits for a stable Zotero release that includes it |

`/raca-zotero-setup check official` looks at the current state. The skills do
not depend on the mode.

## Check

```bash
./check.sh   # tests the rules in AGENTS.md and builds the catalog
```

## License

[MIT](LICENSE). Anyone may use, change and share these skills if they keep
the copyright notice.

## Public skill catalog

The [skill catalog](https://randrescastaneda.github.io/raca-skills/) documents
the collection with copyable examples. GitHub Actions builds it on pull
requests and publishes it to GitHub Pages on pushes to `main` and when a
release is published. The build reads the latest stable `vX.Y.Z` tag reachable
from the checked-out commit. A skill and its public guide share that release
when the reviewed guide matches the tag. Changes appear as **Unreleased**
until tagged. Without tags the site shows the skill revision instead.

[Project scenarios](https://randrescastaneda.github.io/raca-skills/scenarios/)
combine skills in short, worked projects. To add one, append an entry to
`site/scenarios.json`. Keep its slug stable. Give each step the skill folder
name, a heading, the reason for the step and a prompt without the invocation.
Show how one result informs the next decision. Use `sample` for an illustrative
result or pipe table, and `followup` for a second invocation of the same skill.
The build supplies agent syntax, versions, topic filters and links in both
directions. It checks that each scenario combines at least two known skills
with a common coding agent. Review the narrative when a skill changes behavior.

The catalog reads every reviewed guide at build time. A new skill gets
its own page, search entries, example links, and category filter automatically.
No changes to the template or the deployment workflow are needed.

For each new or changed skill:

1. Create or update `skills/raca-<name>/references/public-guide.json`. Use an
   existing guide for the shape. List each supported mode, trigger, argument,
   and meaningful branch in `options`. Keep `summary` to one short sentence
   for the card. The optional `icon` uses a key from `ICONS` in `site/build.py`
   and defaults to a box. The first example opens by default. Append new
   examples to keep existing `#example-N` links stable.
2. Add at least one example for every option. Give each example a prompt,
   the expected result, and the corresponding option IDs in `covers`.
   Use fictional inputs and public-safe details. For a skill that runs only
   when typed, start every prompt with `/raca-<name>` and put a short
   follow-up in the example's `then` field. Only the initial command changes
   with the coding agent. Use `group` for a topic, `reply` for a sample
   response before `then`, and `sample` for the final illustrative response.
   Consecutive pipe-delimited rows render as a table with the first row as
   headers. Plain text and older examples still work.
   For limited support, set `agents` on the guide (an array) or `requires`
   on an example (one key). The keys are `codex`, `claude`, `copilot`, and
   `other`. The last option uses plain language and may require manual
   skill selection in the agent.
3. Compare the guide with `SKILL.md` and its supporting files, then record
   the review with `python3 site/build.py --review raca-<name>`.

`./check.sh` builds the catalog into `dist/`. It fails if a guide is
missing, an option has no example, or the skill changed after the recorded
review. The Pages artifact contains only the rendered guides and site assets.
It excludes raw skill instructions and reference files.

To preview from the repository root, run `python3 -m http.server 8000 --directory dist`.
For initial deployment, set **Settings → Pages → Build and deployment →
Source** to **GitHub Actions**, then run **Skill catalog** from **Actions**.
