# Example: the same code at every level (R, poverty measures)

Read only the part for the level you are writing. Copy the shape and the
length, not the words. The code is made up.

Contents: the code, Level 1 (first read), Level 2 (closer read), Level 3
(magnifying glass), Mode 2 (comments in a copy).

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

## Level 1: the first read (always first)

<!-- L1:start -->
**poverty.R** · R · 9 lines · 3 stages · needs `income` and `weight` from outside

The script measures poverty three ways from a single income variable. The
three measures differ in one respect: how much they weigh the people
furthest below the line. To keep the numbers concrete, the story follows
Beto, a made-up person who lives on 1.075 a day.

**1. Who is poor, and by how much** (lines 1-3)
The script first sets the poverty line at 2.15 a day. Everyone below it gets
a shortfall, the share of the line their income fails to reach, and everyone
above it gets zero. Beto reaches only half the line, so his shortfall is 0.5.

**2. Three ways to add up the shortfalls** (lines 4-8, ★ line 7)
The shortfalls are then averaged three times with the survey weights, each
time raised first to a power: 0, then 1, then 2. Power 0 gives the share of
people who are poor. Higher powers give deep shortfalls, such as Beto's,
more weight.

**3. Labels for the results** (line 9)
The three averages are stored under their standard names: headcount, gap
and severity.

**Worth checking.** A single missing income or weight turns all three
results into `NA`.

Go deeper: "deeper on 2" for the loop, or "zoom on line 7" to work the
formula by hand.
<!-- L1:end -->

## Level 2: the closer read (after "deeper on 1", "deeper on 2", "next")

Shown for the whole file, because it has fewer than 40 lines. In a longer
file, print one stage, then stop and offer "next".

<!-- L2:start -->
**poverty.R** · closer read · lines 1-9
The made-up cast: Ana lives on 1.935 a day, Beto on 1.075 and Carla on 3.00.

**Stage 1 · Who is poor, and by how much**

**Line 1 · The line.** Every later step depends on one threshold, 2.15 a
day. Storing it once, as `pline`, means lines 2 and 3 always use the same
value.

**Line 2 · Who falls below it.** The script compares each income with the
line. The answer, `poor`, holds one TRUE or FALSE per person: TRUE for Ana
and Beto, FALSE for Carla.

**Line 3 · How far below.** Ana and Beto are both poor, but Ana sits just
under the line and Beto far below it. The shortfall captures the difference:
0.1 for Ana, 0.5 for Beto. Carla gets zero, not a negative number that would
offset other people's poverty.
▸ why divide by the line; why `ifelse`

**Stage 2 · Three ways to add up the shortfalls**

**Line 4 · The three powers.** The script wants three measures, so it lists
three powers: 0, 1 and 2. They are the alphas of the Foster-Greer-Thorbecke
family.

**Line 5 · Room for the results.** `out` starts as three zeros, one slot per
measure. Line 7 fills the slots and line 9 names them.

**Lines 6-8 · One pass per power.** The loop runs three times, once for each
power. Each pass computes one measure and stores it in the matching slot.
▸ why `seq_along`; why a loop

**★ Line 7 · The measure itself.** Each shortfall is raised to the current
power, and the results are averaged with the survey weights. At power 0
every poor person counts as 1, so with equal weights the average is the
poverty rate: 2 of 3, or 0.67. At higher powers depth matters, and Beto's
share of the total rises from 83% to 96%.
▸ the three powers by hand; why `* poor`

**Stage 3 · Labels for the results**

**Line 9 · Names.** Each slot gets its standard name, so a result can be
read as `out["severity"]` instead of `out[3]`.

Go deeper: "zoom on line 7", "zoom on line 3", or "zoom on lines 6-8".
<!-- L2:end -->

## Level 3: the magnifying glass (after "zoom on line 7")

<!-- L3:start -->
**Line 7 under the glass**
`out[i] <- weighted.mean(shortfall^alphas[i] * poor, w = weight)`

**In one sentence.** Raise each shortfall to the current power, switch off
the non-poor, and take the weighted average.

**Piece by piece.**
- `alphas[i]`: the power for this pass (0, 1 or 2), from line 4.
- `shortfall^alphas[i]`: each shortfall from line 3, raised to that power.
- `* poor`: times 1 for poor people, times 0 for the rest (line 2).
- `weighted.mean(..., w = weight)`: the average, where each survey row counts
  for the number of people it stands for.
- `out[i] <-`: stores the result in slot `i` of the box from line 5.

**By hand** (made-up cast, equal weights)

|         | shortfall | power 0 | power 1 | power 2 |
|---------|-----------|---------|---------|---------|
| Ana     | 0.1       | 1       | 0.1     | 0.01    |
| Beto    | 0.5       | 1       | 0.5     | 0.25    |
| Carla   | 0         | 0       | 0       | 0       |
| average |           | 0.67    | 0.20    | 0.087   |

Beto's share of the total rises with the power, from 50% to 83% to 96%.
That is the purpose of the power: the deeper the shortfall, the more it
counts.

**Why written this way.** `* poor` looks redundant, because Carla's
shortfall is already 0. It is not: in R, 0^0 is 1, so at power 0 Carla
would count as poor without it. `pmax(pline - income, 0) / pline` on line 3
would give the same shortfalls in one step. The author probably chose
`ifelse` to make the link with `poor` visible.

**Watch out.** One missing income or weight makes the result NA. `income`
and `weight` are not created in this script.

**Connects to.** In: `shortfall` (line 3), `poor` (line 2), `alphas`
(line 4), `weight` (from outside). Out: `out`, named on line 9.
<!-- L3:end -->

## Mode 2: comments in a copy (Level 1 style, the default)

Comments use plain ASCII only: `KEY` instead of a star, `->` instead of an
arrow.

```r
# CODE STORY. Goal: three poverty measures from one income variable.
# Stages: [A] who is poor, and by how much -> [B] three ways to add people up
#         -> [C] names. Needs from outside: income, weight.

# [A] Who is poor, and by how much? One line (2.15 a day) decides who is poor.
#     The shortfall is the share of the line a poor person is missing.
#     Both feed [B].
pline <- 2.15
poor <- income < pline
shortfall <- ifelse(poor, (pline - income) / pline, 0)
# [B] Three ways to add people up. The shortfalls from [A] are averaged three
#     times, raised to the power 0, then 1, then 2. A higher power lets the
#     poorest drive the answer.
alphas <- c(0, 1, 2)
out <- numeric(length(alphas))
for (i in seq_along(alphas)) {
  # KEY: power 0 counts the poor, 1 averages the shortfall, 2 squares it first.
  #      `* poor` keeps the non-poor at 0 when the power is 0 (in R, 0^0 is 1).
  out[i] <- weighted.mean(shortfall^alphas[i] * poor, w = weight)
}
# [C] Names for the three answers, in the same order as the powers in [B].
names(out) <- c("headcount", "gap", "severity")
```
