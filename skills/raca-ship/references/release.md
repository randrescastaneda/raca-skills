# Push, version, release and install

Used by the main route, and by the PR route after a merge when the project
publishes versions. The project's own release checklist wins over this file.

## 1. Choose the version

Find where the version lives. It can be in one file (`DESCRIPTION`,
`pyproject.toml`, `package.json`, `VERSION`, a Stata `.pkg` or `.ado`
header), in several files that must agree, or only in git tags. Search for
the current number to find every place.

Compare the code with the latest version tag, and decide from what changed
for the user. Commit messages only help to understand the intention.

| Change for the user | Number that goes up |
|---|---|
| Something that worked before now breaks or is gone | Major (first) |
| Something new, and the old uses still work | Minor (middle) |
| A fix, faster code, or only documentation | Patch (last) |

- With several kinds of change, the biggest one decides.
- Below 1.0.0, follow what the project did before for breaking changes.
- An R development version such as 1.2.0.9000 loses its last part.
- If the project has no version at all, say so and propose either starting
  one or leaving it out. Do not invent one without my "go".
- If the file and the latest tag disagree, find out why before choosing.

## 2. Commit and push

1. Change the version in every place it lives, and give the changelog entry
   its number and date. Make this the last commit.
2. Run the project's checks once more on exactly what will be pushed.
3. Push to the main branch. If GitHub refuses because it has newer commits,
   bring them in, run the checks again and push. Never force it.
4. Wait for GitHub's checks on that commit. If one fails, fix the cause
   with a new commit. Tag only a commit whose checks passed, because a
   published version should be one that works.

## 3. Tag and release

1. Create the tag in the style of the earlier ones, usually an annotated
   `vX.Y.Z`, on the commit that passed. Push only that tag.
2. If earlier versions have GitHub releases, create one with notes in the
   same shape. Say what changed for the user, what they must do, and what
   was tested. State what was not tested.
3. Never move or reuse a published tag. If a release is wrong, publish a
   new patch version.

## 4. Install on this computer

Only when the project is something that gets installed.

1. Use the install command in the project's documentation. If there is
   none, use the usual one for its kind and offer to document it.
2. Ask the installed program for its version, and compare it with the new
   one. "The command ran" is not proof.
3. If a running app or session must restart to see it, tell me.

Then return to Step 6 in `SKILL.md`.
