# Robot Long Jump (Jane Street, Mar 2023)

**Answer: 1 − (1 − x)eˣ ≈ 0.114845886, where x ≈ 0.416195355** (Jane Street published: 0.114845886…) ✅

## Setup
A robot runs from 0, adding U[0,1] per step. After each step it can jump: one more U[0,1] is added, and the total is its score. If it passes 1 before jumping, it scores 0. Two robots each maximise their chance of winning; ties (both 0) are replayed. What is the probability that an attempt scores 0?

## Key insight
- **It is a stopping problem with a threshold.** Run until position ≥ x, then jump. The threshold sits where jumping now and taking one more step are worth the same.
- **Maximise win probability, not expected distance.** A foul only loses if the opponent doesn't also foul, and a double foul replays a fair game, so it is worth ½. That makes fouling cheaper than it looks.
- **Renewal trick:** the density of visiting position s < 1 while running is eˢ. So P(the step that crosses x also crosses 1) = 1 − (1 − x)eˣ.
- Equilibrium threshold: (x³ − 3x + 2)eˣ = 3x, giving x ≈ 0.4162. About 11.5% of attempts foul.

## EV read
This is the classic **"how long do you wait for a better price before you have to act"** problem, solved in win-probability terms. The payoff is asymmetric: a foul only hurts when the opponent doesn't foul too. That changes the optimal aggression. **Optimise the objective you're actually scored on.**

## How it was checked (`code/long_jump.py`)
| Method | Threshold x | P(zero) |
|---|---|---|
| A: published threshold equation, mpmath root | 0.416195354858 | 0.114845885981 |
| B: our own derivation: score distribution for threshold x, jump vs run indifference (tie = ½), numeric quadrature + Brent root | 0.416195354858 | 0.114845885981 |
| Monte Carlo, 50M runs at threshold x | n/a | 0.114857 ± 0.000045 |

B never uses the published equation and still lands on the same root to 12 digits.
