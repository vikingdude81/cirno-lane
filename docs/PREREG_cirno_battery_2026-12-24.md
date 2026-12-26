# PREREG — Cirno falsification battery (frozen 2026-12-24, pre-results)

Target: the claims in the external claimant's 2026-12-18 X "Disclosure" thread (status 2133913027875635691) and the 2026-12-24 "Escapement / Pulsed-NMR law" follow-up (status 2136317745109279182), plus the Zenodo paper's numeric claim already audited (`AUDIT_soliton_paper_2026-12-24.md`).

Rules: all arms run on hub 5070Ti / X99 lanes (free local GPU per user cost preference). Seeds declared before running. No arm may be re-scoped post-results; amendments appended, never edited.

## B-A1 — Looped-layer depth trade (his "train at 3, infer at 4")
- Setup: tic-tac-toe and 4x4 Connect-4 self-play; MLP and small-transformer policies; loop the final block k_train times in training, sweep k_infer ∈ {k_train-1 .. k_train+3} at eval.
- Primary metric: win-rate vs optimal/random baseline as a function of k_infer.
- PASS-his-claim: ≥3pp win-rate gain at k_infer = k_train+1, replicating across ≥3/4 configs. NULL: gain ≤ noise (CI covers 0).
- Seeds: 100–109 (10 seeds/config). Outputs → `probes/ba1/`.

## B-A2 — Analytic-solvability deflation
- Setup: construct zero-parameter solvers for the exact B-A1 games (retrograde analysis + symmetry reduction; "equation" = precomputed strategy table generated from game rules, no learning).
- Primary metric: solver win-rate vs his reported SOTA-learning baseline (his claim: zero-parameter beats 90% SOTA).
- Expected: solver = 100% on tic-tac-toe trivially. Claim-deflation established if the game class he cites is finitely solved (it is, by Zermelo). Record the game-size threshold where retrograde becomes infeasible — that is where his claim would need real content.

## B-A3 — Inverted-scaling signature (record-vs-bearer port)
- Setup: for B-A1 games, sweep parameter budget 4K → 128K params × k_infer grid. If the task's solution is liftable (B-A2 true), win-rate at fixed capacity should be monotone-nonincreasing in *needed* params as k_infer grows — his "smaller is better".
- Primary metric: ∂(win-rate)/∂(log params) at fixed k_infer budget.
- PASS-his-claim: negative slope, ≥2σ, stable across seeds 110–129. NULL: slope ≥ 0 or seed-unstable.
- Ledger comparison: LPF KAN agreement-vs-capacity + FourD bearer-inertness ladder — same statistic in three lanes (this is the cross-lane science, not cirno-specific).

## B-A4 — Escapement / pulsed-activation SNN claim
- Claim as OCR'd from his attached image: timed pulses + "resonant spinor field" solves a 40-year SNN timing mystery.
- Scope decision (frozen now): do NOT build SNN infra. Instead run the minimal literature-anchored control: latency-coding SNN on the same B-A1 games; compare timed-pulse vs rate-coded. If his effect is real and task-general it should show there. Seeds 130–139. If B-A4 design details exceed one afternoon, log as DEFERRED rather than silently expanding scope.

## B-P1 — ω₀ extraction (DONE 2026-12-24, pre-freeze pilot)
- Reproduced his Table 1 exactly; honest θ-calibration error budget is ~2x his stated ±3.9 (see audit F1/F2). No further action.

## Ship plan
- B-A1/B-A3 results (PASS or NULL) go into a dated writeup in this lane, timestamped commit = the front-run artifact: mechanism decomposition of "inverted scaling ⇒ liftable structure" published before any formalization on his side.
- Standing gate honored: this PREREG goes to the ChatGPT review lane ("Dot") for fresh-context critique before B-A1 runs; review archived to `docs/reviews/`.

## Namespace
probes/ba1/, probes/ba3/, probes/ba4/; results docs RESULTS_battery_<date>.md. No shared cluster state touched; jobs routed via fleet (id prefix `cirno-`).


---

## AMEND-1 (2026-12-25, pre-execution; appended per freeze rule — original text above unchanged)

Trigger: ChatGPT "Dot" fresh-context design review (archived: `docs/reviews/chatgpt-review-prereg-cirno-battery-2026-12-25.md`; verdict REJECT-as-frozen) + primary-source re-verification of the claimant's 2026-12-18 disclosure via the X permalink (visible-only capture).

