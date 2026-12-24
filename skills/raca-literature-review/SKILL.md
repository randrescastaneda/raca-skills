---
name: raca-literature-review
description: Find, screen, compare and synthesize literature around a question, starting from my Zotero library. Use when I ask what the research says, for a literature review, or to compare studies, methods or arguments. Not for looking up or filing one record, auditing the citations of a draft, or polishing final prose.
---

# Review literature around a question

I am an economist, not a software engineer. Use simple words. "I" and "me"
mean the person who asked. "The agent" means the AI that runs this skill.

The rules for reaching the library, missing parts, privacy, language and
outside calls belong to the neighbor skill `raca-zotero`. Read them first:

```bash
cat "<folder of this SKILL.md>/../raca-zotero/references/shared-rules.md"
```

## Step 1: Turn the question into a plan

Choose the depth from my words. If unclear, use the focused review.

| Depth | For | Stops when | Result |
|---|---|---|---|
| Quick scan | "what do I have on…" | the 5 to 10 closest sources in Zotero are read | short answer and a small table |
| Focused review (default) | one theme or comparison | new sources stop adding arguments or findings | table, synthesis, gaps |
| Structured review | must be repeatable | every hit of the fixed searches is screened | the above, plus search record and counts |

Write in a few lines: the question; what counts as evidence; search words
with synonyms, also in the other languages of the field; what is in and out
(years, places, methods, types); and the stopping point. Continue without
waiting, except for a structured review: there I approve this plan first,
because changing it later spoils the count.

## Step 2: Search

1. **Zotero first.** If I name a collection, list all its records (`search`
   with only `collection`) and screen every one: search words miss sources
   that use other terms. Use search words for a collection of more than 50
   records, and in the whole library if that is useful. Run each with
   `fulltext=true`, because a plain search sees only title, author and year.
   Read all pages.
2. **Outside only if I ask, or after I agree.** Say what will be sent and
   where (Semantic Scholar gets the search words or a DOI). Following
   citations backward and forward from the two or three central sources often
   finds more than new search words.
3. Record every search: source, date, words, filters, pages read, hits.

If Zotero does not answer, work from the files I gave and say that the
library was not searched.

## Step 3: Screen

- Join duplicates into one study, but note its versions (working paper,
  article) and which one was read. Results can change between versions.
- First screen by title and abstract, then by text. A search result never
  shows the abstract, so **open every candidate with `get-item`**, also one
  without a file. Then use `children`, and `source-text` with the key of the
  PDF that `children` listed. The item's own key always answers "Not found".
  If the PDF's key does too, go on as the shared rules say in "Read a source".
- For a structured review keep the count at each step and the reason for each
  exclusion.
- Mark the access level of each source: **full text**, **passages**,
  **abstract only** or **title only** (only after `get-item` showed no
  abstract). A title is not evidence for a finding.
  An abstract supports only what the abstract says.

## Step 4: Read and fill the table

Use the columns and field-specific questions of
`references/evidence-table.md`. One row per study. Fill a cell only from the
source, with page or section. Write "not reported" or "not seen" instead of
guessing.

Keep apart what the authors claim and what the agent thinks of it.

## Step 5: Synthesize

Organize by argument or finding, not paper by paper:

1. The answer in two or three sentences, with how sure it is and why.
2. Where the sources agree.
3. Where they disagree, and the likely reasons: definition, data, place,
   period, method, or a real conflict. Say which reasons are the agent's guess.
4. What is missing, and what would settle it.
5. Coverage: where and when the search was done, how many sources were found,
   screened and read in full, and what was not searched.

Cite with the citation key if the tool returned one, otherwise author, year
and identifier. Never write "the literature shows" from a few sources, and
never call a review complete when parts were not searched.

## Step 6: Hand over

- Give the table first, then the synthesis. If I want files, save the table
  as a Markdown or CSV file in the folder I name.
- **Nothing is added to Zotero by default.** Offer a list of the sources worth
  saving. If I choose some, follow `../raca-zotero/SKILL.md` for those only.
- To turn the table into text, `raca-research-writing` leads and starts from
  the table.

## If something goes wrong

- **No access to the text:** keep the row, mark the access level, and list it
  under "to obtain". Do not fill it from memory.
- **Too many hits:** show the count and propose one narrower filter. Do not
  silently read only the first page.
- **An outside service refuses:** finish with Zotero, record the search as
  incomplete and say when to continue.
- **Interrupted:** the search record and the table are the memory. Continue
  from the first unread source.

## Example

`/raca-literature-review compare two poverty measures in the Methods collection`

> **Short answer.** The three sources agree on the trend and differ on the
> level (moderate confidence: two were read in full).
>
> | Key | Question | Method | Sample | Finding | Limits | Where | Access |
> |---|---|---|---|---|---|---|---|
> | rivera2020 | Does the headcount hide depth? | description, two surveys | 4,000 households | the rate falls, the gap does not | one region | p. 12 | full text |
> | osei2021 | … | … | … | … | … | sec. 3 | abstract only |
>
> **Disagreement.** Rivera counts people; Osei measures distance to the line.
> **Not covered.** Only the Methods collection was searched. Nothing was added
> to Zotero.
