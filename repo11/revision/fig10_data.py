import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _R=_os.path.join(_H,'..','revision'); _C=_os.path.join(_H,'..','code')
import sys, json, numpy as np
sys.path.insert(0,_C); import harness
ns=harness.load("test"); run=ns["run"]; out={}
for sc in ("none","stuck_low","stuck_high","frozen","drift","drift_slow","drift_up"):
    A=[run("reliab",sc,s) for s in range(1000,1100)]; B=[run("median",sc,s) for s in range(1000,1100)]
    dw=np.array([a[0]-b[0] for a,b in zip(A,B)]); dh=np.array([a[5]-b[5] for a,b in zip(A,B)])
    ci=lambda d:(d.mean(), d.mean()-1.96*d.std(ddof=1)/10, d.mean()+1.96*d.std(ddof=1)/10)
    out[sc]=dict(water=ci(dw),hours=ci(dh)); print(sc,out[sc],flush=True)
json.dump(out,open(_os.path.join(_R,"fig10_data.json"),"w"))
