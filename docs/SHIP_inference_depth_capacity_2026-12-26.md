# Inference Depth and Representational Capacity in Solved Self-Play Games

**Status:** completed falsification battery; pre-registered.
**Authors/instigation:** A. Bone (cryptus_radarus), agent-assisted (Hermes).
**Date:** 2026-12-26. Repository: `vikingdude81/cirno-lane` (public). Pre-registration: `docs/PREREG_cirno_battery_2026-12-24.md` with AMEND-1..4, all appended pre-execution. Priority record: Zenodo concept DOI 10.5281/zenodo.25622523 (program origin 2025-12-01).

## Abstract

A set of public claims (2026-12-18) describes a small self-play agent — 4K parameters after an "inverted scaling" step from 16K — that "beats the state of the art 90% of the time" in an unnamed game, with a separate inference-depth trick (train at recursion depth k=3, infer at k=4, "did better") and, finally, a zero-parameter single equation rated weaker (60–75%). We pre-registered a falsification battery on two *solved* games where ground truth is computable — 3x3 tic-tac-toe and 4x4 Connect-4 — to test whether these two mechanisms (depth-capacity substitution; inverted scaling) reproduce in tractable instances. The battery was executed under frozen budgets with all protocol deviations recorded as pre-execution amendments, and the claimant's own disclosure wording was treated as the target specification after primary-source verification.

**Result: neither mechanism reproduced.** The deeper finding is methodological: at a fully disclosed frozen budget, naive self-play REINFORCE rarely produces policies even *viable* against an exact solver (56/80 and 132/160 runs failed a preregistered competence gate), so the claimed effects are not even measurable without the claimant's undisclosed "special training schedule" and an unspecified opponent class. Self-play win-rates against oneself (we observed 99.8%) can coexist with losing every game against a real opponent; a percentage without an opponent class is not a measurement.

## 1. Target claims (as published; verbatim sequence)

Per the claimant's own 2026-12-18 disclosure thread (captured verbatim, visible-only): 32K self-play loses 80–90% to 50MB models → loop-one-layer trick (effective 128K; train k=3, infer k=4 "did better") + training schedule → 40% wins → "algebraic lift" → 70% → 16K → 4K with performance UP → "beating the state of the art 90% of the time" → zero-parameter equation "winning just 60–75%". The game is unnamed, described as "so deep and complex that it's basically impossible to fully enumerate". Note the 90% figure belongs to the *trained* 4K model, not the zero-parameter equation.

## 2. Method (frozen before any confirmatory seed was spent)

- **Games with ground truth.** 3x3 tic-tac-toe and 4x4 Connect-4, both solved by exact retrograde analysis computed for this battery (B-A2): both are draws under perfect play; 4x5 Connect-4 is exactly solvable (1.39M states); 5x5 is at the infeasibility boundary (>=172M states, ~77 GB). These bound *tractable* instances of the claimant's stated mechanism language; they do not address his unnamed non-enumerable game directly (AMEND-1 A1).
- **Agent.** Tied-residual loop head (width H) unrolled to recursion depth k; standard REINFORCE self-play; frozen budget 4000 updates x 32 games; Adam 3e-4; CPU lane, bit-determinism verified (T4, both candidate lanes).
- **Endpoint (AMEND-1 A2).** Seat-balanced non-loss probability Y vs the frozen exact solver (win-rate vs optimal is a degenerate floor, vs random a ceiling). Each checkpoint is evaluated at k=3 and k=4 (200 sampled games, tau=1.0, common random numbers across depths; AMEND-2) — the estimand is Delta = Y(k=4) - Y(k=3) at matched training.
- **Competence gate (AMEND-2 A2''').** A checkpoint enters adjudication only if Y(k=3) >= random floor + 0.15 (0.25 / 0.375). Motivated by a dev-seed pathology: a policy winning 99.8% of self-play games lost *all* evaluation games vs the solver (Y=0.0, below random). Opponent mixing (50% recent checkpoints) was frozen pre-execution to stabilize training.
- **Inverted scaling (AMEND-4).** Per seed, OLS slope of Y(k=4) on log2(parameters) over H in {32,64,128,256} (P ~ 2.7K–80K). PASS-his-claim requires the 99% CI of the mean seed slope to exclude 0 on the negative side AND >=15/20 seeds negative.
- **Amendment discipline.** Four amendments (eval degeneracy fix, training-soundness fix, lane switch by measurement, B-A3 operational freeze), all appended before execution with the original text preserved; zero confirmatory seeds were spent under superseded specs. Seeds 100–109 (B-A1) and 110–129 (B-A3) are consumed and logged; post-verdict parameter changes are prohibited.

## 3. Results

**B-A1 (depth substitution), 80 runs.** INCONCLUSIVE by frozen rule — only 24/80 runs passed the competence gate (TTT: 7/40 gate-in; the mean TTT policy sits *at or below* the uniform-random floor vs the solver: Y ~ 0.06–0.09). Among the 24 measurable runs, Delta(k=4 − k=3) is mostly non-positive: 13 negative, ~5 ~zero, 1 clearly positive. No config shows the claimed depth gain.

**B-A3 (inverted scaling), 160 runs.** NO EVIDENCE — gate-in seeds 3/20 (TTT) and 8/20 (4x4), below the frozen 16/20 floor. Descriptively: TTT mean slope +3.7 pp/parameter-doubling (conventional direction); 4x4 −5.9 pp but seed-unstable (betas −21 to +19, CI covers 0). No consistent "smaller is better" signature at viable competence.

**B-A2 (boundary, retained as reference solvers only per AMEND-1 A3).** Exact solvers never lost in 1,004 games; a zero-learning retrograde player reproduces ~83–90% win-rates *against random baselines* — illustrating that percentage-style claims without stated opponent class are trivially matched by lookup tables, and are not evidence of learned competence.

## 4. Interpretation

1. The public numbers are compatible with the claimant's protocol only through degrees of freedom he has not disclosed (the training schedule, the opponent class behind "90%", and the unnamed game). Every quantity we could fix and disclose failed to reproduce the claimed direction.
2. "Inference depth" and "representational capacity" trade off *only where policies are viable*; below the competence wall, mechanism claims are unmeasurable — the wall is the result.
3. We explicitly do NOT claim his mechanism is false in his (unnamed, non-enumerable) game. We claim: on tractable instances, under disclosure, it does not show up; and the public evidence as stated does not constrain it.

## 5. Limitations

Two solved small games; one agent architecture; one frozen budget; CPU lane only for confirmatory runs (GPU lane measured 3.76x slower at these sizes, bit-stability verified both ways). A viability-first redesign (fixed competence budget per capacity, PPO instead of REINFORCE) would be a new preregistration (B-A3b), not a rescue of these arms.

## 6. Reproduction

`probes/ba1/` (harness + 80+160 result JSONs + checkpoints, `RESULTS_BA1.md`, `RESULTS_BA3.md`), `probes/ba2/` (`RESULTS_BA2.md`), self-tests T1–T4 (both lanes ALL PASS). Determinism: CPU lane bit-identical reruns; solver SHA-256 recorded in every run log. Commit chain: d339708 -> 6b09b77 -> 7c325dc -> 08df0fc -> 3f9af32 -> 70eb3fd -> 7286bc5 -> 4f81c37 -> da61ec1.

*Prepared for independent review before any archival deposit; tone and claim-scope are under review gate.*
