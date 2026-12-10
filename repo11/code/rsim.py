"""Revision extension (post-review). Imports v9 code cells unchanged (via harness) and adds protected baselines,
an independent two-layer plant, a valve-closure policy and shared/structured faults. v9 files are not modified."""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__))); import harness

def build(mode="test"):
    ns = harness.load(mode)
    g = ns; N=g["N"]; hyst=g["hyst"]; GATE=g["GATE"]; FC=g["FC"]; ZR=g["ZR"]
    class MedianProt:
        voting = False
        def __init__(s): s.v=0; s.tm=0.28; s.degraded=False; s.flags=np.zeros(N,bool); s.dis=0
        def decide(s, r, th):
            x = r[~np.isnan(r)]; s.degraded = True
            if len(x):
                m = float(np.median(x))
                if abs(m - s.tm) < GATE:
                    s.degraded = False; s.dis = 0; s.tm = m
                    if s.voting:
                        k=len(x)
                        if (x<=g["CUR"]["TL"]).sum()>k/2: s.v=1
                        elif (x>=g["CUR"]["TH"]).sum()>k/2: s.v=0
                        return
                else: s.dis += 1
            s.v = hyst(s.v, s.tm)
        def update(s, irr, et): s.tm = min(FC, s.tm + (irr - 1.1*et)/(1000*ZR))
    class VoteProt(MedianProt): voting = True

    class MI:
        """Simplified model-integrity baseline (Chowdhury-style): FAO-56 twin + scalar Kalman filter + per-probe CUSUM quarantine."""
        Q = 1e-6; RV = 0.006**2; K = 1.5; H = 4.0; N0 = 96   # tuned on dev seeds 7500-7529 (mi_tuning.json)
        def __init__(s):
            s.v=0; s.tm=0.28; s.P=0.0004; s.degraded=False; s.flags=np.zeros(N,bool)
            s.cp=np.zeros(N); s.cn=np.zeros(N); s.ok=np.zeros(N,int); s.off=np.zeros(N); s.acc=np.zeros(N); s.n=0
        def decide(s, r, th):
            if s.n < s.N0:   # commissioning: per-probe offset from the cross-probe mean (same idea as the proposed controller)
                if not np.isnan(r).any(): s.acc += r - r.mean(); s.n += 1
                if s.n == s.N0: s.off = s.acc / s.N0
                s.tm = float(np.nanmean(r)) if not np.all(np.isnan(r)) else s.tm
                s.v = hyst(s.v, s.tm); return
            r = r - s.off
            Pp = s.P + s.Q; sig = (Pp + s.RV)**0.5
            nu = r - s.tm; nan = np.isnan(r)
            for i in range(N):
                if nan[i]: s.flags[i] = True; s.ok[i] = 0; continue
                s.cp[i] = max(0.0, s.cp[i] + nu[i]/sig - s.K); s.cn[i] = max(0.0, s.cn[i] - nu[i]/sig - s.K)
                if s.cp[i] > s.H or s.cn[i] > s.H: s.flags[i] = True; s.ok[i] = 0
                elif s.flags[i]:
                    s.ok[i] = s.ok[i] + 1 if abs(nu[i]) < 2*sig else 0
                    if s.ok[i] >= 96: s.flags[i] = False; s.cp[i] = s.cn[i] = 0.0
            use = (~s.flags) & (~nan)
            s.degraded = not use.any()
            if use.any():
                m = float(np.mean(r[use])); Rm = s.RV/use.sum(); Kg = Pp/(Pp+Rm)
                s.tm = s.tm + Kg*(m - s.tm); s.P = (1-Kg)*Pp
            else: s.P = Pp
            s.v = hyst(s.v, s.tm)
        def update(s, irr, et): s.tm = min(FC, s.tm + (irr - 1.1*et)/(1000*ZR))
    class S3A(g["ET0Sched"]):
        gain = 1.0
        def update(s, irr, et): s.tm = min(FC, s.tm + (irr - s.gain*et)/(1000*ZR))
    class S3M(S3A): gain = 1.0   # water-matched variant; gain set by calibration on dev seeds
    ns["CT"] = {"median_prot": MedianProt, "vote_prot": VoteProt, "rel": g["Rel"], "rel_nocal": g["Rel7"],
                "s3a": S3A, "mi": MI, "s3f": g["ET0Sched"], "s3m": S3M, "oracle": g["Oracle"]}
    ns["ADAPT_R"] = {"median_prot","vote_prot","rel","rel_nocal","s3a","s3m","oracle","mi"}
    ns["S3M"] = S3M
    return ns

