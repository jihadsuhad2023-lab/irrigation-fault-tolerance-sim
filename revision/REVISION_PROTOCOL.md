# Revision protocol R1 (IJIES paper 20268218)

Written 2026-12-08, before any new simulation was run for this revision.

## Fixed
- The v9 notebook, its parameters, its held-out results (seeds 1000-1099) and the v10 results are not changed. Everything the manuscript already reports stays as reported.
- New work lives in separate files (`rev/`). It imports the v9 code cells unchanged and adds classes or plants beside them.
- Every number from new work is labelled in the manuscript as a post-review extension.

## Seeds
- Tuning, if any, on development seeds 7500-7529 (weather years 2020-2023). No tuning is planned: all new controllers reuse the v9 constants (W, LAM, GAM, RMIN, GATE, FC_MARGIN, DTH).
- Held-out extension seeds 7000-7099 (weather years 2024-2025), used once per experiment.

## A. Audit (stored outputs and code; no new decision)
R1-1 detector as coded; R1-2 frequency of days on which the minimum hysteresis width overrides the field-capacity margin, and the effect; R1-3 false-alarm counts (runs, probe-cycles); R1-4 delay definitions and recount for the double fault; R1-5 state transitions as coded; R1-6 ETa/ETc definition as coded; R1-7 adaptive row of Table 8 and settings of S3; R2-5 windows, year-specific estimates, cluster intervals, paired effect sizes.

## B. New experiments
E1 Matched protected baselines (R2-1, R1-7). Controllers, all with the same adaptive thresholds, the same model state update and the same gate (GATE):
- `median_prot`: median of valid readings; if the median differs from the model state by at least GATE the decision uses the model state and the disagreement counter increases; no 48-cycle override.
- `vote_prot`: as above with the majority-vote decision.
- `rel` (proposed, as tested), `s3a` (sensor-free, adaptive thresholds), `s3f` (sensor-free, fixed thresholds, as in v9).
- Scenarios: v9 scenarios (none, stuck_low, stuck_high, frozen, disconnect, drift, double_stuck_low).
- Outputs reported together: water, drainage, share of runs with drainage above 5 mm, hours below the start threshold, and the unmet crop demand in the independent plant (E3).
E2 Valve closure (R1-5). The Algorithm 1 policy "degraded longer than T_safe = 6 h (24 cycles): valve closed" is run for `rel` and `median_prot` on the same scenarios; drainage and deficit are reported next to the tested release.
E3 Independent plant (R2-3, R2-6). A two-layer soil (layer depths 0.25 and 0.35 m, drainage between layers, field capacity 0.32 and 0.28 m3/m3, wilting point 0.14 and 0.16, root uptake split 60/40), probes located in the upper layer with a per-probe spatial factor, rain events from the weather record (zero in the series; a synthetic rain case of 10 mm events with probability 0.02 per day is a stress case), crop coefficient following the FAO-56 stages (0.60 to 1.15 to 0.80) and an independent ET error (the controller's model assumes 1.1 times the estimate). Agronomic outcome: ETa/ETc with the stress coefficient of a fixed depletion fraction p = 0.40 on the root-zone average (not the adaptive p of the controller), and relative yield 1 - Ky (1 - ETa/ETc) with Ky = 1.05 for tomato (FAO-33) as a pre-specified crop-response model. Water-matched comparison: `s3a` with an ET multiplier chosen on the development seeds so that its fault-free mean water equals that of the proposed controller to within 1 mm.
E4 Shared and structured faults (R2-4). Shared bias of +0.02, +0.04, -0.02, -0.04 m3/m3 on all probes, with and without commissioning self-calibration; correlated drift of all probes (+/-0.003 m3/m3 per day); intermittent dropout (burst onset probability 0.01 per cycle, mean length 4 cycles per probe); a fault present from the first cycle (commissioning) and a fault that clears after 120 h (recovery). Reported: detection time, time to recover normal control, water, drainage, deficit. Any safety statement is limited to the tested envelope.

## Decision rules written in advance
- Results are reported whatever they show. If a protected median matches the proposed controller on a scenario, the manuscript says so and the claim of value for reliability weighting is narrowed to the scenarios in which it differs.
- A difference is called supported only if its paired 95% interval, taken over weather windows (cluster bootstrap), excludes zero.
- The extension never replaces the v9 held-out result in the Abstract; it is added beside it.

## Not done (to be stated as limits)
- A held-out site or soil measured in the field, and a re-implementation of the full ensemble Kalman filter of Chowdhury [22] or the trained policy of Xu et al. [14]. Only the matched protected baselines above are run.

## Addendum A1 (written 2026-12-08 23:30, BEFORE the model-integrity baseline was coded or run; requested by the author after Reviewer 2 comment 2)
Disclosure: this addendum was added after E1-E4 results were seen. Design choices of the new baseline could be influenced by that knowledge; the tuning rule below is fixed to limit this.
Controller `mi` ("model-integrity baseline in the style of Chowdhury et al. [22]", a SIMPLIFIED reconstruction, not their code or full ensemble filter):
- twin: FAO-56 water balance of the fallback (same ET estimate, kappa 1.1, same adaptive thresholds, same valve hysteresis, same actuation);
- state estimator: scalar Kalman filter (the linear scalar case of an ensemble filter) with process variance Q and observation variance Rv; innovation of probe i: nu_i = r_i - x_pred;
- screening: per-probe two-sided CUSUM on nu_i with allowance k*sigma and limit h*sigma (sigma = sqrt(P_pred + Rv)); probe quarantined when a CUSUM exceeds h; a quarantined probe does not enter the update; NaN is quarantined at once; release after 96 consecutive cycles with |nu| < 2 sigma;
- if no probe is trusted: model only. No inter-probe MAD, no reliability weighting, no innovation gate, no 48-cycle override.
Tuning, on development seeds 7500-7529 only, grid Q in {1e-7,1e-6,1e-5}, Rv = 0.006^2+0.008^2 fixed from the noise model, k in {0.5,1.0}, h in {4,8,16}: choose the smallest h (then smallest Q) with zero quarantined probe-cycles in fault-free runs and stuck_low detected in every run; ties by lower water use. Evaluation once on seeds 7000-7099, v9 plant and two-layer plant, scenarios none, stuck_low, stuck_high, frozen, drift, double_stuck_low, shared bias -0.04, commissioning fault. Reported whatever it shows. Stated as a limit: not the authors' implementation of [22].
Amendment A1.1 (2026-12-08, after the first dev-seed tuning pass, before any evaluation run on seeds 7000-7099): the first grid gave false quarantine in nearly every fault-free dev run because the per-probe commissioning offsets (SD 0.008) are persistent innovations. The baseline now gets the same commissioning offset estimate as the proposed controller (first 96 cycles, offset of each probe from the cross-probe mean, subtracted afterwards), Rv = 0.006^2, and the grid is k in {0.5,1.0,1.5}, h in {4,8,16}, Q in {1e-7,1e-6,1e-5}. The false-alarm count is the number of runs with any flag. Selection rule unchanged.
