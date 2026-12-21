"""Probe-level traces (R1-8): per 15-min cycle, per-probe flag, degraded-mode state and valve command.
Double fault (probes 0,1 stuck low): held-out seeds 1000-1019 (v9 'rel' controller).
Doubled-noise false-alarm audit: seeds 6000-6019 at noise SD 0.006 and 0.012, no fault.
Output: traces/*.npz (compressed) + traces/index.json. Run with working directory = data/."""
import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _C=_os.path.join(_H,'..','code'); _T=_os.path.join(_H,'..','traces')
import sys, json, numpy as np
sys.path.insert(0,_C); import rsim
_os.makedirs(_T,exist_ok=True); idx={}
def dump(name,ns,cname,scen,seeds,**kw):
    F=[];D=[];V=[]
    for s in seeds:
        o=rsim.rsim(ns,cname,scen,s,trace=True,**kw); F.append(o["trace_flags"]); D.append(o["trace_degraded"]); V.append(o["trace_valve"])
    np.savez_compressed(_os.path.join(_T,name+".npz"),seeds=np.array(list(seeds)),flags=np.array(F,bool),degraded=np.array(D,bool),valve=np.array(V,np.float32))
    idx[name]=dict(controller=cname,scenario=scen,seeds=[min(seeds),max(seeds)],shape_flags="[seed, cycle, probe]",**{k:v for k,v in kw.items()})
ns=rsim.build("test")
dump("double_fault_rel",ns,"rel","double_stuck_low",range(1000,1020))
dump("double_fault_median_prot",ns,"median_prot","double_stuck_low",range(1000,1020))
for nsd in (0.006,0.012):
    n2=rsim.build("dev")
    dump(f"noise_{nsd}_rel_nofault",n2,"rel","none",range(6000,6020),noise_sd=nsd)
json.dump(idx,open(_os.path.join(_T,"index.json"),"w"),indent=1)
print("traces written:",list(idx))
