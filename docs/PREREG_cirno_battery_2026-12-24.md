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