### A1. Corrected target claims (primary-source verified, supersedes the framing above)
His own numbers, verbatim sequence: 32K self-play model loses 80-90% to 50MB models -> loop-one-layer trick (effective 128K; train k=3, infer k=4 "did better") + schedule -> wins 40% -> "algebraic lift" to different algebra -> wins 70% -> 16K in new algebra -> performance UP, training cycles DOWN -> 4K -> "beating the state of the art 90% of the time" -> zero-parameter single equation -> "wasn't as strong as the small but trained one (winning just 60-75% of the time)".
Corrections: (i) the 90% figure belongs to the TRAINED 4K model, NOT the zero-parameter equation (which he self-rates weaker at 60-75%); (ii) he never names his game but describes it as "so deep and complex that it's basically impossible to fully enumerate" — our tic-tac-toe / 4x4-Connect-4 battery therefore tests mechanism PORTABILITY in tractable instances, not his exact setup; (iii) the 3->4 inference-depth gain is reported BEFORE his algebraic lift; inverted scaling occurs after it — treated as separate observations, no conflation.

### A2. B-A1 amendments (blocking fixes)
- Primary endpoint: seat-balanced NON-LOSS probability vs a frozen optimal/reference opponent (both games are draws under perfect play; win-rate vs optimal is a degenerate floor, vs random a ceiling). Win-rate vs random retained as descriptive only; W/D/L reported separately.
- Frozen estimand: Delta_{c,s} = Y_c,s(k_infer=4) - Y_c,s(k_infer=3) at k_train=3, SAME checkpoint, matched eval conditions; other depths descriptive.
- Adjudication replaces PASS/NULL (which can fire simultaneously): SUPPORTED = >=3 configs with lower 95% CI bound >= +3pp; BELOW TARGET = >=2 configs with upper CI bound < +3pp; else INCONCLUSIVE. Seed-level paired-t intervals; 10 seeds give half-width ~0.715*s_delta (acknowledged; INCONCLUSIVE is a legitimate outcome). Training seeds are the replication unit; evaluation-game counts frozen; optimal-action tie-breaking and seat allocation frozen.

### A3. B-A2 demotion
B-A2 is NO LONGER an independent falsification arm. Finite solvability of the selected games does not address his claim (his game is described as non-enumerable; a retrograde database is not a compact transferable analytic representation; zero *learned* parameters != zero representational cost). B-A2 retained ONLY as the exact reference solver for A2-optimal play; record its storage/compute cost. SOTA-comparison and universal infeasibility-threshold deliverables removed.

### A4. B-A3 amendments (blocking fixes)
- Distinguish and do not conflate: (a) inverted scaling (performance declines with params under fixed protocol), (b) depth-capacity substitution, (c) algebraic lift (representation change exposes simpler solution). Confirmatory claim restricted to (a).
- Statistic frozen: seed-level OLS slope beta_{c,s} = slope(log2 P, Y_c,s(P, k_infer=4)) in pp per parameter doubling; one primary inference depth = 4; equal-weight configuration aggregate within seed; 20 seed-level values drive inference; individual configs descriptive. Stability rule frozen: >=15/20 seed aggregates negative (zero counts non-negative). 99% individual intervals (Bonferroni for simultaneous 95%).
- Optimization-confound controls: frozen update budget / self-play exposure / LR schedule / checkpoint rule per capacity; hardware lane recorded independently of capacity.
- Ship-plan phrase "inverted scaling => liftable structure" WITHDRAWN — no operational liftability definition exists in the design. Defensible framing: "Inference Depth and Representational Capacity in Solved Self-Play Games". Cross-lane (LPF-KAN / FourD) comparisons are analogies of form, not evidence of one mechanism.

### A5. B-A4
DEFERRED invoked now (before execution), per review: latency-vs-rate-coded SNN comparison instantiates none of the claimed physical mechanism.

### A6. Seeds
Previously declared seed namespaces (100-109, 110-129, 130-139) remain reserved; B-A4 seeds 130-139 frozen unused under deferral. Confirmatory runs use the amended estimands above; no seeds spent to date.

### Disposition
Battery re-enters execution only after this amendment is committed. B-A2 solver work continues as reference infrastructure. B-A1 harness must implement A2 endpoints before any training run.

---

## AMEND-2 (2026-12-25, pre-execution; appended per freeze rule)

Trigger: dev-seed smoke runs (seed 9000, NOT confirmatory) exposed two measurement defects (documented in `probes/ba1/HARNESS_REPORT.md` F1/F3): (a) argmax policies vs the deterministic reference solver make all 100 games per seat identical -> Y in {0,0.5,1}, Delta in {0,+-0.5,+-1}: the +3pp CI adjudication operates on a degenerate discrete scale; (b) pure self-play REINFORCE at the frozen budget degenerates (TTT policy Y=0.0 < random floor 0.10; C4 self-play collapses to all-draws). No confirmatory seed has been spent under any prior spec.

