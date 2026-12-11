"""Beside the Point (Jane Street, Nov 2024): closed form, deterministic quadrature, Monte Carlo.
Red R and blue B uniform in the unit square. Let S be the side nearest B. Event: some point
on S is equidistant from R and B. On a line, |P-B|^2 - |P-R|^2 is linear in P, so the event
holds iff that quantity has different signs at S's two endpoints.
"""
import sys
import numpy as np
import mpmath as mp

closed = (1 + 2 * mp.pi - mp.log(4)) / 12
print("closed form   ", mp.nstr(closed, 12))


def event(bx, by, rx, ry):
    # nearest side for each blue point; endpoints E1, E2 of that side
    d = np.stack([bx, 1 - bx, by, 1 - by])  # left, right, bottom, top
    s = d.argmin(0)
    # left: (0,0)-(0,1); right: (1,0)-(1,1); bottom: (0,0)-(1,0); top: (0,1)-(1,1)
    e1x = np.select([s == 0, s == 1, s == 2, s == 3], [0, 1, 0, 0]).astype(float)
    e1y = np.select([s == 0, s == 1, s == 2, s == 3], [0, 0, 0, 1]).astype(float)
    e2x = np.select([s == 0, s == 1, s == 2, s == 3], [0, 1, 1, 1]).astype(float)
    e2y = np.select([s == 0, s == 1, s == 2, s == 3], [1, 1, 0, 1]).astype(float)
    f1 = (e1x - bx) ** 2 + (e1y - by) ** 2 - (e1x - rx) ** 2 - (e1y - ry) ** 2
    f2 = (e2x - bx) ** 2 + (e2y - by) ** 2 - (e2x - rx) ** 2 - (e2y - ry) ** 2
    return (f1 * f2) <= 0


# Deterministic: by symmetry put B in the octant 0<=bx<=1/2, bx<=by<=1/2 (nearest side = left).
# For fixed B and red x, each endpoint condition is a disk condition => a y-interval; the
# event set is the XOR of two intervals. Integrate red-x and B with Gauss-Legendre.
def interval(cx, cy, r2, rx):
    # {ry in [0,1] : (rx-cx)^2 + (ry-cy)^2 < r2}
    t = r2 - (rx - cx) ** 2
    t = np.maximum(t, 0)
    lo = np.clip(cy - np.sqrt(t), 0, 1); hi = np.clip(cy + np.sqrt(t), 0, 1)
    return lo, hi


def area(bx, by, gx, gw):
    # E1=(0,0), E2=(0,1). red closer to E_i than blue <=> inside disk centred E_i radius |B-E_i|
    r1 = bx * bx + by * by; r2 = bx * bx + (1 - by) ** 2
    l1, h1 = interval(0.0, 0.0, r1, gx); l2, h2 = interval(0.0, 1.0, r2, gx)
    a = h1 - l1; b = h2 - l2
    inter = np.maximum(0, np.minimum(h1, h2) - np.maximum(l1, l2))
    return np.sum(gw * (a + b - 2 * inter))


def gl(n, a, b):
    x, w = np.polynomial.legendre.leggauss(n)
    return (b - a) / 2 * x + (a + b) / 2, (b - a) / 2 * w


def quad(n_red, n_b):
    # split red-x at kinks: x = sqrt(r1), sqrt(r2) (disk edges) handled by many panels
    tot = 0.0
    U, Wu = gl(n_b, 0, 0.5)  # bx
    for bx, wbx in zip(U, Wu):
        V, Wv = gl(n_b, bx, 0.5)  # by in [bx, 1/2]
        for by, wby in zip(V, Wv):
            r1 = np.sqrt(bx * bx + by * by); r2 = np.sqrt(bx * bx + (1 - by) ** 2)
            br = sorted({0.0, min(r1, 1.0), min(r2, 1.0), 1.0})
            a = 0.0
            for lo, hi in zip(br[:-1], br[1:]):
                if hi > lo:
                    gx, gw = gl(n_red, lo, hi)
                    a += area(bx, by, gx, gw)
            tot += wbx * wby * a
    return tot / (1 / 8)  # octant area = 1/8


for nr, nb in [(40, 60), (80, 120)]:
    print(f"quadrature n_red={nr} n_b={nb}: {quad(nr, nb):.12f}")

rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
hits = 0; n = 0
for _ in range(20):
    m = 10_000_000
    b = rng.random((2, m)); r = rng.random((2, m))
    hits += event(b[0], b[1], r[0], r[1]).sum(); n += m
p = hits / n
print(f"MC {p:.6f} +/- {np.sqrt(p*(1-p)/n):.6f} (n={n:,})")
