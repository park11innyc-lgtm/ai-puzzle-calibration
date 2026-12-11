"""Robot Baseball (Jane Street, Oct 2025).
Each pitch: pitcher picks ball/strike, batter picks wait/swing, simultaneously.
ball+wait -> ball; strike+wait -> strike; ball+swing -> strike;
strike+swing -> home run (4 pts) w.p. p, else strike. 4 balls = walk (1 pt), 3 strikes = 0.
Zero-sum: batter maximises expected score. q(p) = P(at-bat reaches 3-2) in equilibrium.
Asked: max over p of q(p), 10 dp.

Method A: closed-form 2x2 mixed equilibrium per count (mpmath, 40 digits), maximise q(p).
Method B: solve each count's matrix game by linear programming (scipy), grid + refine on p.
Monte Carlo: simulate at-bats with the equilibrium mixes at the optimal p.
"""
import sys
import numpy as np
import mpmath as mp
from scipy.optimize import linprog, minimize_scalar

mp.mp.dps = 40


def solve2x2(M):
    """Zero-sum, row player (pitcher) minimises, col player (batter) maximises.
    Rows: ball, strike. Cols: wait, swing. Returns value, P(strike), P(swing)."""
    (a, b), (c, d) = M
    # pure saddle check
    for i in range(2):
        for j in range(2):
            if M[i][j] == max(M[i]) and M[i][j] == min(M[0][j], M[1][j]):
                return M[i][j], mp.mpf(i), mp.mpf(j)
    den = a - b - c + d
    # pitcher strike prob y: batter indifferent: (1-y)a + y c = (1-y) b + y d
    y = (a - b) / (a - b - c + d)
    # batter swing prob z: pitcher indifferent: (1-z)a + z b = (1-z) c + z d
    z = (a - c) / (a - b - c + d)
    v = (a * d - b * c) / den
    return v, y, z


def equilibrium_A(p):
    V = {}; Y = {}; Z = {}
    for b in range(4, -1, -1):
        for s in range(3, -1, -1):
            if b == 4: V[b, s] = mp.mpf(1); continue
            if s == 3: V[b, s] = mp.mpf(0); continue
            M = [[V[b + 1, s], V[b, s + 1]],
                 [V[b, s + 1], 4 * p + (1 - p) * V[b, s + 1]]]
            V[b, s], Y[b, s], Z[b, s] = solve2x2(M)
    return V, Y, Z


def reach_full(Y, Z, p, lib=mp):
    P = {(0, 0): lib.mpf(1) if lib is mp else 1.0}
    for tot in range(0, 5):
        for b in range(0, 4):
            s = tot - b
            if not (0 <= s <= 2) or (b, s) == (3, 2) or (b, s) not in P: continue
            y, z = Y[b, s], Z[b, s]
            pb = (1 - y) * (1 - z)
            ps = (1 - y) * z + y * (1 - z) + y * z * (1 - p)
            if b + 1 <= 3: P[b + 1, s] = P.get((b + 1, s), 0) + P[b, s] * pb
            if s + 1 <= 2: P[b, s + 1] = P.get((b, s + 1), 0) + P[b, s] * ps
    return P.get((3, 2), 0)


def qA(p):
    p = mp.mpf(p)
    V, Y, Z = equilibrium_A(p)
    return reach_full(Y, Z, p)


# maximise with golden-section in mpmath
lo, hi = mp.mpf("0.05"), mp.mpf("0.6")
gr = (mp.sqrt(5) - 1) / 2
c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
fc, fd = qA(c), qA(d)
for _ in range(120):
    if fc > fd: hi, d, fd = d, c, fc; c = hi - gr * (hi - lo); fc = qA(c)
    else: lo, c, fc = c, d, fd; d = lo + gr * (hi - lo); fd = qA(d)
pA = (lo + hi) / 2
print("A: p* =", mp.nstr(pA, 12), " max q =", mp.nstr(qA(pA), 14))


def lp_game(M):
    """Batter (cols) maximises; solve max v s.t. M x >= v for both pitcher rows."""
    M = np.array(M, float)
    # variables x_wait, x_swing, v ; maximise v
    res = linprog(c=[0, 0, -1], A_ub=np.c_[-M, np.ones(2)], b_ub=[0, 0],
                  A_eq=[[1, 1, 0]], b_eq=[1], bounds=[(0, 1), (0, 1), (None, None)], method="highs")
    swing = res.x[1]; v = res.x[2]
    # pitcher: minimise w s.t. y^T M <= w for both batter cols
    res2 = linprog(c=[0, 0, 1], A_ub=np.c_[M.T, -np.ones(2)], b_ub=[0, 0],
                   A_eq=[[1, 1, 0]], b_eq=[1], bounds=[(0, 1), (0, 1), (None, None)], method="highs")
    strike = res2.x[1]
    return v, strike, swing


def qB(p, ret=False):
    V = {}; Y = {}; Z = {}
    for b in range(4, -1, -1):
        for s in range(3, -1, -1):
            if b == 4: V[b, s] = 1.0; continue
            if s == 3: V[b, s] = 0.0; continue
            M = [[V[b + 1, s], V[b, s + 1]], [V[b, s + 1], 4 * p + (1 - p) * V[b, s + 1]]]
            V[b, s], Y[b, s], Z[b, s] = lp_game(M)
    q = reach_full(Y, Z, p, lib=np)
    return (q, Y, Z, V) if ret else q


grid = np.linspace(0.01, 0.99, 197)
g = [qB(p) for p in grid]
p0 = grid[int(np.argmax(g))]
r = minimize_scalar(lambda p: -qB(p), bounds=(p0 - 0.01, p0 + 0.01), method="bounded", options={"xatol": 1e-10})
print(f"B: p* = {r.x:.9f}  max q = {-r.fun:.12f}")

q, Y, Z, V = qB(r.x, ret=True)
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
n = 20_000_000
b = np.zeros(n, int); s = np.zeros(n, int); live = np.ones(n, bool); full = np.zeros(n, bool)
while live.any():
    i = np.flatnonzero(live)
    full[i[(b[i] == 3) & (s[i] == 2)]] = True
    y = np.vectorize(lambda bb, ss: Y[bb, ss])(b[i], s[i])
    z = np.vectorize(lambda bb, ss: Z[bb, ss])(b[i], s[i])
    strike = rng.random(i.size) < y; swing = rng.random(i.size) < z
    hr = strike & swing & (rng.random(i.size) < r.x)
    ball = ~strike & ~swing
    b[i] += ball; s[i] += ~ball & ~hr
    live[i] = ~hr & (b[i] < 4) & (s[i] < 3)
qm = full.mean()
print(f"MC P(full count) = {qm:.5f} +/- {np.sqrt(qm*(1-qm)/n):.5f} (n={n:,}); batter EV at 0-0 = {V[0,0]:.6f}")