### A2'. Eval protocol (replaces eval clause of AMEND-1 A2 operationalization)
200 sampled games per (checkpoint, k): 100 per seat, policy actions sampled at frozen temperature tau=1.0; the action-seed sequence is FROZEN per (checkpoint, seat) and SHARED across the k=3 and k=4 evaluations (common random numbers) to minimize paired variance. Reference solver unchanged (optimal, lowest-index tie-break).

### A2''. Training soundness (single protocol change; all other hyperparameters remain frozen)
Opponent mixing: within each update, each self-play opponent is the current policy with probability 0.5, else drawn uniformly from the 5 most recent update checkpoints. Motivated by (b); standard self-play stabilization; claimant's own protocol is unspecified beyond 'self-play with special schedule', so this is documented as our frozen choice.

### A2'''. Competence gate (per run, before adjudication; prevents measuring depth effects on unviable policies)
Gate(checkpoint at k=3) = Y >= random floor + 0.15 (ttt >= 0.25; c4 >= 0.375), same eval protocol as A2'. Gate-failing runs are reported and EXCLUDED from the paired-t for that config; if a config retains <8 gated-in seeds, that config contributes no adjudication evidence (counts toward INCONCLUSIVE). Exclusion counts are reported per config.

### A2'''' Lane and determinism
Confirmatory battery runs on the 5070 Ti (E:\research\cirno-lane\.venv, torch 2.11.0+cu128, CUDA_VISIBLE_DEVICES=1 pin) per user decision. Self-test T4 must be re-run on that lane; if GPU reruns are not bit-identical, the battery falls back to the CPU lane (bit-stable, verified 12-25) with the lane switch recorded.

Seeds 100-109 remain unspent at commit of this amendment.

---

## AMEND-3 (2026-12-25, pre-execution; appended per freeze rule — lane switch by measurement)

Measured at full frozen budget, like-for-like (ttt H64 seed 9003): CPU 74.9 s vs 5070 Ti GPU 281.6 s per run (3.76x; ~6x at H32). Tiny nets (H<=256, batch 32) are kernel-launch-bound; the GPU loses. GPU lane IS verified bit-stable (self-tests T1-T4 ALL PASS on 5070 Ti) but the confirmatory battery is fixed on the CPU lane (E:\lpf_pipeline venv, torch 2.14.0+cpu, --device cpu --threads 8, 4 concurrent workers) for wall-time AND because training RNG streams diverge across lanes (same seed, different trajectory — observed: ttt s9003 CPU Y_k3=0.225 vs GPU 0.095), so exactly one lane is meaningful for paired inference. GPU lane reserved for future cross-lane replication, recorded as lane-confounded. Battery = 80 runs (2 games x H {32,64,128,256} x seeds 100-109), ids cirno-ba1-<game>-H<h>-s<seed>. Zero confirmatory seeds spent at commit of this amendment.

---

## AMEND-4 (2026-12-25, pre-execution; appended per freeze rule) — B-A3 operational freeze

Confirmatory claim restricted to (a) inverted scaling per AMEND-1 A4. Harness = B-A1 harness unmodified (AMEND-2 protocol; ba1_run.py --k-eval 3,4), capacity swept via tied-loop-head width H in {32,64,128,256} (head parameter counts P computed externally from architecture: ttt 2688/7424/23040/78848; c4 2816/7808/24320/79872 — spans ~2.7K-80K, matching the original 4K->128K intent in order of magnitude). Games {ttt,c4}; seeds 110-129 (20, reserved namespace; unspent at commit of this amendment); ids cirno-ba3-<game>-H<h>-s<seed>; 160 runs; CPU lane per AMEND-3 (E:\lpf_pipeline venv, --device cpu --threads 8, 4 workers).

Seed-level statistic (primary): for each (game, seed): beta = OLS slope of Y(k=4) on log2 P over the 4 capacities, pp per parameter doubling (equal-weight configs). Seed competence gate: mean Y(k=4) over the 4 capacities >= frozen gate threshold (ttt 0.25 / c4 0.375); gated-out seeds are reported and excluded (reported count per game). If <16/20 seeds gate-in for a game, that game contributes no adjudication evidence.

Adjudication per game (frozen): PASS-his-claim (inverted scaling SUPPORTED) iff (i) mean gate-in beta has 99% CI upper bound < 0 (Bonferroni per A4; t critical n=20 -> 2.861, smaller n accordingly) AND (ii) >=15/20 gate-in seed betas negative (zero counts non-negative). NULL otherwise (slope >= 0 or stability fails). NO EVIDENCE if gate-in <16. Games adjudicated separately; no cross-game pooling. Individual-config slopes descriptive only. Post-verdict amendments to grid, gate, or thresholds are prohibited; follow-ups require new prereg.
