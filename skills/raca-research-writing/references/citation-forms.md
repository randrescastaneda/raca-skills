# Citation forms in Quarto and Pandoc

Keep the form that the author uses. Change the form only if the sentence
needs it.

| Meaning | Write | Reads like |
|---|---|---|
| Name in the sentence | `@rivera2020 finds …` | Rivera (2020) finds … |
| Name in the sentence, with page | `@rivera2020 [p. 12] finds …` | Rivera (2020, 12) finds … |
| In parentheses | `… falls [@rivera2020].` | … falls (Rivera 2020). |
| Page or chapter | `[@rivera2020, p. 12]`, `[@osei2021, chap. 3]` | (Rivera 2020, 12) |
| Several sources | `[@rivera2020; @osei2021, sec. 2]` | (Rivera 2020; Osei 2021, sec. 2) |
| Words before | `[see @rivera2020, pp. 12-15]` | (see Rivera 2020, 12–15) |
| Year only | `Rivera [-@rivera2020] finds …` | Rivera (2020) finds … |
| Odd characters in a key | `@{rivera:2020/a}` | |
| Listed, not cited | `nocite: "@osei2021"` in the YAML header | only in the list |

The exact look depends on the style file (`csl`).

These are **not** citations: `@fig-map`, `@tbl-rates`, `@sec-data`,
`@eq-gini` (Quarto references), emails, and anything inside code.

- Put the citation next to the part of the sentence that it supports.
- The period goes after the parenthesis: `… falls [@rivera2020].`
- One key stands for one edition. Cite the page of that edition.
- In Spanish, set `lang: es` so that "y", "pp." and quotation marks follow
  the language; write «…» in the text.

## Smallest project that renders

```yaml
# _quarto.yml
project:
  type: default
bibliography: references.bib
lang: en
format: html
```

```markdown
---
title: "A short title"
---

Poverty fell in both surveys [@rivera2020, p. 12].

## References

::: {#refs}
:::
```
