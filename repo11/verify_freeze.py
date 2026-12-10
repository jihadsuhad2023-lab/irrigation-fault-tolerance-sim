#!/usr/bin/env python3
"""Evidence that the code of the held-out test is the deposited v9 code (replaces the unreproducible hash quoted in the first manuscript).
Definition (fixed here): ALGORITHM_HASH = SHA-256 of the source of code cells 1-9 of the notebook joined by "\\n" (UTF-8);
CONFIG_HASH = SHA-256 of the source of code cell 0 after removing the two lines that set RUN_MODE and FINAL_TEST_CONFIRMED.
The test-run notebook differs from the deposited notebook ONLY in those two lines (dev -> test, False -> True)."""
import os, re, json, hashlib, nbformat
ROOT = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(ROOT, "code")
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
def parts(p):
    nb = nbformat.read(os.path.join(C, p), as_version=4); cs = [c.source for c in nb.cells if c.cell_type == "code"]
    cfg = "\n".join(l for l in cs[0].splitlines() if not re.match(r"\s*(RUN_MODE|FINAL_TEST_CONFIRMED)\s*=", l))
    flags = re.findall(r'^(RUN_MODE|FINAL_TEST_CONFIRMED)\s*=\s*("?\w+"?)', cs[0], re.M)
    return sha("\n".join(cs[1:10])), sha(cfg), dict(flags), nb
out = {}
for name in ("irrigation_fault_tolerance_sim_v9.ipynb", "irrigation_fault_tolerance_sim_v9_TEST_RUN.ipynb"):
    a, c, f, nb = parts(name); out[name] = dict(algorithm_hash=a, config_hash=c, switches=f)
    print(name, "\n  ALGORITHM_HASH", a, "\n  CONFIG_HASH   ", c, "\n  switches      ", f)
v = list(out.values()); same = v[0]["algorithm_hash"] == v[1]["algorithm_hash"] and v[0]["config_hash"] == v[1]["config_hash"]
print("\nIDENTICAL algorithm and configuration (except the two switches):", same)
nb = nbformat.read(os.path.join(C, "irrigation_fault_tolerance_sim_v9_TEST_RUN.ipynb"), as_version=4)
txt = " ".join((o.get("text") or "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if isinstance(o.get("text"), str))
print("recorded in the executed test-run notebook: run_mode test:", '"run_mode": "test"' in txt, "| seeds 1000-1099:", "1000" in txt and "1099" in txt, "| weather MD5 94cc58a0b5bd232e86ef0a2c3579fe5f:", "94cc58a0b5bd232e86ef0a2c3579fe5f" in txt)
json.dump(out, open(os.path.join(ROOT, "freeze_evidence.json"), "w"), indent=1)
raise SystemExit(0 if same else 1)
