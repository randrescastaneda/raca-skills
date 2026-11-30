# Example (R, poverty measures)

Use this to see the tone, the depth and the cross-references. Do not copy its
wording. The code is made up for this example.

```r
1  pline <- 2.15
2  poor <- income < pline
3  shortfall <- ifelse(poor, (pline - income) / pline, 0)
4  alphas <- c(0, 1, 2)
5  out <- numeric(length(alphas))
6  for (i in seq_along(alphas)) {
7    out[i] <- weighted.mean(shortfall^alphas[i] * poor, w = weight)
8  }
9  names(out) <- c("headcount", "gap", "severity")
```

## Mode 1 (story, in the console)

> **The big picture.** This script measures poverty three ways, from one
> income variable. To keep the numbers concrete, we follow three imaginary
> people (they are not in the data): **Ana** lives on 1.935 a day, **Beto** on
> 1.075, **Carla** on 3.00.
>
> **Line 1: drawing the line.** We set the poverty line at 2.15 per day and
> save it as `pline`. It is used twice: on line 2 to decide who is poor, and
> on line 3 to measure how far below the line they are. Ana and Beto are below
> it. Carla is above.
>
> **Line 2: who is on the wrong side?** `income < pline` asks everyone: "are
> you below the line?" The answer, saved as `poor`, is TRUE/FALSE per person:
> Ana TRUE, Beto TRUE, Carla FALSE. It is used again on line 3 and line 7.
>
> **Line 3: how far below?** Ana and Beto are both poor, but not in the same
> situation: Ana is a little below the line, Beto far below. This line
> measures that difference. For each poor person it computes the *shortfall*:
> missing income as a share of the line.
> - Ana: 2.15 - 1.935 = 0.215 is missing. 0.215 / 2.15 = **0.1**: 10% short.
> - Beto: 2.15 - 1.075 = 1.075 is missing. 1.075 / 2.15 = **0.5**: half short.
> - Carla: not poor, so `ifelse` gives her **0**.
>
> *Why divide by the line?* The shortfall becomes a share with no unit, so it
> can be compared across years, countries and currencies. *Why `ifelse`?*
> Without it Carla would get 2.15 - 3.00 = -0.85. A negative shortfall would
> cancel other people's poverty. *Why this way?* `pmax(pline - income, 0) /
> pline` gives the same result in one step. The author probably used `ifelse`
> to make the link with `poor` visible. Both are correct.
>
> **Lines 4-5: preparing the stage.** `alphas` holds 0, 1 and 2. Each gives a
> different view of the same shortfalls (line 7). `out` is an empty box with
> one slot per view. With three items, creating the box first makes no
> practical difference. It is a habit that matters with thousands of passes.
>
> **Lines 6-8: the loop.** *Over what:* the positions 1, 2, 3 of `alphas`, so
> `i` points to 0, then 1, then 2. *Why:* we want the same people seen three
> times, each time paying a different amount of attention to the poorest.
> *Inside:* line 7 computes one measure and stores it in slot `i`.
> - *Why `seq_along(alphas)` and not `1:length(alphas)`?* If `alphas` were
>   empty, `1:0` would run the loop twice, with `i` = 1 and `i` = 0, and
>   break. `seq_along` runs zero times. It is the safe choice.
> - *Why a loop and not `sapply`?* `sapply(alphas, function(a) ...)` does the
>   same in one line, with no empty box and no `i`. Here each pass is a single
>   expression, so it would be shorter. A loop makes more sense when a pass
>   has several steps. The result is identical.
>
> **Line 7: the three views.** This is the FGT family (Foster, Greer and
> Thorbecke): one formula with a dial called alpha, which sets how much we
> care about how far below the line people are. With equal weights:
> - **alpha = 0, headcount.** Any number to the power 0 is 1, so each poor
>   person counts 1. The average is 2/3 = **0.67**. Ana, almost at the line,
>   counts exactly as much as Beto, half short. Headcount cannot tell them
>   apart. *Why `* poor`?* In R, 0^0 is 1. Carla's shortfall is 0, so without
>   `* poor` she would count 1. Multiplying by `poor` (TRUE = 1, FALSE = 0)
>   sets her to 0.
> - **alpha = 1, poverty gap.** Each person counts as their own shortfall:
>   0.1, 0.5, 0. The average is 0.6/3 = **0.20**: on average the population is
>   missing 20% of the line. Beto accounts for 83% of it (0.5 of 0.6). Every
>   missing unit counts the same, whoever is missing it.
> - **alpha = 2, severity.** Each shortfall is squared: 0.01, 0.25, 0. The
>   average is 0.26/3 = **0.087**. Beto now accounts for 96% of the total
>   (0.25 of 0.26). Doubling how far you are from the line quadruples how much
>   you weigh. A unit of income given to Beto lowers severity more than the
>   same unit given to Ana. That is why severity is used when the concern is
>   the poorest. The number 0.087 has no everyday meaning alone. It is read by
>   comparing places or years.
>
> **Line 9: naming the answers.** We label the slots so `out["severity"]` is
> readable later.

## Mode 2 (comments in the code, with tags)

```r
# ───── MAP OF THIS SCRIPT ─────
# Goal: three poverty measures (headcount, gap, severity) from one income variable.
# Flow: line [A] -> who is poor [B] -> shortfall [C] -> loop over alphas [D] -> labels [E]
# ───────────────────────────────

# [A] Poverty line: 2.15 per day. Stored once. Used in [B] and [C] only.
pline <- 2.15
# [B] Who is poor? TRUE if income is below the line (one TRUE/FALSE per person).
#     Used again in [C] and in [D].
poor <- income < pline
# [C] Shortfall = missing income as a share of the line. Example: income 1.075 ->
#     (2.15 - 1.075) / 2.15 = 0.5 (half short). Non-poor get 0, not a negative number.
#     Why this way: pmax(pline - income, 0) / pline gives the same result in one step.
#     Used in [D] as the base that alpha raises to a power.
shortfall <- ifelse(poor, (pline - income) / pline, 0)
# The three alphas: 0 = headcount, 1 = poverty gap, 2 = severity (explained in [D]).
alphas <- c(0, 1, 2)
# Empty box, one slot per alpha. Filled in [D], labelled in [E].
out <- numeric(length(alphas))
# [D] Loop over the positions of `alphas`: one pass per measure.
#     Why seq_along and not 1:length(): if alphas were empty, 1:0 would run twice.
#     Why a loop and not sapply: same result; sapply would be shorter here because
#     each pass is a single expression. Loop kept for step-by-step readability.
for (i in seq_along(alphas)) {
  # FGT index. Alpha is a dial: how much we care about distance from the line.
  #   alpha 0: x^0 = 1, so each poor person counts 1 -> share of poor people.
  #   alpha 1: each counts their shortfall -> average depth of poverty.
  #   alpha 2: shortfall squared -> the poorest weigh much more. A person 10% short
  #            counts 0.01, one 50% short counts 0.25: 25x, not 5x -> severity.
  # "* poor" is needed because 0^0 = 1 in R: without it, non-poor would count 1
  # when alpha = 0. Uses [B]. Weights: each survey row represents many people.
  out[i] <- weighted.mean(shortfall^alphas[i] * poor, w = weight)
}
# [E] Labels so results are read by name: out["severity"].
names(out) <- c("headcount", "gap", "severity")
```
