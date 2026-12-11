"""Robot Tug-of-War (Jane Street, Aug 2021): two methods + Monte Carlo.
Model: A pulls first (toward +), B toward -, alternating; each pull moves U[0,1].
A wins when the marker passes +1/2, B when it passes -1/2. Find start x with P(A wins)=1/2.
"""
import sys
import numpy as np
import mpmath as mp

mp.mp.dps = 30

# Method 1: closed form from f'' = -f, f'(x) = f(-x), f(1/2) = 1
x_closed = mp.asin(mp.sin(mp.mpf(1) / 2 + mp.pi / 4) / 2) - mp.pi / 4
print("closed form   x =", mp.nstr(x_closed, 15))

# Method 2: discretise the integral equation directly (no ODE step)
# f(x) = (x + 1/2) + int_x^{1/2} [1 - f(-y)] dy  on [-1/2, 1/2], fixed-point iteration.
N = 20001
xs = np.linspace(-0.5, 0.5, N)
h = xs[1] - xs[0]
f = np.full(N, 0.5)
for _ in range(400):
    g = 1 - f[::-1]  # g(y) = 1 - f(-y) on the same grid
    # cumulative trapezoid from x to 1/2
    c = np.concatenate([[0], np.cumsum((g[1:] + g[:-1]) * h / 2)])
    tail = c[-1] - c
    fn = (xs + 0.5) + tail
    if np.max(np.abs(fn - f)) < 1e-15:
        f = fn
        break
    f = fn
i = np.searchsorted(f, 0.5)
x_num = xs[i - 1] + (0.5 - f[i - 1]) * h / (f[i] - f[i - 1])
print("integral eq.  x =", f"{x_num:.12f}")

# Monte Carlo sanity: P(A wins) at the closed-form x
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
n = 20_000_000
pos = np.full(n, float(x_closed))
alive = np.ones(n, bool)
awin = np.zeros(n, bool)
turn = 1
while alive.any():
    idx = np.flatnonzero(alive)
    pos[idx] += turn * rng.random(idx.size)
    won_a = pos[idx] > 0.5
    won_b = pos[idx] < -0.5
    awin[idx[won_a]] = True
    alive[idx[won_a | won_b]] = False
    turn = -turn
p = awin.mean()
print(f"MC P(A wins) at x = {p:.5f} +/- {np.sqrt(p*(1-p)/n):.5f} (n={n:,})")
