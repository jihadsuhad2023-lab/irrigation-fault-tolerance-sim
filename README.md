# (v1.2) Reliability-weighted probe fusion with FAO-56 adaptive thresholds: simulation code and results

Closed-loop simulation of a zone-wise irrigation controller for Hillah, Iraq (NASA POWER daily weather, 2020-2025).
Simulation only: nothing here is an experimental measurement. Companion of the manuscript "Reliability-Weighted Probe Fusion and FAO-56 Adaptive Thresholds for Fault-Tolerant Irrigation: A Closed-Loop Simulation Study for Hillah, Iraq" (IJIES, Paper ID 20268218).

## Quick check (run from the root of this archive, the folder that holds `reproduce.py`)
    pip install -r requirements.txt
    python reproduce.py          # about 15 s; prints PASS/FAIL for every check and ALL CHECKS PASSED at the end
`python reproduce.py --full` re-runs every extension experiment (hours). Tested with Python 3.13.

## What `reproduce.py` checks
weather file MD5; SHA-256 of the v9 notebook and of its code cells; identity of the executed held-out test notebook with the deposited notebook except for the two switches RUN_MODE and FINAL_TEST_CONFIRMED (`verify_freeze.py`, evidence in `freeze_evidence.json`); exact re-run of stored per-seed results (seeds 7000-7004, including the model-integrity baseline); the time of the first flag counted from cycle 0 for a fault present from the first cycle; the paired water-matched comparison; and the regeneration of the revision tables (`revision/analyze.py` against `revision/RESULTS_SUMMARY.txt`).

## Freeze of the code
The freeze hash quoted in the first version of the manuscript has been withdrawn because it could not be reproduced (details: `revision/DEVIATIONS.md`, D6). The evidence that the code was frozen before the held-out test is the executed test notebook and its identity with the deposited notebook (above), the development log and the exact re-runs.

## Contents
- `data/weather_hillah.csv` - NASA POWER daily series for 32.48 N, 44.42 E. MD5 94cc58a0b5bd232e86ef0a2c3579fe5f
- `code/irrigation_fault_tolerance_sim_v9.ipynb` - frozen simulation (v9), unchanged; `code/irrigation_fault_tolerance_sim_v9_TEST_RUN.ipynb` - executed held-out test notebook (outputs included); `code/irrigation_fault_tolerance_sim_v9_with_export.ipynb` - same code with export of per-run outputs.
- `code/harness.py`, `batch.py`, `confusion.py`, `figs_new.py` - re-execution harness (records per-probe flags per cycle), sensitivity batch, exact confusion counts, figures.
- `code/rsim.py` - extended simulator: protected median/vote baselines, sensor-free baselines (S3A, S3F, S3M), two-layer plant, shared bias, common drift, dropout, commissioning fault, recovery, T_safe closure, model-integrity baseline (`mi`). The v9 code is not modified.
- `results_test/` - held-out test outputs (seeds 1000-1099); `results_sensitivity/`; `results_v10/` (stall-watchdog variant, not adopted).
- `revision/` - audit outputs and extension: protocol written before the runs (`REVISION_PROTOCOL.md`), deviation log (`DEVIATIONS.md`, D1-D8), `FINDINGS.md`, `AUDIT_RESULTS.md`, raw per-seed results (`results_A.json`, `results_B.json`, `results_MI.json`), analysis scripts, `paired_s3m.py` / `paired_s3m.json` (paired water-matched comparison), `first_flag_commissioning.py` / `.json`.
- `false_alarm_denominators.json` - denominators of the false-alarm rates; `traces/` - per-cycle probe flags, mode and valve command; `search/` - literature search records.

## Limits
The second plant is the authors' own construction, not field data; no held-out soil or site; the method of Chowdhury et al. and the learned controller of Xu et al. were not re-implemented.

## Licence
MIT; see the LICENSE file.
