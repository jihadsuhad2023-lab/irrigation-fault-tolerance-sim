"""Time of the first flag, counted from the START OF THE RUN (cycle 0), for a stuck-low probe present from the first cycle
(comm_fault=True), seeds 7000-7099, proposed controller (rel) and the version without commissioning (rel_nocal).
In results_A/B 'first_h' is counted from the start of the evaluation window (day 5, cycle 480): it is 0 when the probe is already
flagged at that time. Run: python first_flag_commissioning.py [nseeds] (from this folder; ~40 s for 100 seeds)."""
import os, sys, json, shutil, tempfile, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
work = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "data", "weather_hillah.csv"), work); os.chdir(work)
sys.path.insert(0, os.path.join(ROOT, "code")); import rsim
ns = rsim.build("test"); out = {}
for c in ("rel", "rel_nocal"):
    first = []; who = []
    for s in range(7000, 7000 + n):
        o = rsim.rsim(ns, c, "stuck_low", s, comm_fault=True, trace=True); F = np.array(o["trace_flags"]); a = F.any(axis=1)
        t0 = int(np.argmax(a)) if a.any() else -1; first.append(t0); who.append("".join(str(int(v)) for v in F[t0]) if t0 >= 0 else "none")
    f = np.array(first); ok = f >= 0
    out[c] = dict(first_flag_cycle=first, flags_at_first_flag=who, runs_flagged=int(ok.sum()), min_cycle=int(f[ok].min()), median_cycle=float(np.median(f[ok])), max_cycle=int(f[ok].max()),
                  min_h=float(f[ok].min()) * ns["DT_H"], median_h=float(np.median(f[ok])) * ns["DT_H"], max_h=float(f[ok].max()) * ns["DT_H"])
if n == 100: json.dump(out, open(os.path.join(H, "first_flag_commissioning.json"), "w"))
print({c: {k: v for k, v in out[c].items() if k not in ("first_flag_cycle", "flags_at_first_flag")} for c in out})
