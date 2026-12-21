#!/usr/bin/env python3
"""One-command reproduction / audit of the revision (v1.2).
  python reproduce.py            -> checks (hashes, stored per-seed results) + regenerates tables from stored JSON   (~1 min)
  python reproduce.py --full     -> additionally re-runs ALL extension experiments (E1-E4, 100 held-out seeds) (hours) and the traces
All paths are relative to this file. Weather file is copied into a scratch working directory.
"""
import os, sys, json, hashlib, shutil, subprocess, tempfile, argparse
ROOT = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--full", action="store_true"); a = ap.parse_args()
def sha(b): return hashlib.sha256(b).hexdigest()
ok = True
def check(name, cond, detail=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + name, detail)

# 1) integrity ---------------------------------------------------------------
H = json.load(open(os.path.join(ROOT, "hashes.json")))
w = open(os.path.join(ROOT, "data", "weather_hillah.csv"), "rb").read()
check("weather MD5", hashlib.md5(w).hexdigest() == H["weather_md5"], hashlib.md5(w).hexdigest())
import nbformat
nbp = os.path.join(ROOT, "code", "irrigation_fault_tolerance_sim_v9.ipynb")
check("v9 notebook file SHA-256", sha(open(nbp, "rb").read()) == H["notebook_file_sha256"])
nb = nbformat.read(nbp, as_version=4)
cells = [c.source for c in nb.cells if c.cell_type == "code"]
check("v9 code cells SHA-256 (cells joined by \\n)", sha("\n".join(cells).encode()) == H["code_cells_sha256"])
r = subprocess.run([sys.executable, os.path.join(ROOT, "verify_freeze.py")], capture_output=True, text=True)
check("test-run notebook == deposited notebook except the two switches (verify_freeze.py)", r.returncode == 0)
print("NOTE the freeze hash quoted in the first version of the manuscript has been withdrawn; the evidence of the freeze is the check above (see revision/DEVIATIONS.md, D6).")

# 2) stored results vs fresh re-run of a subset ------------------------------
work = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "data", "weather_hillah.csv"), work); os.chdir(work)
sys.path.insert(0, os.path.join(ROOT, "code")); import rsim
ns = rsim.build("test"); A = json.load(open(os.path.join(ROOT, "revision", "results_A.json")))
import math
for plant in ("bucket", "two"):
    for sc, c in (("none", "rel"), ("double_stuck_low", "median_prot"), ("drift", "rel")):
        stored = A[f"E1|{plant}|{sc}|{c}"][:5]
        fresh = [rsim.rsim(ns, c, sc, s, plant=plant) for s in range(7000, 7005)]
        same = all(math.isclose(f["water"], s["water"], rel_tol=1e-9) and math.isclose(f["stress"], s["stress"], rel_tol=1e-9, abs_tol=1e-12) for f, s in zip(fresh, stored))
        check(f"re-run seeds 7000-7004 {plant}/{sc}/{c} equals stored", same)

for plant in ("bucket", "two"):
    M = json.load(open(os.path.join(ROOT, "revision", "results_MI.json")))
    stored = M[f"{plant}|double_stuck_low|mi"][:5]
    fresh = [rsim.rsim(ns, "mi", "double_stuck_low", s, plant=plant) for s in range(7000, 7005)]
    check(f"re-run seeds 7000-7004 {plant}/double_stuck_low/mi equals stored", all(math.isclose(f["water"], s["water"], rel_tol=1e-9) for f, s in zip(fresh, stored)))

# 2b) new in v1.2: first-flag time from cycle 0 (commissioning fault) and paired s3m-minus-proposed statistics
FF = json.load(open(os.path.join(ROOT, "revision", "first_flag_commissioning.json")))
for c in ("rel", "rel_nocal"):
    fresh = []
    for s in range(7000, 7005):
        o = rsim.rsim(ns, c, "stuck_low", s, comm_fault=True, trace=True); Fl = o["trace_flags"].any(axis=1); fresh.append(int(Fl.argmax()))
    check(f"first flag from cycle 0 (fault from the first cycle), {c}, seeds 7000-7004 equals stored", fresh == FF[c]["first_flag_cycle"][:5], str(fresh))
os.chdir(os.path.join(ROOT, "revision"))
pj = json.load(open("paired_s3m.json")); r = subprocess.run([sys.executable, "paired_s3m.py"], capture_output=True, text=True)
check("paired_s3m.py regenerates paired_s3m.json exactly", r.returncode == 0 and json.load(open("paired_s3m.json")) == pj)

# 3) regenerate tables from stored JSON --------------------------------------
os.chdir(os.path.join(ROOT, "revision"))
old = open("RESULTS_SUMMARY.txt").read()
out = subprocess.run([sys.executable, "analyze.py"], capture_output=True, text=True).stdout
check("analyze.py reproduces RESULTS_SUMMARY.txt exactly", out.strip() == old.strip())

# 4) optional full re-run ----------------------------------------------------
if a.full:
    os.chdir(os.path.join(ROOT, "data"))
    for part in ("A", "B"): subprocess.run([sys.executable, "../revision/runall.py", part], check=True)
    subprocess.run([sys.executable, "../revision/traces.py"], check=True)
    for s in ("tune_mi.py", "run_mi.py", "analyze_mi.py", "audit_double.py", "audit_noise.py", "r25.py", "fig10_data.py"): subprocess.run([sys.executable, "../revision/" + s], check=True)
    os.chdir(os.path.join(ROOT, "revision")); subprocess.run([sys.executable, "analyze.py"], check=True); subprocess.run([sys.executable, "r25_stats.py"], check=True)
print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED"); sys.exit(0 if ok else 1)
