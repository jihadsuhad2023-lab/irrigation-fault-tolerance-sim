import json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d=json.load(open("/home/claude/rev/fig10_data.json"))
names={"none":"No fault","stuck_low":"Stuck low","stuck_high":"Stuck high","frozen":"Frozen","drift":"Drift","drift_slow":"Slow drift","drift_up":"Upward drift"}
fig,ax=plt.subplots(figsize=(6.4,4.8))
off={"none":(6,14),"stuck_low":(-14,16),"stuck_high":(8,-14),"frozen":(8,6),"drift":(-8,-22),"drift_slow":(-6,16),"drift_up":(-78,8)}
for k,v in d.items():
    w,wl,wh=v["water"]; h,hl,hh=v["hours"]
    ax.errorbar(w,h,xerr=[[w-wl],[wh-w]],yerr=[[h-hl],[hh-h]],fmt="o",color="#1f5fbf",ecolor="#9db8e6",capsize=2,ms=5)
    ax.annotate(names[k],(w,h),xytext=off[k],textcoords="offset points",fontsize=8)
ax.axhline(0,color="k",lw=.8); ax.axvline(0,color="k",lw=.8)
ax.set_ylim(-19.5,7.5)
ax.set_xlabel("Water applied: proposed fusion minus median (mm)"); ax.set_ylabel("Hours below the start threshold:\nproposed fusion minus median (h)")
kw=dict(fontsize=7.5,color="#555",transform=ax.transAxes)
ax.text(0.02,0.97,"less water,\nmore hours below threshold",va="top",**kw); ax.text(0.98,0.97,"more water,\nmore hours below threshold",va="top",ha="right",**kw)
ax.text(0.02,0.03,"less water,\nfewer hours below threshold",va="bottom",**kw); ax.text(0.98,0.03,"more water,\nfewer hours below threshold",va="bottom",ha="right",**kw)
for s in ("top","right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("fig10_new.png",dpi=200); print("ok")
