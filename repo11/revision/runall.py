import os as _os
_H=_os.path.dirname(_os.path.abspath(__file__)); _R=_os.path.join(_H,'..','revision'); _C=_os.path.join(_H,'..','code')
import sys, json, time, numpy as np
sys.path.insert(0,_C); import rsim
part=sys.argv[1]
ns=rsim.build("test"); cal=json.load(open(_os.path.join(_R,"s3m_calibration.json")))
seeds=range(7000,7100); out={}; t0=time.time()
def go(key, cname, scen, plant, **kw):
    if cname=="s3m": kw["gain"]=cal[plant]["gain"]
    out[key]=[rsim.rsim(ns,cname,scen,s,plant=plant,**kw) for s in seeds]
    print(key, "%.0fs"%(time.time()-t0), flush=True)
V9=["none","stuck_low","stuck_high","frozen","disconnect","drift","double_stuck_low"]
if part=="A":   # E1 + E2 on the v9 plant and the independent plant
    for plant in ("bucket","two"):
        for sc in V9:
            for c in ("median_prot","vote_prot","rel","s3a","s3f","s3m"):
                go(f"E1|{plant}|{sc}|{c}",c,sc,plant)
    for plant in ("bucket","two"):
        for sc in V9:
            for c in ("rel","median_prot"):
                go(f"E2|{plant}|{sc}|{c}",c,sc,plant,tsafe=24)
if part=="B":   # E3 stress (rain, dropout) + E4
    for sc in ("none","stuck_low"):
        for c in ("median_prot","rel","s3a","s3m"): go(f"E3rain|two|{sc}|{c}",c,sc,"two",rain=True)
    E4=[("bias+0.02",dict(shared=0.02,)),("bias+0.04",dict(shared=0.04)),("bias-0.02",dict(shared=-0.02)),("bias-0.04",dict(shared=-0.04)),
        ("cdrift+0.003",dict(cdrift=0.003)),("cdrift-0.003",dict(cdrift=-0.003)),("dropout",dict(dropout=True)),
        ("comm_fault",dict(comm_fault=True)),("recovery",dict(recover_after=5))]
    for name,kw in E4:
        scen = "stuck_low" if name in ("comm_fault","recovery") else "none"
        for c in ("rel","rel_nocal","median_prot","s3a"):
            go(f"E4|two|{name}|{c}",c,scen,"two",**kw)
            go(f"E4|bucket|{name}|{c}",c,scen,"bucket",**kw)
json.dump(out,open(f_os.path.join(_R,"results_{part}.json"),"w"),default=float)
