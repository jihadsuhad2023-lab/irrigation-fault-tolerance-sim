import os as _os, sys, json, time, numpy as np
_H=_os.path.dirname(_os.path.abspath(__file__)); sys.path.insert(0,_os.path.join(_H,'..','code')); import rsim
ns=rsim.build("test"); out={}; seeds=range(7000,7100)
SC=[("none",{}),("stuck_low",{}),("stuck_high",{}),("frozen",{}),("drift",{}),("double_stuck_low",{}),("shared-0.04",dict(shared=-0.04)),("shared+0.04",dict(shared=0.04)),("commissioning",dict(shared_from_start=False))]
for plant in ("bucket","two"):
    for name,kw in SC:
        scen = "none" if name.startswith("shared") else ("stuck_low" if name=="commissioning" else name)
        for c in ("mi","rel","median_prot"):
            k=dict(kw)
            if name=="commissioning": k["comm_fault"]=True
            out[f"{plant}|{name}|{c}"]=[rsim.rsim(ns,c,scen,s,plant=plant,**k) for s in seeds]
        print(plant,name,flush=True)
json.dump(out,open(_os.path.join(_H,"results_MI.json"),"w"),default=float)
