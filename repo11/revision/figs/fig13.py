import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
pts=[("Disconnected",1.000,0.0,(-30,-38)),("Stuck low",0.996,1.5,(-92,-18)),("Stuck high",0.996,1.5,(-60,26)),("Frozen",0.986,4.9,(-60,-48)),
     ("Two probes stuck low\n(per-probe delay 5.07 h)",0.986,5.07,(-150,14)),("Drift −0.008/day",0.917,30.0,(25,-34)),("Upward drift +0.008/day",0.918,29.6,(25,16)),("Slow drift −0.003/day",0.833,60.2,(25,-6))]
fig,(ax,bx)=plt.subplots(1,2,figsize=(11.5,4.4),gridspec_kw=dict(width_ratios=[1,1.05]))
ax.plot([0.8,1],[0.8,1],"--",color="gray",lw=1)
for n,rec,d,off in pts:
    x=1-d/360; ax.scatter(x,rec,s=26,color="#1f5fbf",zorder=3)
    ax.annotate(n,(x,rec),xytext=off,textcoords="offset points",fontsize=7.5,arrowprops=dict(arrowstyle="-",color="gray",lw=0.7))
ax.set_xlabel("1 − detection delay / evaluated period (360 h)"); ax.set_ylabel("Recall (probe cycles)"); ax.set_xlim(0.8,1.012); ax.set_ylim(0.8,1.012)
ax.set_title("(a) Missed cycles are detection latency",fontsize=10)
bars=[("Disconnected",0.0,1.000),("Stuck low",1.5,.998),("Stuck high",1.5,.998),("Frozen",4.9,.993),("Two probes\nstuck low*",5.07,.794),("Upward drift",29.6,.957),("Drift",30.0,.956),("Slow drift",60.2,.909)]
bx.bar(range(len(bars)),[b[1] for b in bars],color="#1f5fbf")
for i,b in enumerate(bars): bx.text(i,b[1]+1,"F1 %.3f"%b[2],ha="center",fontsize=7.5)
bx.set_xticks(range(len(bars))); bx.set_xticklabels([b[0] for b in bars],rotation=30,ha="right",fontsize=8)
bx.set_ylabel("Mean detection delay (h)"); bx.set_title("(b) Delay and F1 by fault type",fontsize=10)
bx.text(0.02,0.93,"* mean delay per faulty probe",transform=bx.transAxes,fontsize=7.5,color="#555")
for a_ in (ax,bx):
    for s in ("top","right"): a_.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("fig13_new.png",dpi=200); print("ok")
