# Robot Baseball (Jane Street, Oct 2025)

**Answer: max over p of P(full count) ≈ 0.2959679934, at p ≈ 0.2269732** (Jane Street published: 0.2959679934…, p ≈ 0.2269732) ✅

## Setup
Every pitch is a simultaneous choice. The pitcher picks ball or strike, and the batter picks wait or swing.
- Ball + wait = ball.
- Strike + wait = strike.
- Ball + swing = strike.
- Strike + swing = home run (4 points) with probability p, otherwise a strike.

Four balls is a walk (1 point) and three strikes is an out (0 points). The game is zero-sum on the batter's expected score. For which p is the chance of reaching a 3–2 count highest, and what is that chance?

## Key insight
- **Backward induction over the 20 counts.** At each count the payoff matrix is built from the next counts' values, and you solve a 2×2 zero-sum game.
- **Mixed equilibria come from indifference.** Each side randomises so the other side doesn't care which option it picks: the pitcher's strike rate makes the batter indifferent, and vice versa.
- q(p) peaks at an interior p. A grid over p in [0.01, 0.99] has a single maximum near 0.227, and a bounded search refines it. The intuition (not separately checked): at the extremes one side's best play is close to pure, so at-bats end before 3–2.

## EV read
This is **pricing a game with hidden simultaneous actions**, which is market making against an informed counterparty in miniature. Your mix has to leave the other side indifferent, or they exploit you. Equilibrium batter EV at 0–0 for this p is about 0.648 points.

## How it was checked (`code/robot_baseball.py`)
| Method | p* | max q |
|---|---|---|
| A: closed-form 2×2 equilibria (mpmath, 40 digits) + golden-section search | 0.226973233 | 0.29596799337 |
| B: each count solved by linear programming (HiGHS) + grid + bounded search | 0.226973238 | 0.295967993374 |
| Monte Carlo, 20M at-bats with the equilibrium mixes | n/a | 0.29601 ± 0.00010 |

A and B agree to 12 digits and match the published value. Monte Carlo is within noise.
