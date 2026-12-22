---
name: raca-ship
description: Ship a finished git change. Commit in logical stages, update the documentation, push, then version, release and install, or open a clear pull request with passing checks. Ends with local and GitHub synced. Use when a feature or fix is finished, or I say ship, commit and push, open a PR, or sync. Not for unfinished work.
---

# Ship a finished change

I give the same instructions every time a change is finished. This skill
holds them, so I only have to approve one plan. "I" and "me" mean the owner
of the project. "The agent" means the AI that runs this skill.

Use simple words. Say why before each step.

## How it runs

1. Look, without changing anything (Step 1).
2. Show me one short plan and wait for my "go" (Step 2).
3. Do everything in the plan without asking again (Steps 3 to 5).
4. Prove that it is finished (Step 6).

One "go" covers exactly what the plan says, in this project, this time. If
the message that started the skill already says "go", show the plan and
continue without waiting.

What I may type after the name:
- nothing: ship the change that was just finished.
- `sync`: only bring the local copy and GitHub together, for example after
  a colleague merged my pull request. Go to "Sync after a merge".
- words such as "as a PR", "no release" or "minor": they win over the
  agent's own choice.

Only the main session runs this skill. A helper reports its finished work
to the main session and never pushes.

## Step 1: Look

Read the project's own rules first (`AGENTS.md`, `CLAUDE.md`,
`CONTRIBUTING.md`, a release checklist). They win over this skill.

Then find out:

1. **Is it finished?** Run the project's own tests and checks. If one
   fails, stop and fix the cause, or tell me. Do not plan a release of
   something that fails.
2. **Which changes are ours?** Compare `git status` with what this session
   changed. Another session or I may be editing the same folder, so any
   other changed file is not ours: leave it alone and name it in the plan.
   If one file mixes both, ask me.
3. **Is anything unsafe to publish?** Read the full diff for passwords,
   keys, personal paths, confidential data and large data files. On a
   public repository everybody can read every pushed version, forever.
4. **Is GitHub ahead?** Run `git fetch` and compare. If GitHub has newer
   commits, include in the plan how to bring them in first.
5. **Which documentation describes this change?** See Step 3.

### Choose the route

There are two routes: **main** (push straight to the main branch) and **PR**
(open a pull request). Use the first line that applies:

1. What I said this time.
2. The project's written rules, such as a line `Ship route: main`.
3. A pull request already exists for this branch: PR. Update that one and
   do not open a second one.
4. Somebody else can push, the main branch is protected, or the repository
   is not mine: PR.
5. Only I can push: do what the latest changes did (see `git log
   --first-parent`), and offer in the plan to record that route.

To see who can push:

```bash
gh api "repos/{owner}/{repo}/collaborators" --paginate --jq '.[] | select(.permissions.push) | .login'
```

If GitHub refuses to answer, treat the project as shared. Do not count
commit authors: one person often appears under several emails.

## Step 2: Show the plan

Use this shape. Leave out a row only when it cannot apply, and say why in
one line below the table.

| Step | What the agent will do |
|---|---|
| Commits | 1. "message" (files). 2. "message" (files) |
| Documentation | Each file and what changes in it |
| Route | Main or PR, and why |
| Version | Old to new, and why patch, minor or major |
| Release | Tag and release notes, or none |
| Install | The command, or "nothing to install" |
| Merge | Only for the PR route: who merges, and when |
| Left alone | Changed files that are not ours |

Below the table, say in one or two lines what cannot be fully undone. A
pushed commit or release can be corrected, but others may already have it.
End with: `Reply "go", or tell me what to change.`

After "go", ask again only if something falls outside the plan: a fix would
change how the product behaves, the version or route must change, files
clash with somebody else's work, or a check still fails after three real
attempts.

## Step 3: Update the documentation

This step always happens, in both routes. A change is not finished while
its documentation describes the old behavior.

1. List what a user would notice: new or renamed functions, options,
   commands, files, outputs, defaults, install steps.
2. Search the whole project for each of those names and for the old
   behavior: README, help pages, website, examples, install guide, and
   comments that are turned into help pages.
3. Update every place that is now wrong or incomplete. If a tool generates
   the pages, change the source and run the tool. Never edit its output.
4. Add an entry to the changelog (`NEWS.md`, `CHANGELOG.md` or similar) if
   the project has one. If it has none, the release notes or the pull
   request carry the record.

If the pages are already right, the plan names the pages that were read and
says why they still hold. "No documentation needed" without that list is
not an answer.

## Step 4: Commit in logical stages

- One commit does one job, such as a fix, a new feature with its tests, or
  a clean-up. Someone reading the history can follow it in order, and the
  project works after each commit.
- Documentation goes with the change it describes, or right after it.
- Add files by name. Never use `git add -A` or `git add .`, because they
  also pick up other people's work.
- Follow the message style of the latest commits. Say what changed for the
  user, not which files moved.
- Check `git diff --cached --stat` before every commit.

## Step 5: Follow the route

- **Main:** read `references/release.md` and follow it.
- **PR:** read `references/pull-request.md` and follow it. If the project
  also publishes versions, use `references/release.md` as that file says.

## Step 6: Prove it is finished

Run the checks again at the end. Do not rely on an earlier result.

```bash
git fetch --prune --tags
git status --short --branch
git rev-list --left-right --count HEAD...@{u}   # 0 0 means in sync
```

Report, in this order:
1. One sentence: what is now published or waiting for review, with links.
2. The commits, the version, and the documentation that changed.
3. GitHub checks: passed, failed or none exist. If none exist, say so.
4. In sync or not, and which branch the project is on.
5. Folder clean or not. If not, list every leftover file, say where it
   probably came from, and ask what I want. Do not delete, stash, commit or
   ignore it for me.

If a step failed or was skipped, say so first.

## Sync after a merge

1. Confirm on GitHub that the pull request was merged. If it was not, say
   what it is waiting for and stop. Without a pull request, skip 1 and 4.
2. If the folder has unsaved changes, list them and ask before you switch
   branches.
3. Switch to the main branch and run `git pull --ff-only`. If that is
   refused, the two copies went different ways: show me both sides and stop.
4. Remove the local branch only if its last commit equals the pull
   request's `headRefOid` on GitHub. Then `git branch -D` is safe, even if
   git says "not fully merged": GitHub may have joined the commits into one.
   Leave other branches and other working copies alone.
5. If the project publishes versions and this merge completes one, offer
   the release in `references/release.md`.
6. Finish with Step 6.

## Limits

- Never force-push, rewrite pushed commits, or skip a failing check.
- Never weaken or remove a test to make it pass.
- Never change who can see the repository or its settings.
- Publish to a package registry (CRAN, PyPI, npm, SSC) only if I ask for it
  by name. If a tag starts such a publication, warn me in the plan.

## Outside calls

This skill calls GitHub. Its limits are per account and are shared with
every other app and agent that I use there.

- The main session makes all the calls. Read once and reuse the answer,
  then read again right before and after a write.
- Wait for checks with one watcher, or with the host app's own way of
  waiting. Do not ask GitHub again every few seconds.
- If GitHub refuses because of a limit, stop, keep the finished local work
  and tell me when it resets. Do not switch accounts.
- After an interrupted push, pull request, tag or release, look whether it
  already exists before you try again, so that nothing is made twice.
