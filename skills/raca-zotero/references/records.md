# Adding records

## Which path

| I give | Job | Check afterwards |
|---|---|---|
| DOI, arXiv number | `add-identifier` with `if_exists="file"` when I name a collection, otherwise `"skip"` (always `"skip"` in a group) | type, authors, year; is it the version I meant? |
| ISBN | `add-identifier`, same setting | edition, publisher, all authors; library catalogs are often incomplete |
| BibTeX | `import`, format `bibtex` | `droppedFields`; the citation key (below) |
| CSL JSON | `import`, format `csljson` | `droppedFields` |
| RIS | no tool here reads it | save it as a file and ask me to use Zotero > File > Import. Do not convert it by hand without saying so |
| Only a title, a web page or a PDF | find the DOI or ISBN first; else by hand | every field against the source |
| By hand | `item-fields` for the type, search, then `create` | `create` does not look for duplicates, so search first |

A lookup that finds nothing is not a reason to invent a record. Say which
service was asked, and offer to add it by hand from the title page.

## Records by hand

Take each field from the source itself (title page, report cover, dataset
page) and tell me which source was used. Leave a field empty rather than
guess.

| Type | Zotero type | Do not forget |
|---|---|---|
| Book | `book` | edition, place, publisher, ISBN, translator, original year in Extra |
| Chapter | `bookSection` | book title, editors, pages |
| Dataset | `dataset` | version, repository, DOI, date of access |
| Working paper, policy report | `report` | institution, series, number, link |
| Preprint | `preprint` | archive, number, version date |
| Thesis | `thesis` | university, type |

## The same work, or another one?

- **Same record:** same DOI or ISBN; or same authors, title, year and type.
  File it.
- **Another version:** working paper and article, preprint and article,
  first and second edition, original and translation. Keep both records.
  Suggest the published version for citing unless I cite text that changed.
- **Not sure:** same title but other year, type or authors. Show both and ask.
- An ISBN belongs to one format of one edition, so paperback and hardback
  differ. That alone is not a second work: ask.

## Copy a record to another library

For "put this one in the group too". A key belongs to one library, so the copy
is a new record there.

1. Search the other library first, as always: `create` does not look for
   duplicates.
2. Read the record with `get-item`, and `create` it in the other library with
   the same `itemType`, `creators` and fields from `data`. Leave out `key`,
   `version`, `dateAdded`, `dateModified`, `collections`, `relations` and
   `tags`. Keep `citationKey`, so that a paper can cite either copy. Do not copy
   through BibTeX: it turns reports and web pages into other types.
3. Tags, notes, highlights and PDFs stay behind. Say so, and copy one only if I
   ask: in a group everybody sees it. From `extra` copy only lines that identify
   the work, such as a DOI or the original year. Leave the rest out and say so.

To move a record, copy it, check the copy, and ask me to delete the original.

## Citation keys

- Better BibTeX makes a key for a new record. Leave it.
- A BibTeX import **fixes the entry's own key** on the record. Good when a
  paper already cites that key; otherwise the library fills with foreign
  keys. If I do not say, ask once: keep the key, or let Better BibTeX make
  one (then leave the key out: import CSL JSON instead).
- Never change the key of a record that a paper may cite.
- Two records with one key: report both. Do not repair it silently.

## Notes and files

- Notes made by an agent start with who wrote them and when, such as
  "Summary by an AI agent, 2026-05-04", so I do not mistake them for mine.
- `attach` needs the full path, and copies the file into Zotero. It syncs if
  file sync is on.
- Text for `source-text` comes from the attachment, so ask `children` first
  for the attachment's key. No text often means a scan without text
  recognition: say so.
