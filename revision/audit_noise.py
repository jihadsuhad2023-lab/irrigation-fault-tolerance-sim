import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _R=_os.path.join(_H,'..','revision'); _C=_os.path.join(_H,'..','code')
import sys, numpy as np
sys.path.insert(0,_C); import harness
for nsd in (0.006,0.012):
    ns=harness.load("dev",noise_sd=nsd); ns["LOGFLAGS"]=True
    run,SPD,N=ns["run"],ns["SPD"],ns["N"]
    runs_alarm=0; fl=0; cyc=0
    for seed in range(6000,6020):
        ns["FLAGLOG"].clear(); run("reliab","none",seed); F=np.array(ns["FLAGLOG"])
        fl+=int(F.sum()); cyc+=F.size; runs_alarm+=int(F.any())
    print("noise",nsd,"runs with alarm",runs_alarm,"/20; flagged probe-cycles",fl,"of",cyc)
# threshold override frequency
import pandas as pd
ns=harness.load("test"); P=ns["P"];FC=ns["FC"];PWP=ns["PWP"]
etc=np.concatenate([np.asarray(v) for v in ns["WX"].values()]) if "WX" in ns and isinstance(ns["WX"],dict) else None
print([k for k in ns if k.lower().startswith(("et","wx","wea","day"))][:20])
