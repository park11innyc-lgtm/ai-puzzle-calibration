# Robot Tug-of-War (Jane Street, Aug 2021)

**Answer: x = arcsin(sin(½ + π/4)/2) − π/4 ≈ −0.2850001** (Jane Street published: −0.2850001…) ✅

## Setup
Two robots alternate pulls; Robot 1 pulls first. Each pull moves the marker U[0,1] toward the puller. Robot 1 wins once the marker passes +½, Robot 2 once it passes −½. Find the start x that makes it 50:50.

## Key insight
- **Pulling first is an edge.** You move first and every pull has the same distribution, so the fair start has to sit on your opponent's side. The question is only how far.
- A pull is at most 1 and the field is 1 wide, so a pull can never lose the game for the puller. That makes the recursion clean: f(x) = P(win on this pull) + P(pull lands short) × P(opponent then fails).
- With f(x) = P(Robot 1 wins | Robot 1 to pull at x), symmetry gives f(x) = (x + ½) + ∫ₓ^½ [1 − f(−y)] dy. Differentiating gives f′(x) = f(−x), then f″ = −f. So f is a sinusoid: f(x) ∝ sin(x + π/4), with f(½) = 1.
- Solve f(x) = ½.

## EV read
Moving first is worth about 0.285 of distance, which is 28.5% of a full pull. The traders' version: **first-mover advantage priced as a spread**. You get the fair price by handicapping the side with the option.

## How it was checked (`code/tug_of_war.py`)
| Method | x |
|---|---|
| Closed form (mpmath, 30 digits) | −0.285000121786 |
| Integral equation solved directly on a 20,001-point grid (no ODE step) | −0.285000121861 |
| Monte Carlo, 20M games at the closed-form x | P(R1 wins) = 0.49993 ± 0.00011 |

The two deterministic methods agree to 10 digits and match Jane Street's published −0.2850001. Monte Carlo confirms it is a 50:50 game.
