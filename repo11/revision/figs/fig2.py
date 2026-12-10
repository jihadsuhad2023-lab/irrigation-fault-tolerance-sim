import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
fig,ax=plt.subplots(figsize=(8.4,9.8)); ax.set_xlim(0,105); ax.set_ylim(0,120); ax.axis("off")
C={"b":("#eaf1fb","#2b5797"),"y":("#fff1d6","#b07d00"),"r":("#fbeaea","#a82a2a"),"g":("#eef6ec","#4a7a2c")}
def box(x,y,w,h,t,k="b",fs=7.4):
    f,e=C[k]; ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.3,rounding_size=1.2",fc=f,ec=e,lw=1.4)); ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=fs)
def dia(x,y,w,h,t):
    f,e=C["y"]; ax.add_patch(Polygon([(x,y+h/2),(x+w/2,y+h),(x+w,y+h/2),(x+w/2,y)],fc=f,ec=e,lw=1.4)); ax.text(x+w/2,y+h/2,t,ha="center",va="center",fontsize=7.2)
def arr(x1,y1,x2,y2,t=None,tp=(0,0),ls="-"):
    ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="->",lw=1.2,color="#333",ls=ls))
    if t: ax.text((x1+x2)/2+tp[0],(y1+y2)/2+tp[1],t,fontsize=7)
def line(xs,ys): ax.plot(xs,ys,color="#333",lw=1.2)
X=3;W=42
box(X,111,W,6,"Start of cycle t (zone j)","g")
box(X,101,W,7,"Read probes, validate frame.\nMissing/invalid sample: flagged at once (not in A)")
box(X,90,W,8,"After N0 = 96 cycles subtract learned offsets.\nTests per probe: D_i (MAD), S_i, T_i,\ndrift indicator d_i")
box(X,79,W,8,"e_i = min(1, w1·min(D/Dmax,1)+w2·S+w3·T+w4·d_i)\ne_i = 1 if missing\nR_i ← λ R_i + (1−λ) exp(−γ e_i)")
box(X,70,W,6,"Trusted set A = { i valid : R_i ≥ R_min }\n(a probe is flagged when it is not in A)")
dia(X+4,56,W-8,11,"|A| ≥ 2 ?")
box(X,46,W,6,"Fused estimate θ̂ = Σ R_i y_i / Σ R_i over A")
dia(X,31,W,12,"|θ̂ − θ_m| < g\nor n_dis ≥ 48 ?")
box(X,24,W,5,"NORMAL: θ_m ← θ̂ ; n_dis ← 0 ; estimate = θ̂","g")
box(57,56,42,11,"DEGRADED (|A| < 2): estimate = θ_m\nn_dis neither incremented nor reset;\nthe 48-cycle override cannot act","r")
box(57,31,42,10,"DEGRADED (gate rejects θ̂):\nn_dis ← n_dis + 1 ; estimate = θ_m","r")
box(57,100,42,10,"Daily: Tmax, Tmin → ET0 → ETc → p_adj → θ_L, θ_H\nθ_H = max(min(θ_FC−δ_FC, θ_L+Δθ), θ_L+Δmin)\n(Δmin term applied last: it can exceed θ_FC−δ_FC)",fs=7)
box(3,13,94,7,"Hysteresis on the estimate (NORMAL: θ̂ ; DEGRADED: θ_m) with the day's θ_L, θ_H:  open if ≤ θ_L,  close if ≥ θ_H,  else keep","y",6.5)
box(3,2,44,7,"Interlocks. TESTED release: none active.\nProposed, not simulated in the tested release:\nrain, flow, pump, valve closed if degraded > T_safe","r",7)
box(57,2,42,7,"Actuate valve; θ_m ← min(θ_FC, θ_m + (I − κ ETc)/(1000 Zr));\nlog; wait for next cycle","g",6.4)
for a,b in ((111,108),(101,98),(90,87),(79,76),(70,67)): arr(24,a,24,b)
arr(24,56,24,52,"yes",(1.5,0)); arr(45,61.5,57,61.5,"no",(0,1.2))
arr(24,46,24,43); arr(24,31,24,29,"yes",(1.5,0)); arr(45,37,57,37,"no",(0,1.2))
arr(24,24,24,20)
arr(78,31,78,20); line([99,102],[61.5,61.5]); line([102,102],[61.5,16.5]); arr(102,16.5,97,16.5)
line([99,103],[105,105]); line([103,103],[105,17.5]); arr(103,17.5,97,17.5,ls="--")
arr(24,13,24,9); arr(47,5.5,57,5.5)
arr(78,56,78,56)
fig.savefig("fig2_new.png",dpi=200,bbox_inches="tight"); print("ok")
