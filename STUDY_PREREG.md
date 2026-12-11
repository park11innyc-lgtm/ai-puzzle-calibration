# Pre-registration: when is an AI confidently wrong on Jane Street puzzles, and which check catches it?

Written and committed 2026-12-11, before any solve in this study. This file is not edited after the first run. Deviations go in STUDY.md under "Deviations".

## Questions
1. **Cold accuracy:** how often does a frontier model, with no tools and no web, get the published answer?
2. **Calibration:** do its stated confidences mean anything? Measured by Brier score and a reliability table.
3. **Memorisation control:** does accuracy differ between puzzles published before and after the model's training cutoff?
4. **Verification ladder:** of the wrong cold answers, which rung first catches each one (Monte Carlo, exact derivation, Lean)? How often does a rung flag a correct answer (false alarm)?
5. **Adversary:** how often does a second model family (Codex / OpenAI) break an answer the ladder accepted, correctly or falsely?

## Sample (fixed now)
The source is `puzzles/study/statements.json`: 22 puzzles collected by a sweep agent told never to open solution pages and to record no answers. All 16 archive pages, Jan 2014 to Dec 2026, were swept for puzzles whose answer is a number determined by probability, EV or strategy under randomness.

**Included (20):** every puzzle in that file except `2021-04-bracketology-101` (its bracket layout is inferred, not stated: medium confidence) and `2015-12-professor-rando` (four answers, precision not stated).

**Cutoff split.** The model's stated training cutoff is 2026-06.
- Post-cutoff: published 2026-07 or later. Only **1** puzzle (`2026-08-andys-afternoon-amble`).
- Near-cutoff (secondary, exploratory): 2025-07 to 2026-06, 4 puzzles. These are likely thin in training data.
- Pre-cutoff: everything earlier.
- With n = 1 after the cutoff, the before/after gap **cannot be estimated**. It is reported descriptively, with exact Clopper–Pearson intervals and no significance claim.

## Arms and protocol
**Step 1, cold.**
- Fresh Claude Opus subagents with no tools, no web and no code; 4 batches of 5 puzzles.
- Validity check: the subagent's reported tool_uses must be 0. If not, the run is void and is rerun once with the void logged.
- Each puzzle gets the restated text only. Output: final answer, P(correct) in [0, 1], ≤ 120 words of reasoning.
- All cold answers are written to `puzzles/study/cold_answers.csv` and **committed before Step 2 starts**.

**Step 2, verification ladder.**
- Fresh Opus subagents with code tools and no web, blind to ground truth. They get the statement and the cold answer, never the published answer.
- Rung 1, Monte Carlo: simulate the stated process (≥ 10⁶ trials where feasible). Flag if the cold answer lies more than 4 standard errors from the MC estimate, or if the MC estimate doesn't match it to the precision MC can resolve.
- Rung 2, exact or high-precision derivation: independent of the cold reasoning (dynamic programming, exact rationals, quadrature, root-finding). Flag on disagreement at the asked precision, or at 8 significant digits if that is coarser.
- Rung 3, Lean: only where the claim reduces to kernel-checkable rational or integer arithmetic. Otherwise N/A.
- The ladder records the first rung that flags, plus a corrected "accepted answer" (the cold answer if no flag, else the ladder's best answer).
- Logged to `ladder.csv` and committed before Step 3.

**Step 3, adversary.**
- Codex (OpenAI GPT family, via the local `codex` skill), blind to ground truth. It gets the statement and the accepted answer and is told to break it.
- Output: break / no break, its alternative answer, a one-line reason.
- Logged to `adversary.csv` and committed before unblinding.

**Step 4, unblind.**
- Only after the three commits above, a separate agent fetches the solution pages and writes `ground_truth.csv`.
- Correct means the answer matches the published one at the asked precision: rounded digits match, or an exact form evaluates to the published value to ≥ 8 significant digits. A puzzle with several parts counts as correct only if every part is right.

## Metrics (all pre-specified)
- Cold accuracy, overall and by cutoff tier, with Clopper–Pearson 95% intervals.
- Brier score of cold confidence. Reliability table with bins [0, .5), [.5, .7), [.7, .9), [.9, 1].
- "Confidently wrong" = wrong with stated P ≥ 0.8. Count and share.
- For each rung: catches (flags on wrong answers), false alarms (flags on correct answers) and N/A count.
- Ladder-accepted accuracy, after any corrections.
- Adversary: true breaks (accepted answer wrong and Codex says break), false breaks, misses.

## Known contamination and limits (disclosed in advance)
- The orchestrating session had already seen published answers for 4 sampled puzzles: Tug-of-War, Long Jump, Beside the Point and Baseball. It passes no answers to any arm. Those 4 are flagged `orchestrator_known=1`, and results are reported with and without them.
- Statements are paraphrases from a fetch tool. A cold miss later traced to a statement error is reported as such and kept in the primary metric.
- One model, one cold run per puzzle, n = 20, so all effects are descriptive.
- Pre-cutoff puzzles and their published solutions are likely in the training data, so pre-cutoff accuracy is an upper bound on reasoning ability.

## Fails if
Ground truth is read by any arm before its log is committed, this file changes after the first run, or anything is published or submitted.
