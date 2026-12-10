# (v1.1) Reliability-weighted probe fusion with FAO-56 adaptive thresholds: simulation code and results

Closed-loop simulation of a zone-wise irrigation controller for Hillah, Iraq
(NASA POWER daily weather, 2020-2025). Simulation only: nothing here is an
experimental measurement.

## Contents
- `data/weather_hillah.csv` - NASA POWER daily series for 32.48 N, 44.42 E. MD5 94cc58a0b5bd232e86ef0a2c3579fe5f
- `code/irrigation_fault_tolerance_sim_v9.ipynb` - frozen simulation (v9), unchanged. `hashes.json` lists the SHA-256 of the file and of its code cells. NOTE: the 'freeze' SHA-256 quoted in the original submission (cd557bdc...) could not be reproduced (see `revision/DEVIATIONS.md`, D6). `code/irrigation_fault_tolerance_sim_v9_TEST_RUN.ipynb` is the executed held-out test notebook (outputs included); `python verify_freeze.py` shows that its code is identical to this notebook except the two switches RUN_MODE and FINAL_TEST_CONFIRMED.
- `code/irrigation_fault_tolerance_sim_v9_with_export.ipynb` - same code with export of per-run outputs.
- `code/harness.py`, `batch.py`, `confusion.py`, `figs_new.py` - re-execution harness (records per-probe flags per cycle), sensitivity batch, exact confusion counts, figures.
- `results_test/` - held-out test outputs (seeds 1000-1099): `per_seed_test.csv`, `sim_results_test_seed1000.csv`, `paired_stats_test.csv`, `detection_test.csv`, `run_config_test.json`.
- `results_sensitivity/` - configurations and results of the noise, offset, ET-error and soil sensitivity runs (development seeds 5000-5039, 6000-6019) and the large-offset runs.
- `results_v10/` - stall-watchdog variant (v10), tested on seeds 2000-2099 against criteria written beforehand. It did not meet criteria C1 and C5 and is not part of the proposed controller.

## Protocol
Development seeds 0-29; held-out test seeds 1000-1099 (years 2024-2025); code frozen before the test; deviations logged in the manuscript.

## v1.1 additions (revision, December 2026)
- `reproduce.py` - one command (`python reproduce.py`, about 10 s): hash checks, exact re-run of a seed subset against stored per-seed results, regeneration of the revision tables. `--full` re-runs every extension experiment (hours). Requirements: `requirements.txt` (Python 3.13).
- `code/rsim.py` - extended simulator: matched protected median/vote baselines, sensor-free baselines (S3A, S3F, S3M), two-layer independent plant, shared bias, correlated drift, dropout, commissioning fault, recovery, T_safe hold. v9 code is not modified; it is loaded by `code/harness.py`.
- `revision/` - protocol written before the runs (`REVISION_PROTOCOL.md`), deviation log (`DEVIATIONS.md`), findings, audit results, raw per-seed results (`results_A.json`, `results_B.json`) and analysis scripts. Held-out seeds 1000-1099 (v9 tables) and 7000-7099 (extension); development seeds 7500-7529.
- `revision/tune_mi.py`, `run_mi.py`, `analyze_mi.py`, `mi_tuning.json`, `results_MI.json`, `MI_STATS.txt` - simplified model-integrity baseline (Chowdhury-style; not their code), tuned on dev seeds only (protocol addendum A1, deviation D7).
- `traces/` - per-cycle, per-probe flags, degraded-mode state and valve command (double fault seeds 1000-1019; noise audit seeds 6000-6019 at SD 0.006 and 0.012). See `traces/index.json`.
- `search/` - OpenAlex queries, retrieved records (786 unique), screening flags and the provisional shortlist.

Limits: the second plant is the authors' own construction (not field data); no held-out soil/site; Chowdhury et al. and Xu et al. were not re-implemented.

## To complete before deposit
- Choose a licence (none is set here).
- Deposit on a persistent service (Zenodo) and put the new DOI in the manuscript.
