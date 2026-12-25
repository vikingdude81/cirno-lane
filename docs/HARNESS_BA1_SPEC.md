# B-A1 HARNESS SPEC — operational freeze (per AMEND-1)

Frozen 2026-12-25, BEFORE any confirmatory seed. This file operationalizes `docs/PREREG_cirno_battery_2026-12-24.md` AMEND-1 A2. No parameter below may change after seeds 100-109 are spent.

## Estimand (verbatim AMEND-1 A2)
Delta_{c,s} = Y_{c,s}(k_infer=4) - Y_{c,s}(k_infer=3), k_train=3, SAME checkpoint, matched eval conditions.
Y = **seat-balanced non-loss rate** (wins+draws)/(2N) vs the frozen reference opponent.

## Frozen settings
- Games: tic-tac-toe (3x3), Connect-4 4x4. (Claimant's game is unnamed/non-enumerable; these are mechanism-portability instances, stated limitation.)
- Reference opponent = exact solver from `probes/ba2/` (optimal move by game value; tie-break: lowest action index). Frozen at commit in use; hash recorded in run log.
- Policy net: one hidden layer, tanh; hidden H in **{32, 64, 128, 256}** (4 configs per game). Input: 3 bitplanes (me / opponent / last-move) flattened.
- Loop head (the claimed "extra inference layer" mechanism): h0 = W_in x; for i in 1..k: h_i = h_{i-1} + f_tied(h_{i-1}) (single tied block f, weight-tied, residual); logits = W_out h_k. k_train = 3 for ALL runs.
- Training: pure self-play policy gradient, reward win +1 / draw 0 / loss -1, temperature 1.0 action sampling. Budget frozen: 4,000 updates x 32 games, Adam lr 3e-4 constant, **final checkpoint only** (no model selection).
- Eval: argmax actions; **200 games per (checkpoint, k)**: 100 as X, 100 as O vs reference solver. Both k evaluated from identical checkpoint weights.
- Seeds: confirmatory **100-109** (B-A1, n=10 per config). Dev/smoke ONLY in **9000-9019**. 100-109 must remain untouched by harness development.
- Inference: per-config paired-t over 10 seed deltas; 95% CI; adjudication exactly per AMEND-1 (SUPPORTED >=3 configs lower>=+3pp; BELOW TARGET >=2 configs upper<+3pp; else INCONCLUSIVE).
- Fleet ids: `cirno-ba1-<game>-H<h>-s<seed>`. Namespace `probes/ba1/`.

## Harness self-tests (all must pass before confirmatory launch)
1. Reference-solver policy routed through the eval path -> non-loss = 100% on both games.
2. Uniform-random policy -> non-loss < 15% (tic-tac-toe), < 40% (4x4 C4) vs reference.
3. Tied-loop k=1 output equals plain one-block head (numerical equivalence < 1e-9).
4. Dev-seed rerun determinism: same seed -> identical training-loss trace (fixed torch seeds) and identical eval W/D/L.

## Environment
`E:\lpf_pipeline\.venv\Scripts\python.exe` (torch; 5070 Ti lane on hub). CPU fallback allowed if a run exceeds GPU queue budget — lane recorded per run.
