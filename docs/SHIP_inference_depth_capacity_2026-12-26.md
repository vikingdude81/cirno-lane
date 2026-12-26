# Inference Depth and Representational Capacity in Solved Self-Play Games

**Status:** completed, preregistered investigation; archival version (v2, post-external-review).
**Date:** 2026-12-26. Repository: `vikingdude81/cirno-lane` (public). Pre-registration: `docs/PREREG_cirno_battery_2026-12-24.md` with AMEND-1 through AMEND-4, all appended before execution. Priority record: Zenodo concept DOI 10.5281/zenodo.25622523 (program origin 2025-12-01).
**External review:** a fresh-context reviewer transcript is archived at `docs/reviews/dot-review-ship-writeup-2026-12-26-raw.txt`; this version incorporates its six required edits. Traceability note: this document references a public third-party disclosure by date and quoted wording; it does not name the author, and the public repository path is retained deliberately for provenance. The record is not claimed to be anonymous.

## Abstract

A set of public claims (disclosed 2026-12-18) describes a small self-play agent — 4K parameters following an "inverted scaling" step from 16K — reported to win "90% of the time" in an unnamed game, together with a separate inference-depth procedure (train at recursion depth k=3, infer at k=4, reported to have "did better") and, separately, a zero-parameter single equation assigned a lower reported win rate (60–75%). We preregistered a falsification battery in two games with computable ground truth — 3×3 tic-tac-toe and 4×4 Connect-4 — to evaluate two operationalized hypotheses concerning increased inference depth and inverted parameter scaling in tractable games. The battery was executed under frozen budgets, with all protocol changes recorded as pre-execution amendments, and the public disclosure wording was treated as the target specification after primary-source verification.

Neither confirmatory arm established the corresponding hypothesized effect under the preregistered adjudication criteria (B-A1: INCONCLUSIVE; B-A3: NO EVIDENCE under the registered seed-level competence floor). A secondary descriptive finding concerns the training protocol: under the frozen training budget, 75.0% of B-A1 runs and 67.5% of B-A3 runs failed a preregistered run-level competence criterion against an exact solver (20/80 and 52/160 qualifying runs, respectively); at the registered seed level for B-A3, 3/20 and 8/20 game-seed combinations qualified. These figures document a limitation of the specified self-play training procedure as a basis for evaluating inference-depth and parameter-scaling hypotheses in the two solved games, independent of the external claims. A development checkpoint recorded a 99.77% first-seat win rate across 12,800 same-policy self-play games while recording zero non-losses in 200 evaluation games against the exact solver; win rates are therefore difficult to interpret independently of the evaluation opponent and protocol.

## 1. Target claims and operational interpretation

Per the third-party disclosure thread of 2026-12-18 (captured visible-only; distinctive phrases quoted below for source traceability): 32K-parameter self-play "loses 80–90%" to larger models; a loop-one-layer construction raises effective capacity (reported effective 128K; train k=3, infer k=4 "did better"); with a "special training schedule," win rate rises to ~40%, then ~70% after an "algebraic lift"; parameter count then descends 16K → 4K with performance reported to rise, reaching "beating the state of the art 90% of the time"; a separate zero-parameter single equation is assigned "winning just 60–75%". The game is unnamed, described by its author as effectively impractical to enumerate exhaustively.

For accuracy of attribution: the reported 90% win rate pertains to the trained 4K-parameter model. The separately described zero-parameter equation was assigned the lower reported range of 60–75%.

The arrow-compressed sequence above is an operational reconstruction combining quotations and paraphrase; the verbatim thread text is preserved in the repository's private evidence store and quoted selectively here.

## 2. Method (preregistered before confirmatory execution)

**Games with ground truth.** 3×3 tic-tac-toe and 4×4 Connect-4, both solved by exact retrograde analysis computed for this battery (arm B-A2): both are draws under perfect play. 4×5 Connect-4 was solved exactly (1.39M states). For 5×5 Connect-4, the estimated state count and memory requirement (≥172 million states, approximately 77 GB) approached or exceeded the practical limits of the implementation and resource budget used in this investigation. These games bound tractable instances of the mechanism language under test; they do not address the third party's unnamed game directly (AMEND-1 A1).

**Agent.** Tied-residual loop head (width H) unrolled to recursion depth k; REINFORCE self-play; frozen budget 4000 updates × 32 games; Adam lr 3e-4; CPU lane; bit-determinism verified (self-test T4, both candidate lanes).

**Endpoint (AMEND-1 A2).** Seat-balanced non-loss probability Y against the frozen exact solver. Each checkpoint is evaluated at k=3 and k=4 (200 sampled games, τ=1.0, common random numbers across depths; AMEND-2). The B-A1 estimand is the inference-depth increment Δ = Y(k=4) − Y(k=3) at matched training and fixed checkpoint parameters. This endpoint evaluates a depth increment directly; it does not by itself test substitution between depth and representational capacity, which would require evidence that added depth compensates for reduced width.

