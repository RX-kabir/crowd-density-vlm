# Gemma 4 12B — Patterns in the Chain-of-Thought Reasoning

Question from the supervisor: *is there any pattern in the chain-of-thought reasoning?* Yes. This note reads the saved reasoning (`thinking` column) of all **2,400 reasoning traces** (six conditions × 400 images) and counts what the model does. Numbers come from keyword and regular-expression counts on the text, so they are approximate (a phrase the model words differently is missed); the quoted sentences are copied from the traces. The outcome numbers (accuracy, errors, forced stops) are from [`Gemma4_ChainOfThought_Findings.md`](Gemma4_ChainOfThought_Findings.md).

> **Updated 13 December 2026 (YOLO limit fixed).** The first YOLO run was cut at 300 boxes per image. The counts are now uncapped (YOLO alone: MAE 223.84, RMSE 710.56, MAPE 48.98%), the Experiment B answers for the 133 images whose count changed were re-run and merged, and the Experiment B numbers below are the new ones. The counts below include the 96 re-run reasoning traces (32 per B condition).

## Summary: seven patterns

1. **It is a template, and the template changes with the prompt.** 89.5% of the traces open with "The user wants me to count … and judge the crowd density" followed by a numbered plan (1. analyse the image, 2. count, 3. density). The exception is the plainest prompt, zero-shot Experiment A (no YOLO line, no examples, no definition): there 56% open with "Okay, let's count the people…" and half of them switch to a different, grounded format (pattern 2).
2. **In zero-shot A it lists people with pixel coordinates.** 50% of those traces write one line per person in the form `{"point": [785, 138], "label": "man in white shirt/red shorts"}` (this appears in 0–3% of the traces of every other condition). This looks like the model's own pointing / detection output format, and it appears when nothing in the prompt steers the style (an explanation I did not test).
3. **Three ways of "counting", chosen by crowd size.**

   | Strategy (detected from the text) | Share of traces | Reasoning cut by the budget | Median error (people) | Typical crowd |
   |---|---|---|---|---|
   | **Enumerate**: one numbered line per person (a run of at least 30 consecutive numbers, or the point format) | 48% | **80%** | 45 | Medium and High (50% of each) |
   | **Estimate**: split into regions or blocks, multiply, extrapolate, then "I'll go with N" | 32% | **37%** | 130 | High (38% of High crowds; 20% of Low) |
   | Other (mixed, lists without strict numbering) | 20% | 79% | 7 | mostly Low |

   Strategy by true class (enumerate / estimate / other): Low 28 / 20 / 52%, Medium 50 / 21 / 28%, High 51 / 38 / 11%. **Enumerating is what exhausts the budget** (80% cut), estimating finishes by itself far more often (63%), and within a crowd class the strategy changes the answer little (High crowds: density accuracy 95% / 98% / 90% for enumerate / estimate / other).
4. **It tries to count what cannot be counted, then gives up and picks a number.** In 40% of High-crowd traces the model says counting is impossible or too many to count ("Counting individually is practically impossible due to the sheer scale"), in 68% it uses block arithmetic (one trace: about 30 groups of about 200 people, so 6,000) and in 56% it announces a choice ("I'll go with 7243", "Let's pick a representative number around 5000", "5421? 6184?"). Overall 46% of the traces contain such a choice. The number looks precise but is a guess: an image with 9,059 people got 6,234. For crowds of 500 or more, 14% of the reasoning answers are multiples of 10 and 8% of 50, against 4% and 4% for the direct answers (11% of the true counts are multiples of 10): when it guesses, it gravitates to round numbers.
5. **Listing can invent numbers.** In 24–49% of the traces (by condition) there is a run of at least 30 consecutive numbers. Some are real enumeration; some are not. Example (5-shot A, true count 59): after 52 itemised people it writes "Background: Top left: (53, 54, 55, … 180)" in a single bullet, and the forced answer is 182. The largest answers in the run (18,500; 28,432; 50,000; 48,231; 85,432) come from the same mechanism: a counter running past what the picture shows. This is the reason for the runaway errors in the mean error and RMSE.
6. **It recounts constantly, and the recounts do not converge.** 85% of the traces recount or re-examine at least once (mean 3.1 such phrases and 1.35 "Wait" per trace; 58% have three or more). Typically a numbered list is followed by "Wait, let me recount carefully." and the list starts again from 1, which spends the budget (the forced medium-crowd example: 53 people listed, "Wait, let me recount…", cut at the second pass). Exact repeated lines are rare (more than 10% repeated lines in only 22 of 2,400 traces, all cut by the budget), so it is not a degenerate loop: it is a restart. Where a trace states two or more running totals (1,392 traces), the last total differs from the first in 89%, but is **closer to the true count in only 49%**: revising is a coin flip.
7. **The density label follows the look of the crowd, not the number, and is often announced first.** In the three Experiment A conditions, 73% of the traces justify the density with spacing words (gaps, packed, dense, overlap) against 46% with size words (hundreds, more than 100). 22–41% say early that the crowd is "clearly High" (e.g. "Wait, let's look at the density. It's clearly 'High' (2).") before the counting is over. With the definition in the prompt, 47% (A) and 66% (B) of the traces quote its words ("tightly packed with little or no visible space between them", "clearly separated"); without a definition, 8–16% use such words, so the written definition is copied almost literally into the reasoning.

