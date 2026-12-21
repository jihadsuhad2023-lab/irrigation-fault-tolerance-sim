import json, numpy as np, sys
A=json.load(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"results_A.json"))); B=json.load(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"results_B.json"))); D={**A,**B}
rng=np.random.default_rng(2026)
def arr(key,m): return np.array([np.nan if r[m] is None else r[m] for r in D[key]],float)
def wins(key): return np.array([r["win"] for r in D[key]])
def cb(x,w,nb=2000):   # cluster bootstrap of the mean over weather windows
    u=np.unique(w); grp=[x[w==k] for k in u]; ms=[]
    for _ in range(nb):
        pick=rng.integers(0,len(u),len(u)); ms.append(np.nanmean(np.concatenate([grp[i] for i in pick])))
    return np.nanmean(x), np.percentile(ms,2.5), np.percentile(ms,97.5)
def row(key):
    d=D[key]; return dict(water=np.mean(arr(key,"water")),drain=np.mean(arr(key,"drain")),gt5=np.mean(arr(key,"drain")>5),below=np.mean(arr(key,"below_h")),
        ry=np.nanmean(arr(key,"rel_y")) if not np.all(np.isnan(arr(key,"rel_y"))) else np.nan, unmet=np.nanmean(arr(key,"unmet")) if not np.all(np.isnan(arr(key,"unmet"))) else np.nan)
V9=["none","stuck_low","stuck_high","frozen","disconnect","drift","double_stuck_low"]; CT=["median_prot","vote_prot","rel","s3a","s3f","s3m"]
out=[]
for plant in ("bucket","two"):
    out.append(f"\n### E1 {plant} (100 seeds 7000-7099): water mm | drain mm | P(drain>5mm) | h below TL | unmet mm | rel yield")
    for sc in V9:
        for c in CT:
            r=row(f"E1|{plant}|{sc}|{c}")
            out.append(f"{sc:17s}{c:12s} {r['water']:6.1f} {r['drain']:6.2f} {r['gt5']:.2f} {r['below']:7.1f} {r['unmet']:6.1f} {r['ry']:.3f}")
    out.append(f"\n### E1 paired differences rel - median_prot ({plant}), cluster bootstrap 95% over weather windows")
    for sc in V9:
        for m in ("water","drain","below_h") + (("unmet",) if plant=="two" else ()):
            k1,k2=f"E1|{plant}|{sc}|rel",f"E1|{plant}|{sc}|median_prot"
            d=arr(k1,m)-arr(k2,m); mm,lo,hi=cb(d,wins(k1))
            out.append(f"{sc:17s}{m:8s} {mm:8.2f} [{lo:8.2f},{hi:8.2f}] {'SUPPORTED' if lo>0 or hi<0 else 'not excluded'}")
    out.append(f"\n### E2 closure T_safe=6h ({plant}): water | drain | gt5 | below | unmet | closed_h ; vs no closure")
    for sc in V9:
        for c in ("rel","median_prot"):
            r=row(f"E2|{plant}|{sc}|{c}"); r0=row(f"E1|{plant}|{sc}|{c}"); ch=np.mean(arr(f"E2|{plant}|{sc}|{c}","closed_h"))
            out.append(f"{sc:17s}{c:12s} {r['water']:6.1f} {r['drain']:6.2f} {r['gt5']:.2f} {r['below']:7.1f} {r['unmet']:6.1f} closed {ch:6.1f} h | no-closure: water {r0['water']:6.1f} below {r0['below']:6.1f} unmet {r0['unmet']:6.1f}")
out.append("\n### E3 rain stress (two-layer)")
for k in D:
    if k.startswith("E3rain"):
        r=row(k); out.append(f"{k:34s} {r['water']:6.1f} {r['drain']:6.2f} {r['gt5']:.2f} {r['below']:7.1f} {r['unmet']:6.1f} {r['ry']:.3f}")
out.append("\n### E4 (plant|condition|controller): first flag h (n detected/100) | pre-onset flagged cycles | recovery h | water | drain | below_h | unmet | degraded frac")
for k in D:
    if k.startswith("E4"):
        fh=[r["first_h"] for r in D[k] if r["first_h"] is not None]; rc=[r["rec_h"] for r in D[k] if r["rec_h"] is not None]; r=row(k)
        out.append(f"{k:36s} {np.mean(fh) if fh else float('nan'):6.1f}({len(fh):3d}) {np.mean(arr(k,'pre_fa')):6.1f} {np.mean(rc) if rc else float('nan'):6.1f}({len(rc):3d}) {r['water']:6.1f} {r['drain']:5.2f} {r['below']:6.1f} {r['unmet']:6.1f} {np.mean(arr(k,'deg_frac')):.2f}")
open("RESULTS_SUMMARY.txt","w").write("\n".join(out)); print("\n".join(out))