**Competence gate (AMEND-2 A2'''; run level).** A run's evaluation contributes to B-A1 adjudication only if Y(k=3) ≥ random floor + 0.15 (0.25 tic-tac-toe; 0.375 4×4 Connect-4). The criterion was motivated by a failure observed during development (see Abstract: high self-play win rate co-occurring with complete failure against the solver). Opponent mixing (50% recent checkpoints) was frozen pre-execution to stabilize training.

**Inverted scaling (AMEND-4; seed-level aggregation rule).** For each (game, seed), a parameter count P is associated with each of the four widths H ∈ {32, 64, 128, 256} (P ≈ 2.7K–80K). A (game, seed) qualifies if the mean of Y(k=4) across its four capacity cells is ≥ 0.25 / 0.375. The statistic is the OLS slope of Y(k=4) on log₂P within seed (percentage points per parameter doubling). Preregistered support requires the 99% CI of the mean seed slope to exclude zero on the negative side AND ≥15/20 qualifying seeds with negative slopes; adjudication requires ≥16/20 qualifying seeds. For reference, run-level AMEND-2 gate outcomes in B-A3 were 52/160 passes (14/80 tic-tac-toe, 38/80 Connect-4); these are descriptive and were not used for adjudication.

**Amendment discipline.** Four amendments (evaluation-degeneracy fix, training-soundness fix, compute-lane switch by measurement, B-A3 operational freeze), all appended before execution with original text preserved. No confirmatory runs were conducted under superseded specifications. Confirmatory seeds 100–109 (B-A1) and 110–129 (B-A3) were executed and recorded; post-verdict parameter changes are prohibited.

## 3. Results

**B-A1 (inference-depth increment), 80 runs.** INCONCLUSIVE by frozen rule. 20/80 runs passed the run-level competence gate (4/40 tic-tac-toe, 16/40 Connect-4); mean tic-tac-toe performance was at or below the uniform-random reference level (Y ≈ 0.06–0.09). Among the 20 qualifying runs, 10 exhibited negative depth differences, 4 exactly zero, and 6 positive (extremes: +0.110, −0.390); the complete distribution is in `RESULTS_BA1.md`. All 8 width-game configurations retained fewer than the registered minimum of 8 qualifying seeds, so no confidence interval was earned. No configuration satisfied the preregistered criterion for a depth-related improvement. (An earlier aggregate statement in `RESULTS_BA1.md` miscounted these totals; corrected by appended erratum, verdict unchanged.)

**B-A3 (inverted parameter scaling), 160 runs.** NO EVIDENCE — qualifying seeds 3/20 (tic-tac-toe) and 8/20 (4×4 Connect-4), below the registered 16/20 floor. Descriptively, among qualifying seeds the mean slope was +3.7 pp per parameter doubling for tic-tac-toe (2/3 negative) and −5.9 pp for Connect-4 (5/8 negative; range −21 to +19; CI covers zero). The available results did not establish a consistent inverse relationship between parameter count and performance among competent policies.

**B-A2 (reference solvers; retained per AMEND-1 A3).** The exact reference solvers recorded zero losses across 1,004 evaluation games under the specified evaluation protocol. Separately, exact retrograde policies requiring no learned parameters achieved approximately 83–90% win rates against random opponents. These results illustrate that win percentages alone do not distinguish learned policies from policies based on precomputed solutions, nor establish comparative strength against other opponent classes.

## 4. Interpretation

The available public description does not specify sufficient details of the game, training schedule, opponent population, or evaluation procedure to permit direct replication. The present investigation therefore evaluates operationalized hypotheses in two independently solved games.

Neither confirmatory arm established the hypothesized effect under its preregistered adjudication criteria. The principal limitation was the low proportion of runs attaining the prespecified competence threshold. Descriptive estimates varied across games and seeds, including estimates in the hypothesized direction (a negative mean slope for Connect-4; one clearly positive depth increment in B-A1).

The reference-solver results illustrate the dependence of observed win rates on opponent selection and evaluation conditions. High win rates against random opponents were attainable through precomputed exact policies in both games.

These findings are restricted to the evaluated games, architecture, training procedure, and computational budget. They do not establish whether the mechanisms described in the external disclosure operate in the unnamed game or under its original training and evaluation conditions.

Under the preregistered protocol, evaluation of depth-related performance and parameter scaling required a minimum level of baseline policy competence; performance differences below the gate remain numerically measurable but were declared ineligible for confirmatory interpretation.

## 5. Limitations

Two solved small games; one agent architecture; one frozen budget; CPU lane only for confirmatory runs (the GPU lane measured 3.76× slower at these sizes; bit-stability verified on both lanes). The B-A1 endpoint tests a depth increment, not depth-for-capacity substitution. A viability-first redesign (fixed competence budget per capacity; different optimizer) would constitute a separate confirmatory investigation (B-A3b) with its own preregistration.

## 6. Reproduction

`probes/ba1/` (harness; 80 + 160 result JSONs; checkpoints; `RESULTS_BA1.md` and `RESULTS_BA3.md` each with appended errata), `probes/ba2/` (`RESULTS_BA2.md`), self-tests T1–T4 (both lanes ALL PASS). Determinism: CPU-lane bit-identical reruns; solver SHA-256 recorded in every run log. Commit chain: d339708 → 6b09b77 → 7c325dc → 08df0fc → 3f9af32 → 70eb3fd → 7286bc5 → 4f81c37 → da61ec1 → bb21fba (errata).

*The strongest standing contribution of this record: a completed, preregistered investigation documenting the limitations of a specified self-play training protocol as a basis for evaluating two proposed mechanisms. Its scientific value does not depend on the resolution of the external claims.*
