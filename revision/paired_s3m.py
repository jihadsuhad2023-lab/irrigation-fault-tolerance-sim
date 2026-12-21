"""Paired differences water-matched sensor-free schedule (s3m) minus proposed controller (rel), two-layer plant, fault-free,
seeds 7000-7099 (journal request, December 2026). Writes paired_s3m.json. Intervals: bootstrap over distinct weather windows
(83 clusters) and over seeds; 20000 resamples; fixed seed. Run: python paired_s3m.py (from this folder)."""
import json, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, "results_A.json")))
A = d["E1|two|none|s3m"]; B = d["E1|two|none|rel"]
assert all(a["win"] == b["win"] for a, b in zip(A, B))
win = np.array([a["win"] for a in A]); rng = np.random.default_rng(20261219)
def boot(x, nrep=20000):
    u = np.unique(win); idx = {w: np.where(win == w)[0] for w in u}; m = np.empty(nrep)
    for r in range(nrep):
        ch = rng.choice(u, len(u), replace=True); m[r] = x[np.concatenate([idx[w] for w in ch])].mean()
    return np.percentile(m, [2.5, 97.5])
out = {}
for key in ("water", "unmet", "rel_y"):
    a = np.array([x[key] for x in A], float); b = np.array([x[key] for x in B], float); diff = a - b
    ci = boot(diff); sci = np.percentile([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(20000)], [2.5, 97.5])
    out[key] = dict(s3m=round(a.mean(), 4), proposed=round(b.mean(), 4), diff=round(diff.mean(), 4), ci_window_clusters=[round(float(v), 4) for v in ci],
                    ci_seeds=[round(float(v), 4) for v in sci], paired_dominance=round(float(((diff > 0).sum() - (diff < 0).sum()) / len(diff)), 2), n_seeds=len(diff), n_windows=int(len(np.unique(win))))
json.dump(out, open(os.path.join(H, "paired_s3m.json"), "w"), indent=1); print(json.dumps(out, indent=1))