def window_id(ns, seed):
    rw = np.random.default_rng(seed + 10_000)
    return int(ns["VALID_STARTS"][int(rw.integers(0, len(ns["VALID_STARTS"])))])

def faults(name, N):
    """returns function f(r, t, state, rs) -> r modified; plus per-probe fault mask for flag scoring"""
    pass

KY = 1.05
def rsim(ns, cname, scen, seed, plant="bucket", tsafe=None, shared=0.0, shared_from_start=False, cdrift=0.0,
         dropout=False, comm_fault=False, recover_after=None, rain=False, noise_sd=0.006, bias_sd=0.008, gain=None, trace=False):
    g = ns; N=g["N"]; SPD=g["SPD"]; DAYS=g["DAYS"]; ONSET=g["ONSET"]; FC=g["FC"]; PWP=g["PWP"]; ZR=g["ZR"]
    DT_H=g["DT_H"]; RATE=g["RATE"]; P=g["P"]; TLf=g["TL"]; THf=g["TH"]
    et0 = g["weather_window"](seed); etc = g["KC"]*et0
    rg = np.random.default_rng(seed + 20_000)
    g_sys = float(np.clip(1 + g["ET_ERR_SD"]*rg.normal(), 0.75, 1.25)); g_day = 1 + 0.5*g["ET_ERR_SD"]*rg.normal(size=DAYS)
    rs = np.random.default_rng(seed)
    bias = rs.normal(0, bias_sd, N); noise = rs.normal(0, noise_sd, (DAYS*SPD, N))
    rd = np.random.default_rng(seed + 30_000)       # dropout stream (separate; does not disturb v9 streams)
    idx, kind = g["SCEN"][scen] if scen in g["SCEN"] else ((), None)
    c = ns["CT"][cname](); adaptive = cname in ns["ADAPT_R"]
    # plant state
    if plant == "bucket": th = 0.28
    else:
        L = dict(z=np.array([0.25, 0.35]), fc=np.array([0.32, 0.28]), pwp=np.array([0.14, 0.16]), sh=np.array([0.6, 0.4]))
        th2 = np.array([0.28, 0.25])
        spat = 1 + np.random.default_rng(seed + 40_000).normal(0, 0.03, N)      # per-probe spatial factor on the layer-1 water content
        fcA = float((L["fc"]*L["z"]).sum()/L["z"].sum()); pwA = float((L["pwp"]*L["z"]).sum()/L["z"].sum())
        kc_true = np.interp(np.arange(DAYS), [0, 10, DAYS-1], [0.60, 1.15, 0.80])
        rr = np.random.default_rng(seed + 50_000); rain_day = (rr.random(DAYS) < 0.02) if rain else np.zeros(DAYS, bool)
    if gain is not None and hasattr(c, "gain"): c.gain = gain
    water=drain=stress=below=below_raw=0.0; eta=etp=0.0; frozen={}; deg_run=0; closed_h=0.0; flagged_final=None
    drop_left = np.zeros(N, int); all_left = 0; first=None
    FL=[]; DG=[]; VV=[]; FP=[]
    for t in range(DAYS*SPD):
        if t % SPD == 0:
            tl_ref, th_ref = g["adaptive_thresholds"](etc[t//SPD])
            g["CUR"]["TL"], g["CUR"]["TH"] = (tl_ref, th_ref) if adaptive else (TLf, THf)
        c.t = t
        cur = th if plant == "bucket" else th2[0]
        r = np.clip((cur*spat if plant != "bucket" else cur) + bias + noise[t], 0, 0.6)
        if shared_from_start: r = np.clip(r + shared, 0, 0.6)
        elif shared and t >= ONSET: r = np.clip(r + shared, 0, 0.6)
        if cdrift and t >= ONSET: r = r + cdrift*(t-ONSET)/SPD
        active = t >= ONSET if not comm_fault else True
        if recover_after is not None and t >= ONSET + recover_after*SPD: active = False
        if active:
            for i in idx:
                if kind == "low": r[i] = 0.08
                elif kind == "high": r[i] = 0.45
                elif kind == "nan": r[i] = np.nan
                elif kind == "frozen": frozen.setdefault(i, r[i]); r[i] = frozen[i]
                elif kind.startswith("drift"): r[i] += {"drift": -0.008, "drift_slow": -0.003, "drift_up": 0.008}[kind]*(t-ONSET)/SPD
        if dropout:
            for i in range(N):
                if drop_left[i] == 0 and rd.random() < 0.01: drop_left[i] = 1 + rd.poisson(3)
            m = (drop_left > 0); r[m] = np.nan; drop_left = np.maximum(drop_left-1, 0)
        c.decide(r, cur)
        v = c.v
        if tsafe is not None:
            deg_run = deg_run + 1 if getattr(c, "degraded", False) else 0
            if deg_run >= tsafe: v = 0; closed_h += DT_H
        irr = v*RATE*DT_H
        h = (t % SPD)*DT_H
        frac = max(0, np.sin(np.pi*(h-6)/12))*np.pi/24*DT_H
        et_est = etc[t//SPD]*frac; et_pot = et_est*g_sys*g_day[t//SPD]
        if plant != "bucket": et_pot = et0[t//SPD]*kc_true[t//SPD]*frac*g_sys*g_day[t//SPD]
        if plant == "bucket":
            th += (irr - et_pot)/(1000*ZR)
            if th > FC: d = (th-FC)*1000*ZR; th = FC
            else: d = 0.0
            th = max(th, 0.05); cur_after = th
            ks_eff = 1.0
        else:
            z = L["z"]; d = 0.0
            if rain_day[t//SPD] and t % SPD == 24: th2[0] += 10.0/(1000*z[0])
            thA = float((th2*z).sum()/z.sum())
            ks = min(1.0, max(0.0, (thA-pwA)/((1-0.40)*(fcA-pwA))))
            avail = np.maximum(th2-L["pwp"], 0)*1000*z; dem = et_pot*ks*L["sh"]
            up = np.minimum(dem, avail); short = (dem-up).sum()          # root-uptake compensation: shortfall shifts to the other layer
            if short > 0:
                room = avail-up; up = up + np.minimum(room, short*room/max(room.sum(), 1e-9)) if room.sum() > 0 else up
            eta += up.sum()
            th2 = th2 + np.array([irr, 0.0])/(1000*z) - up/(1000*z)
            ov = (th2[0]-L["fc"][0])*1000*z[0]
            if ov > 0: th2[0] = L["fc"][0]; th2[1] += ov/(1000*z[1])
            ov = (th2[1]-L["fc"][1])*1000*z[1]
            if ov > 0: th2[1] = L["fc"][1]; d = ov
            th2 = np.maximum(th2, 0.05); cur_after = th2[0]
        etp += et_pot
        c.update(irr, et_est)
        fl = bool(np.any(getattr(c, "flags", np.zeros(N, bool)))); dg = bool(getattr(c, "degraded", False))
        FL.append(fl); DG.append(dg); VV.append(float(v)); FP.append(np.array(getattr(c, 'flags', np.zeros(N, bool)), bool))
        if t >= ONSET:
            water += irr; drain += d
            stress += cur_after < tl_ref - 0.02; below += cur_after < tl_ref
    n = DAYS*SPD - ONSET
    if plant == "bucket": rel_y = np.nan; unmet = np.nan
    else:
        rel_y = 1 - KY*(1 - eta/etp); unmet = etp - eta
    FL=np.array(FL); DG=np.array(DG); post=FL[ONSET:]
    first_h = (int(np.argmax(post))*DT_H if post.any() else None)
    pre_fa = int(FL[:ONSET].sum())
    clear_t = ONSET + (recover_after*SPD if recover_after is not None else 0)
    rec_h = None
    if recover_after is not None:
        okc = ~FL[clear_t:]
        for k in range(len(okc)-96+1):
            if okc[k:k+96].all(): rec_h = k*DT_H; break
    extra = dict(trace_flags=np.array(FP), trace_degraded=DG, trace_valve=np.array(VV)) if trace else {}
    return dict(**extra, first_h=first_h, pre_fa=pre_fa, rec_h=rec_h, deg_frac=float(DG[ONSET:].mean()), flag_frac=float(post.mean()), water=water, drain=drain, below_h=below*DT_H, stress=100*stress/n, rel_y=rel_y, unmet=unmet, closed_h=closed_h,
                win=window_id(ns, seed))
