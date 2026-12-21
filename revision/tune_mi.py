import os as _os, sys, json, itertools, numpy as np
_H=_os.path.dirname(_os.path.abspath(__file__)); sys.path.insert(0,_os.path.join(_H,'..','code')); import rsim
ns=rsim.build("test"); MI=ns["CT"]["mi"]; res=[]
for Q,K,Hh in itertools.product((1e-7,1e-6,1e-5),(0.5,1.0,1.5),(4.0,8.0,16.0)):
    MI.Q,MI.K,MI.H=Q,K,Hh
    f=[rsim.rsim(ns,"mi","none",s) for s in range(7500,7530)]; l=[rsim.rsim(ns,"mi","stuck_low",s) for s in range(7500,7530)]
    fa=sum((x["pre_fa"]>0) or (x["flag_frac"]>0) for x in f); det=sum(x["first_h"] is not None for x in l)
    res.append(dict(Q=Q,K=K,H=Hh,false_alarm_runs=int(fa),detected=det,water=float(np.mean([x["water"] for x in f]))))
    print(res[-1],flush=True)
ok=[r for r in res if r["false_alarm_runs"]==0 and r["detected"]==30]
best=sorted(ok,key=lambda r:(r["H"],r["Q"],r["water"]))[0] if ok else None
print("CHOSEN",best); json.dump(dict(grid=res,chosen=best),open(_os.path.join(_H,"mi_tuning.json"),"w"),indent=1)