## How the prompt shapes the reasoning

| Feature (share of the 400 traces of a condition, %) | 5-shot A | 5-shot B | Zero-shot A | Zero-shot B | ZS + def. A | ZS + def. B |
|---|---|---|---|---|---|---|
| Opens "The user wants me to…" | 100 | 100 | **44** | 95 | 98 | 100 |
| Point-and-label format `{"point": …}` | 0 | 0 | **50** | 3 | 2 | 1 |
| Mentions the YOLO count | 1 | **88** | 0 | **89** | 0 | **88** |
| Mentions the support examples | 61 | 61 | 0 | 2 | 0 | 0 |
| Quotes the density definition | 12 | 16 | 8 | 16 | **47** | **66** |
| Talks about what "this kind of task" or an "exact integer" requires | 25 | 28 | 21 | 49 | 35 | 48 |
| Explicit "I'll go with N" choice | 42 | 55 | 23 | 62 | 38 | 56 |
| Run of at least 30 consecutive numbers | 49 | 36 | 24 | 36 | 48 | 38 |
| "Enumerate" strategy (such a run, or the point format) | 49 | 36 | **74** | 38 | 50 | 38 |

Zero-shot A is the most enumerative regime (the point format counts as enumeration even without long numeric runs). Experiments B (with the YOLO count) make the model **less** enumerative and **more** guess-oriented (more "I'll go with N", more talk about the task): the YOLO number is a ready-made anchor to argue about.

**YOLO count (B conditions).** The model treats it as a reference to compare with ("Compare with YOLO prediction: the YOLO count is 25", "The YOLO predicted count is 9, which is extremely low and clearly misses most of the crowd", "Usually, in these tasks, if the YOLO count is given, it's a starting point"). In 5-shot B the reasoning moves the answer away from it: **the answer is within 10% of the YOLO count in 24% of the reasoning runs against 48% of the direct runs**, the condition where the direct answers follow YOLO's number most (see the 5-shot findings). That is also the one condition where reasoning gives a large, significant gain (+9.5 points). The two facts agree; I did not test that one causes the other. In the other two B conditions the share is about the same (30 vs 32%, 32 vs 34%). The exact copy of the YOLO number rises with reasoning (14–20% against 7–11%).

**Support examples (5-shot).** The model reads them: 61% of the traces mention them, comparing scale and labels ("Based on Support Example 4 (216) and 5 (549), this looks like it could be in the range of 200-400"). It rarely copies their counts (the answer equals one of the five support counts in 1.5% of the runs, 0.8% direct). 2.5% of the 5-shot traces (20 of 800) point out that the example labels do not fit their counts ("Hmm, these labels are a bit inconsistent"): density here is a visual judgement that is not a function of the count.

**The task wording causes visible tension.** "Return exactly one integer count" collides with a crowd that cannot be counted: "Wait, I need an EXACT count", "In such a large crowd, providing an exact integer is impossible without manually counting every single pixel that represents a head", "In these tasks, 'exact' often means a best-effort count of visible entities." Between 21% and 49% of the traces spend text on this, most in the conditions with the YOLO count.

## By true crowd class

| | Low (n=330) | Medium (n=474) | High (n=1,596) |
|---|---|---|---|
| Reasoning cut by the budget | 57% | **84%** | 63% |
| Block arithmetic / extrapolation | 7% | 30% | **68%** |
| "Impossible / too many to count" | 3% | 18% | **40%** |
| Announces a chosen number | 23% | 28% | **56%** |
| Point-and-label format | 15% | 11% | 8% |

Small crowds are counted person by person (and quickly, or the model runs out of budget on the longer lists), big crowds are estimated, and **Medium crowds fall in between: they are the crowds the model tries to enumerate and the ones where it most often runs out of budget (84%)**. That matches the weak Medium recall (18–49%) found in the main findings.

## What this means

- The reasoning does not add counting skill: it spends 1,700–2,000 tokens either on a one-by-one list that is cut off or on estimation steps ending in a chosen number, and its revisions are right about as often as wrong.
- The density label is the part reasoning helps with, and only when the prompt has no definition (the reasoning rebuilds the missing rule from the look of the crowd: spacing words in 73% of the traces).
- The style of the reasoning is **prompt-dependent** (zero-shot A is a different regime from the other five), which is one more reason to compare conditions with care.
- Because the answer of a cut-off trace is an artifact of where the list stopped (pattern 5), a larger budget would test whether the count quality changes; it was not run.

## Limits of this analysis

Keyword counting only; no systematic human reading (I read only a handful of traces); "strategy" is a heuristic label; the link between YOLO anchoring and the 5-shot B gain is an association; one run per condition with sampled decoding, so the exact shares would shift a little in a rerun. A manual read of 20–30 traces stratified by class and condition would be the natural next step if the supervisor wants stronger evidence.
