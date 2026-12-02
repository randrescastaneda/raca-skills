# Languages other than R

I know R best. Use this list to explain idioms once and to spot traps that
behave differently from R. Mention a trap only when the code at hand can
fall into it. Do not turn the story into a lesson on the language.

## Python (with pandas and numpy)

Idioms, with the R equivalent:

- Indentation marks a block. There are no braces.
- `import numpy as np` is like `library(numpy)`, but names keep the prefix:
  `np.mean`.
- `[f(x) for x in xs]` (a list comprehension) is like `lapply(xs, f)`.
- A dict `{"a": 1}` is like a named list. `True`, `False`, `None` are like
  `TRUE`, `FALSE`, `NULL`.
- `df.groupby("g")["y"].mean()` is like `DT[, mean(y), by = g]`.
- `df.merge(b, on="id", how="left")` is like
  `merge(df, b, by = "id", all.x = TRUE)`.
- `x ** 2` is a power, like `x^2`.

Traps:

- Counting starts at 0. `x[0]` is the first element. `range(3)` gives 0, 1,
  2. A slice leaves out its end: `x[1:3]` is the 2nd and 3rd elements, like
  `x[2:3]` in R.
- `^` is not a power in Python. It is a bitwise "exclusive or": on whole
  numbers it gives a wrong number without an error (`3 ^ 2` is 1).
- `b = a` does not copy a list, dict or data frame. Both names point to the
  same object, so changing `b` changes `a`. A copy needs `.copy()`. R copies
  on change.
- pandas skips missing values by default: `df["y"].mean()` ignores them. R
  returns `NA` unless `na.rm = TRUE`. A Python average can hide missing data.
- A missing value is never equal to anything, itself included. Missing
  values are found with `isna()`.

## Stata

Idioms, with the R equivalent:

- One dataset sits in memory, and most commands change it in place.
  `preserve` and `restore` keep and bring back a copy.
- `local x 5` creates a local macro (a named piece of text). It is used as
  `` `x' ``: backtick, name, apostrophe. A global is used as `$x`.
- `if` at the end of a command keeps the rows that meet it, like
  `DT[cond, ...]`.
- `bysort g: gen n = _n` numbers rows within each group. `_n` is the row,
  `_N` the number of rows in the group.
- `collapse (mean) y, by(g)` replaces the data with group means, like
  `DT[, .(y = mean(y)), by = g]`. The row-level data is gone afterwards.
- `egen` creates variables with functions over many rows, such as a group
  mean. `gen` works row by row.
- `///` at the end of a line continues the command on the next line.
  `#delimit ;` makes `;` the end of every command.

Traps:

- A missing value (`.`) counts as larger than any number.
  `gen rich = income > 100` marks every missing income as rich. The safe
  form is `income > 100 & !missing(income)`.
- `by g:` fails unless the data is sorted by `g`. `bysort` sorts first.
- `if` at the start of a line is a different command. It tests one value,
  and with a variable name it reads only the first row.
- Weights in brackets differ: `[pw = w]` for survey weights, `[aw = w]` and
  `[fw = w]` for other cases. The point estimate can be the same while the
  standard errors differ.
- `merge` adds a variable `_merge` that says which rows matched. Code that
  never looks at it may keep rows that did not match.

## Any other language

Do the same: explain each idiom once, give the R equivalent when it helps,
and flag traps where the language behaves differently from R (counting from
0 or 1, missing values, copies, silent type changes).
