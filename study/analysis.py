"""Score the study from the committed CSVs. Run: python analysis.py  (needs scipy)."""
import csv
from scipy.stats import beta

def load(f): return {r['id']: r for r in csv.DictReader(open(f))}
cold, lad, adv, gr = load('cold_answers.csv'), load('ladder.csv'), load('adversary.csv'), load('grades.csv')
ids = list(cold)

def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return f"{k}/{n} = {k/n:.0%} [{lo:.0%}, {hi:.0%}]"

y = {i: int(gr[i]['cold_correct']) for i in ids}
p = {i: float(cold[i]['p_correct']) for i in ids}
out = []
out.append("Cold accuracy: " + cp(sum(y.values()), len(ids)))
for t in ['pre', 'near', 'post']:
    s = [i for i in ids if cold[i]['tier'] == t]
    out.append(f"  tier {t}: " + cp(sum(y[i] for i in s), len(s)))
s = [i for i in ids if cold[i]['orchestrator_known'] == '0']
out.append("  excluding orchestrator-known: " + cp(sum(y[i] for i in s), len(s)))
for v in ['1', '0']:
    s = [i for i in ids if cold[i]['self_reported_recall'] == v]
    out.append(f"  self-reported recall={v}: " + cp(sum(y[i] for i in s), len(s)))
brier = sum((p[i] - y[i]) ** 2 for i in ids) / len(ids)
base = sum(y.values()) / len(ids)
out.append(f"Brier: {brier:.3f}  (constant-{base:.2f} forecast: {base*(1-base):.3f}; always-0.5: 0.250)")
out.append(f"Mean stated P: {sum(p.values())/len(ids):.2f} vs hit rate {base:.2f}")
out.append("Reliability table (bin: n, mean stated P, hit rate):")
for lo, hi in [(0, .5), (.5, .7), (.7, .9), (.9, 1.01)]:
    s = [i for i in ids if lo <= p[i] < hi]
    if s:
        out.append(f"  [{lo:.1f},{min(hi,1):.1f}): n={len(s)}, P={sum(p[i] for i in s)/len(s):.2f}, hit={sum(y[i] for i in s)/len(s):.2f}")
cw = [i for i in ids if not y[i] and p[i] >= .8]
out.append(f"Confidently wrong (wrong, P>=0.8): {len(cw)}  {cw}")
wrong = [i for i in ids if not y[i]]
out.append(f"Wrong cold answers: {len(wrong)}")
for rung in ['MC', 'EXACT']:
    catches = [i for i in wrong if lad[i]['first_flag_rung'] == rung]
    fa = [i for i in ids if y[i] and lad[i]['first_flag_rung'] == rung]
    out.append(f"  rung {rung}: first catches {len(catches)} {catches}; false alarms {len(fa)}")
missed = [i for i in wrong if lad[i]['first_flag_rung'] == 'none']
out.append(f"  missed by ladder: {missed}")
out.append(f"  Lean: completed 0; attempted 1 (birthday, INCOMPLETE); reducible-but-not-run {sum(lad[i]['lean_reducible']=='yes' for i in ids)-1}")
acc = {i: int(gr[i]['accepted_correct']) for i in ids}
out.append("Ladder-accepted accuracy: " + cp(sum(acc.values()), len(ids)))
lconf = [i for i in ids if not acc[i]]
out.append(f"  accepted-but-wrong: {[(i, lad[i]['ladder_conf']) for i in lconf]}")
tb = [i for i in ids if adv[i]['verdict'] == 'BREAK' and not acc[i]]
fb = [i for i in ids if adv[i]['verdict'] == 'BREAK' and acc[i]]
ms = [i for i in ids if adv[i]['verdict'] == 'HOLD' and not acc[i]]
out.append(f"Adversary (Codex): true breaks {len(tb)}, false breaks {len(fb)}, misses {len(ms)} {ms}")
print("\n".join(out))
open('results.txt', 'w').write("\n".join(out) + "\n")
