# Connect a paper or book to a Zotero collection

Result: a bibliography file inside the project that Better BibTeX rewrites
by itself whenever the collection changes.

**One owner.** The export owns that file. Agents, citation helpers and
editors never write to it: the next export would erase their changes. To
correct an entry, edit the record in Zotero, wait for the export and check.

## 1. Look before changing

- Find the project settings: `_quarto.yml`, the YAML header of each
  document, bibliographies set in single chapters, and every `.bib`, `.json`
  or `.yaml` they name. `quarto inspect <file>` shows what really applies.
- List the keys the text already cites, with
  `raca-citation-audit/references/check_keys.py`.
- Is there already an automatic export? Ask me to look at Zotero >
  Settings > Better BibTeX > Automatic export. If one writes this file, keep it.

**An existing bibliography is never overwritten.** Export to a new file next
to it, for example `references-zotero.bib`, then compare: entries only in the
old file, entries only in the new one, and the same work under two keys. Add
the missing records to Zotero (search first), settle the keys with me, and
only then point the project to the new file. Keep the old file until the
paper renders the same.

## 2. Choose

| Choice | Default |
|---|---|
| Collection | one per paper; one shared collection for a book whose chapters form one work |
| File | `references.bib` in the project root |
| Format | Better BibTeX; Better BibLaTeX only if the project already uses it |
| Keys | the ones Better BibTeX shows today; never regenerate them for a project |

Save the choices in `.raca-research.yml` in the project root. Only relative
paths and no private details, because it may be shared:

```yaml
library: personal          # or a group's full name; also used by raca-zotero
collection: Papers/Poverty lines
bibliography: references.bib
format: Better BibTeX
exporter: one computer     # see "Git and several computers"
```

## 3. Keep private details out

An entry for a record with a PDF gets a `file` field with the path on my
computer. Tell Better BibTeX to leave it out **for this project only**, so
that my other exports stay as they are:

1. Once per computer, ask me to open Zotero > Settings > Advanced > Config
   Editor, look for `better-bibtex.preferencesOverride` and set it to
   `bbt-export.json`.
2. In the folder of the bibliography, create `bbt-export.json`:

   ```json
   {"override": {"preferences": {"skipFields": "file,annotation"}}}
   ```

Skip this when no record in the collection has a file. After each first
export, look for `file =`, a home folder or private notes in the result.

## 4. Create the export

The collection must exist and hold at least one record. Ask me to click, with
the real names: **right-click the collection > Export Collection > Format:
Better BibTeX > tick Keep updated > leave Export Notes and Export Files
unticked > OK > choose the file.**

Or, if I agree, use Better BibTeX's own local interface. It creates the
collection if the path is misspelled, so confirm the path first:

```bash
curl -s http://127.0.0.1:23119/better-bibtex/json-rpc -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"autoexport.add","params":["//Papers/Poverty lines","Better BibTeX","<full path>/references.bib"]}'
```

`//` means my personal library. For a group, use the clicks above. This interface does not ask for Zotero's
permission to write. Use it only for `api.ready`, `item.citationkey` and
`autoexport.add`. Never use its other methods to change the library, clear a
collection or regenerate keys.

## 5. Prove that it refreshes

A single export is not enough. Make one harmless change to a record that I
approve or that is test data, for example a corrected page range. Wait up to 60 seconds, checking the file every
2 seconds: Better BibTeX waits about 5 seconds by default, or until the
computer is idle if I set it so. The file must show the change. If it does
not:

- Settings > Better BibTeX > Automatic export: is it paused or in error?
- Does the export watch only this collection, while the record sits in a
  subcollection?
- Is the file open or locked, or did the folder move?

## 6. Git and several computers

- The project must render without Zotero, so keep the bibliography under
  version control.
- Only one computer exports into a given working copy. Two exporters with
  different settings rewrite each other's file.
- Better BibTeX pushes to GitHub by itself if the project has the Git setting
  `zotero.betterbibtex.push`. Check it is off:
  `git config --get zotero.betterbibtex.push`.
- Before a commit, read the bibliography's changes for private fields.
