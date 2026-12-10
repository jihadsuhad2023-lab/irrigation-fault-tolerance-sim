import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _R=_os.path.join(_H,'..','revision'); _C=_os.path.join(_H,'..','code')
import sys, json, numpy as np
sys.path.insert(0,_C); import harness
ns=harness.load("test"); ns["LOGFLAGS"]=True
run,SPD,ONSET,N=ns["run"],ns["SPD"],ns["ONSET"],ns["N"]
res={"first_h":[], "water":[], "drain":[], "stress":[]}
for seed in range(1000,1100):
    ns["FLAGLOG"].clear(); o=run("reliab_adapt","double_stuck_low",seed); F=np.array(ns["FLAGLOG"])[ONSET:]
    fh=[]
    for p in range(N):
        idx=np.where(F[:,p])[0]; fh.append(idx[0]*0.25 if len(idx) else None)
    res["first_h"].append(fh); res["water"].append(o[0]); res["drain"].append(o[1]); res["stress"].append(o[2])
fh=res["first_h"]
for p in range(N):
    v=[x[p] for x in fh if x[p] is not None]
    print("probe",p,"detected",len(v),"/100","mean %.2f h median %.2f max %.2f"%(np.mean(v),np.median(v),np.max(v)) if v else "")
# order: healthy probe flagged after both faulty?
h=[x[2] for x in fh]; f=[max(x[0],x[1]) for x in fh if x[0] is not None and x[1] is not None]
print("healthy flagged by end:",sum(1 for x in h if x is not None))
print("healthy flag delay (h after onset): mean %.2f median %.2f min %.2f max %.2f"%(np.mean([x for x in h if x is not None]),np.median([x for x in h if x is not None]),min(x for x in h if x is not None),max(x for x in h if x is not None)))
print("both faulty flagged first:", sum(1 for x in fh if x[2] is not None and x[0] is not None and x[1] is not None and x[2]>=max(x[0],x[1])))
print("water mean",np.mean(res["water"]),"drain mean",np.mean(res["drain"]),"stress",np.mean(res["stress"]))
json.dump(res,open(_os.path.join(_R,"audit_double.json"),"w"))
