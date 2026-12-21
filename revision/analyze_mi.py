import os, json, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(os.path.join(H,"results_MI.json"))); rng=np.random.default_rng(11)
def cb(d,w,nb=2000):
    u=np.unique(w); idx={x:np.where(w==x)[0] for x in u}; bs=[]
    for _ in range(nb):
        pick=rng.choice(u,len(u)); bs.append(np.mean(np.concatenate([d[idx[p]] for p in pick])))
    return np.percentile(bs,[2.5,97.5])
out=["### MI baseline (Chowdhury-style, simplified): paired difference rel - mi (negative water/drain/below = rel lower), 95% CI over weather-window clusters"]
for plant,fields in (("bucket",("water","drain","below_h")),("two",("water","drain","below_h","rel_y"))):
    for sc in ("none","stuck_low","stuck_high","frozen","drift","double_stuck_low","shared-0.04","shared+0.04","commissioning"):
        a=D[f"{plant}|{sc}|rel"]; b=D[f"{plant}|{sc}|mi"]; w=np.array([x["win"] for x in a])
        row=[]
        for f in fields:
            d=np.array([x[f]-y[f] for x,y in zip(a,b)],float); lo,hi=cb(d,w); row.append(f"{f} {d.mean():+.2f} [{lo:+.2f},{hi:+.2f}]{'*' if lo>0 or hi<0 else ''}")
        out.append(f"{plant:6s} {sc:18s} "+" | ".join(row))
out.append("* = interval excludes zero")
open(os.path.join(H,"MI_STATS.txt"),"w").write("\n".join(out)); print("\n".join(out))
