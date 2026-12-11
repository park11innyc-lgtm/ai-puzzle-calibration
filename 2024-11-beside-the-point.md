# Beside the Point (Jane Street, Nov 2024)

**Answer: (1 + 2π − ln 4)/12 ≈ 0.4914075788** (Jane Street published, identical) ✅

## Setup
Pick red and blue points uniformly in a unit square. Take the side of the square nearest the blue point. What is the probability that this side contains a point equidistant from red and blue?

## Key insight
- **Turn geometry into a sign check.** Along a straight side, |P−B|² − |P−R|² is *linear* in P, because the quadratic terms cancel. A linear function has a zero on a segment iff it changes sign between the endpoints. So the event is: red is closer than blue to exactly one of that side's two corners.
- "Closer to corner E than blue is" means R lies inside the circle centred at E through B. The event region is the **symmetric difference of two circles** centred at the side's corners, both passing through B.
- Symmetry: put B in one-eighth of the square (nearest side = bottom or left). Then integrate the area of that symmetric difference over B.

## EV read
It is close to a coin flip (49.1%), but not quite. A quick intuition is that "blue is near the side, so red is probably on the far side of the bisector" overprices the event. Linearity is the trick that makes it tractable, the same way **a P&L that is linear in a parameter can only cross zero once**: check the endpoints, not the interior.

## How it was checked (`code/beside_the_point.py`)
| Method | Value |
|---|---|
| Closed form | 0.491407578838 |
| Deterministic quadrature (exact y-intervals per red x; Gauss–Legendre over blue), two refinements | 0.4914085 → 0.4914077 (converging) |
| Monte Carlo, 200M point pairs, endpoint sign test | 0.491387 ± 0.000035 (0.6σ) |

Quadrature agrees to 7 digits and is converging toward the closed form. Monte Carlo is within noise.
