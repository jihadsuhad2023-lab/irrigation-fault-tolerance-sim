import json, numpy as np
D=json.load(open("r25.json")); res=D["res"]; st=np.array(D["st"]); yr=np.array(D["yr"]); rng=np.random.default_rng(5)
def a(sc,c,m): return np.array(res[f"{sc}|{c}"][m],float)
def boot(x,w,nb=2000):
    u=np.unique(w); g=[x[w==k] for k in u]; ms=[np.mean(np.concatenate([g[i] for i in rng.integers(0,len(u),len(u))])) for _ in range(nb)]
    return np.percentile(ms,2.5),np.percentile(ms,97.5)
def pcd(d): return (np.sum(d>0)-np.sum(d<0))/len(d)   # paired Cliff's-type dominance of differences
out=[]
def stat(name,d):
    lo,hi=boot(d,st); per=[(y,d[yr==y].mean(),np.percentile([d[yr==y][rng.integers(0,(yr==y).sum(),(yr==y).sum())].mean() for _ in range(1000)],[2.5,97.5])) for y in (2024,2025)]
    out.append(f"{name:62s} mean {d.mean():8.2f} win-cluster CI [{lo:8.2f},{hi:8.2f}] paired-dom {pcd(d):+.2f} | "+" ".join(f"{y}: {m:7.2f} [{c[0]:6.2f},{c[1]:6.2f}]" for y,m,c in per))
for sc in ("none","stuck_low","stuck_high","double_stuck_low"):
    for m in ("water","drain"):
        stat(f"{sc} reliab_adapt - median_adapt {m}",a(sc,"reliab_adapt",m)-a(sc,"median_adapt",m))
    stat(f"{sc} drain>5 reliab_adapt - median_adapt (prob)",(a(sc,"reliab_adapt","drain")>5).astype(float)-(a(sc,"median_adapt","drain")>5).astype(float))
    ia=(a(sc,"reliab_adapt","drain")-a(sc,"median_adapt","drain"))-(a(sc,"reliab","drain")-a(sc,"median","drain"))
    stat(f"{sc} interaction (rel-med)adapt - (rel-med)fixed drain",ia)
    ib=(a(sc,"reliab_adapt","below_raw")-a(sc,"median_adapt","below_raw"))-(a(sc,"reliab","below_raw")-a(sc,"median","below_raw"))
    stat(f"{sc} interaction below_RAW h",ib)
open("R25_STATS.txt","w").write("\n".join(out)); print("\n".join(out))
