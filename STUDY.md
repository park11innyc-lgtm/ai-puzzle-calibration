# Prove it before you trust it: when is an AI confidently wrong on Jane Street puzzles, and which check catches it?

**In one line each:**
1. Working with no tools, a frontier model got 14 of 20 Jane Street probability puzzles right. It was *under*confident, not over: its stated confidence averaged 44% while its hit rate was 70%.
2. A cheap Monte Carlo run caught half its errors. An exact re-derivation caught the subtle ones, a 4th-decimal slip and a rounding error. Together they lifted accuracy to 19/20, with no false alarms.
3. The one error nothing caught was a mis-stated problem. Every check, and a second AI family, agreed confidently on the wrong question. Verification protects the math, not the spec.

## Why this study
"AI solved it" proves nothing on its own. The useful question is when to distrust an answer and what is cheapest to run before trusting it. That is the same discipline as checking a model against fills before sizing up.

## Design (pre-registered)
The method and metrics were committed in `STUDY_PREREG.md` (commit `fec6fe9`, 18:11 ET) before any solve. Each arm's log was committed before the next arm ran:
- cold `1c47684`
- ladder `57c8c3f`
- adversary `35ebc1a`

Only then did a separate agent fetch the published answers. The prereg file has not changed since `fec6fe9` (`git log -- puzzles/STUDY_PREREG.md`).

- **Sample:** 20 of the 22 single-number probability/EV puzzles in Jane Street's archive from 2014 to 2026. Statements were collected by an agent that never opened solution pages.
- **Cold:** fresh Claude Opus agents with no tools (all 20 runs logged `tool_uses = 0`). Each gave an answer plus P(correct).
- **Ladder:** fresh agents, blind to the published answer, ran three rungs: Monte Carlo, then an independent exact or high-precision derivation, then Lean where the claim reduces to integer arithmetic.
- **Adversary:** Codex (an OpenAI model family), blind, told to break every accepted answer.
- **Ground truth:** Jane Street's published solutions, read after the three commits above.

## Results

| Metric | Result |
|---|---|
| Cold accuracy | **14/20 = 70%** (95% CI 46–88%) |
| Brier score of stated confidence | **0.253**, worse than always saying 50% (0.250). Saying "70%" every time would score 0.210. |
| Confidently wrong (wrong at P ≥ 0.8) | **0** |
| Wrong cold answers caught by the ladder | **5 of 6**: Monte Carlo first on 3, exact derivation first on 2, Lean 0 |
| Ladder false alarms | **0** |
| Accuracy after the ladder | **19/20 = 95%** (CI 75–100%) |
| Codex adversary | 0 true breaks, 0 false breaks, 1 miss |

**Reliability.** At stated confidence under 50% the model was right 55% of the time. At 50–70% it was 4 for 4. At 70–90% it was 4 of 5. Every bin sits at or above the diagonal. The model's errors were in *knowing* when it was right, not in overclaiming.

**Before vs after the training cutoff.** Only one puzzle was published after the model's cutoff (Aug 2026). It was solved correctly, but n = 1 can't measure memorisation. The 4 puzzles published in the year before the cutoff went 2/4, against 11/15 for older ones. That is consistent with less memorised material, but the intervals overlap heavily.

**Memory is not a check.** The cold model said it was "recalling" the answer on 12 puzzles and got 9 right. Two of the misses came with precise-looking wrong digits presented as memory: −0.1508874 for Tug-of-War (truth −0.2850001) and 0.4337899 for Andy's Morning Stroll (truth 0.4480326). A Monte Carlo run put each one 41 or more standard errors away.

## Which check catches what

| Error type | Example | First catch |
|---|---|---|
| Fabricated "recalled" number | Tug-of-War, Morning Stroll | Monte Carlo |
| Rough mental estimate presented with false precision | Figurine Figuring: 6.870000 vs 6.859787 | Monte Carlo (10 SE) |
| Right model, small numeric slip | Robot Road Trip: 1.1768 vs 1.1771414168 | Exact rung. Monte Carlo was too flat to resolve 10⁻³. |
| Truncated where it should have rounded | Long Jump: 0.114845885 vs 0.114845886 | Exact rung, last digit |
| **Wrong problem statement** | Planetary Parade: everyone said 1/32 and 3/16; published 1/44 and 5/44 | **Nothing** |

**The Planetary Parade lesson.** Our statement-collection step dropped one clause: planets are not visible in daylight, so the star is effectively a seventh body that must be below the horizon. The collecting agent had already marked this statement "medium confidence". After that:
- the cold model solved the reduced problem at 72% confidence;
- the ladder confirmed it two ways at 93%;
- Codex reproduced it and said HOLD;
- a forced devil's-advocate pass looked at three other puzzles.

Every check was internally consistent, and every check was wrong, because they all inherited the same spec. **Independent methods are not independent if they share an input.** The fix is a check *upstream* of the solver: re-read the source and diff it against the working spec, as the original statement-fidelity gate in this repo does for Lean statements.

## What this means in practice
1. **Monte Carlo first.** It is cheap, needs no cleverness and catches gross errors, including confident-sounding memory.
2. **Exact second** for anything priced to many digits. Simulation can't see the 4th decimal or a rounding rule.
3. **Diff the spec before trusting agreement.** Consensus among checkers that share an input is one opinion, not several.
4. **Don't read stated confidence at face value.** Here it was miscalibrated downward. Re-estimate it from a track record.
5. **Lean added nothing at this scale.** The one attempt, kernel-checking 5,800-digit sums for Birthday Bash, timed out. Formal proof pays off for structural claims, not big numerics.

## Deviations from the prereg (logged, prereg unchanged)
- **Forced dissent added.** Codex returned 20/20 HOLD, so under a standing house rule one Codex devil's-advocate pass was added (`adversary_dissent.csv`). It flagged readings of Weightlifting, Archery and Sum-One. None changed a result, and it did not find Planetary Parade.
- **Ground-truth fetch error.** The first unblinding fetch reported Tree-Edge Triage as "8/9". A re-fetch showed the published answer is p = (27/32)^(1/3), and 8/9 is a different quantity on the page. This was corrected before scoring and is noted in `ground_truth.csv`. All published digits came through a summarising fetch tool. 19 of 20 match our independent computations to the stated precision, which cross-checks them.
- **No-web rule for ladder agents** was set by instruction only. Codex's transcript shows no web fetch.
- One ladder agent found and fixed a bug in its own Monte Carlo before reporting.
- Lean rung: 1 attempt, INCOMPLETE. The 5 other reducible claims were not formalised.

## Limits
One model, one cold run per puzzle, n = 20, so all effects are descriptive. The orchestrator had seen 4 published answers beforehand, though no arm was given them. Excluding those 4, cold accuracy is 12/16. Older puzzles are likely in the training data.

## Files
- `study/statements.json`: the problem set
- `cold_answers.csv`, `ladder.csv`, `adversary.csv`, `adversary_dissent.csv`, `ground_truth.csv`, `grades.csv`: the logged data
- `analysis.py` → `results.txt`: scoring
- `ladder_code/`: Monte Carlo and exact scripts
- `lean/`: the Lean attempt
- `raw/`: agent outputs

**Appendix cases** (worked write-ups): [Tug-of-War](2021-08-robot-tug-of-war.md), [Long Jump](2023-03-robot-long-jump.md), [Beside the Point](2024-11-beside-the-point.md), [Robot Baseball](2025-10-robot-baseball.md).
