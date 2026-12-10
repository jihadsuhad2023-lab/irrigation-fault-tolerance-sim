import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _R=_os.path.join(_H,'..','revision'); _C=_os.path.join(_H,'..','code')
import sys, json, numpy as np
sys.path.insert(0,_C); import harness
ns=harness.load("test"); run=ns["run"]; VS=np.array(ns["VALID_STARTS"]); DATES=ns["DATES"]
def start(seed):
    rw=np.random.default_rng(seed+10_000); return int(VS[int(rw.integers(0,len(VS)))])
seeds=list(range(1000,1100)); st=np.array([start(s) for s in seeds]); yr=np.array([DATES[s].year for s in st])
# overlap clusters
order=np.argsort(st); comp=np.zeros(100,int); c=0
for k,i in enumerate(order):
    if k>0 and st[i]-st[order[k-1]]>=ns["DAYS"]: c+=1
    comp[i]=c
info=dict(valid_windows=int(len(VS)),distinct_starts=int(len(set(st))),clusters=int(comp.max()+1),years=dict(zip(*[x.tolist() for x in np.unique(yr,return_counts=True)])))
print(info)
res={}
for sc in ("none","stuck_low","stuck_high","double_stuck_low"):
    for c_ in ("median","reliab","median_adapt","reliab_adapt"):
        R=[run(c_,sc,s) for s in seeds]
        res[f"{sc}|{c_}"]=dict(water=[r[0] for r in R],drain=[r[1] for r in R],below_raw=[r[6] for r in R])
json.dump(dict(info=info,st=st.tolist(),yr=yr.tolist(),comp=comp.tolist(),res=res),open(_os.path.join(_R,"r25.json"),"w"))
print("done")
