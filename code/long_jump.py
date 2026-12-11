"""Robot Long Jump (Jane Street, Mar 2023).
Each robot adds U[0,1] steps from 0; after each step it may jump (one more U[0,1] is added
and the total is its score) or keep running; passing 1 before jumping scores 0. Two robots,
each maximising win probability; ties (both 0) replayed. Asked: P(an attempt scores 0) at
the symmetric equilibrium threshold, 9 dp.

Method A (published): threshold solves (x^3 - 3x + 2) e^x = 3x; answer 1 - (1-x) e^x.
Method B (ours, independent): build the opponent's score distribution for threshold x, write
the jump-vs-run indifference at x directly (a tie is worth 1/2, as the replayed game is fair
by symmetry), root-find numerically. Then Monte Carlo the zero-score probability.
"""
import sys
import numpy as np
import mpmath as mp
from scipy.integrate import quad
from scipy.optimize import brentq

mp.mp.dps = 30
xa = mp.findroot(lambda x: (x**3 - 3 * x + 2) * mp.e**x - 3 * x, 0.4)
print("A: threshold", mp.nstr(xa, 12), " P(zero) =", mp.nstr(1 - (1 - xa) * mp.e**xa, 12))


def model(x):
    ex = np.exp(x)
    q = 1 - (1 - x) * ex  # P(opponent scores 0)

    def g(y):  # density of a positive score
        if x <= y <= 1: return ex * (y - x)
        if 1 < y <= 1 + x: return ex * (1 - x)
        if 1 + x < y <= 2: return ex * (2 - y)
        return 0.0

    pts = [x, 1, 1 + x]
    def Fpos(t):  # P(0 < Y < t)
        if t <= x: return 0.0
        return quad(g, x, min(t, 2), points=[p for p in pts if x < p < min(t, 2)], epsabs=1e-14)[0]

    def J(s):  # value of jumping at s: win prob, no ties possible with a positive score
        return q + quad(lambda v: Fpos(s + v), 0, 1, points=[x - s, 1 - s, 1 + x - s], epsabs=1e-13, limit=200)[0]
    return q, J


def indiff(x):
    q, J = model(x)
    # take one more step from x, then (being >= x) jump; overshooting 1 scores 0 (worth q/2)
    cont = quad(J, x, 1, epsabs=1e-13)[0] + x * (q / 2)
    return J(x) - cont


xb = brentq(indiff, 0.3, 0.5, xtol=1e-13)
print(f"B: threshold {xb:.12f}  P(zero) = {1 - (1 - xb) * np.exp(xb):.12f}")

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
n = 50_000_000
pos = np.zeros(n)
active = np.ones(n, bool)
while active.any():
    i = np.flatnonzero(active)
    pos[i] += rng.random(i.size)
    active[i] = pos[i] < xb
p = (pos > 1).mean()
print(f"MC P(zero) = {p:.6f} +/- {np.sqrt(p*(1-p)/n):.6f} (n={n:,})")
