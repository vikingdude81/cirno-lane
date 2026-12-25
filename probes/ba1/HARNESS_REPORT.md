# B-A1 Harness Report — cirno falsification battery ("extra inference depth" claim)

Date: 2026-12-25 · Status: harness BUILT, all 4 self-tests GREEN, one dev-seed smoke run per game DONE.
Spec: `docs/HARNESS_BA1_SPEC.md` (frozen 2026-12-25). Prereg: `docs/PREREG_cirno_battery_2026-12-24.md` (incl. AMEND-1).
Environment (per user correction): `E:\lpf_pipeline\.venv\Scripts\python.exe`, torch 2.14.0+**cpu** (cuda unavailable).
All development, self-tests, and smoke runs on CPU. `--device` flag (default `cpu`) ready for the later cu128 venv confirmatory lane.

## 1. Files created (all under E:/research/cirno-lane/probes/ba1/)

| File | Role |
|---|---|
| `ba1_core.py` | Harness core: vectorized/batched torch envs (ttt 3x3, c4 4x4), LoopPolicy net (3 bitplanes in; tied residual loop head h0=W_in·x, h_i=h_{i-1}+f_tied(h_{i-1}), f_tied=tanh(W_f·h+b_f), logits=W_out·h_k; H∈{32,64,128,256}), REINFORCE self-play training (4000 updates × 32 games, ±1/0 rewards, temp 1.0, Adam 3e-4 constant, final ckpt only), evaluation vs frozen reference solvers imported from `probes/ba2/` (NOT rewritten; SHA256 recorded per run). |
| `ba1_run.py` | Single-run driver CLI (`--game --H --seed --device --threads --k-eval --confirmatory`). Seed guard REFUSES seeds 100–129 unless `--confirmatory`. Writes `runs/<fleet_id>/{ckpt.pt,results.json}`. |
| `ba1_selftests.py` | The 4 frozen self-tests (below). Writes `selftest_results.json`. |
| `selftest_results.json` | Self-test results (machine-readable). |
| `runs/cirno-ba1-ttt-H64-s9000/{ckpt.pt,results.json}` | TTT smoke run (frozen budget, CPU). |
| `runs/cirno-ba1-c4-H64-s9000/{ckpt.pt,results.json}` | C4 smoke run (frozen budget, CPU). |
| `runs/selftest_det_{ttt,c4}_rep{1,2}/` | T4 determinism artifacts. |
| `HARNESS_REPORT.md` | This file. |

Reference solver hashes recorded in every run log:
- `ttt_solver.py`: `7dd71ecb3e001d8212a07c01975a07a443b0d5c2eca11b715100c2cb02031442`
- `connect4_solver.py`: `96b53c0c4defae1083017c5bc5e4a4edc512c47251bc8bf0ebd9d0c64ad4a079`

## 2. Self-tests — ALL PASS (exact numbers)

| # | Test | Result | Pass |
|---|---|---|---|
| T1 | Reference solver policy through eval path → non-loss = 100% | ttt: 0W/200D/0L, Y=1.000 (0.34 s); c4: 0W/200D/0L, Y=1.000 (1.04 s) | ✅ |
| T2 | Uniform-random policy below floors | ttt: 0W/20D/180L, Y=0.100 < 0.15 ✅; c4: 0W/45D/155L, Y=0.225 < 0.40 ✅ | ✅ |
| T3 | Tied-loop k=1 ≡ plain single-block head | max_abs_diff = 0.0 (< 1e-9) for both configs (obs 27/H64, obs 48/H32) | ✅ |
| T4 | Determinism (dev-seed rerun, CPU, separate processes) | ttt (H32, s9001, 200 upd): loss traces bit-identical (max_abs_diff 0.0), eval WDL identical (0W/0D/200L at k3 and k4); walls 6.9/6.8 s, ~5.0 eff. cores. c4: identical traces & WDL; walls 8.4/8.3 s, ~5.7 eff. cores. | ✅ |

T4 GPU note: GPU bit-stability **could not be measured** — the mandated venv is CPU-only torch. If the confirmatory battery runs on the cu128 venv/GPU, re-run T4 on that device first (GPU nondeterminism across reruns is a known risk; CPU runs here are bit-stable).

## 3. Smoke runs (H=64, seed 9000, FULL frozen budget: 4000 updates × 32 games, CPU, 8 threads)

### 3.1 TTT (`cirno-ba1-ttt-H64-s9000`)
- Wall: train 37.1 s + eval 0.26 s = **37.4 s total**; CPU-time 290.3 s → **~7.8 effective cores** (of 8).
- Self-play W/D/L (X-perspective, 12,800 games per segment):
  - start: W 0.604 / D 0.105 / L 0.291
  - mid:   W 0.994 / D 0.005 / L 0.002
  - end:   W 0.998 / D 0.002 / L 0.001
- Eval vs reference solver (200 games, 100 X + 100 O, argmax):
  - **Y(k3) = 0.000** (0W/0D/200L), **Y(k4) = 0.000** (0W/0D/200L), **Delta = 0.000**

### 3.2 C4 (`cirno-ba1-c4-H64-s9000`)
- Wall: train 77.8 s + eval 1.76 s = **79.6 s total**; CPU-time 618.2 s → **~7.8 effective cores**.
- Self-play W/D/L (X-perspective):
  - start: W 0.286 / D 0.465 / L 0.249
  - mid:   W 0.003 / D 0.991 / L 0.007
  - end:   W 0.000 / D 0.999 / L 0.001
- Eval vs reference solver:
  - **Y(k3) = 0.500** (0W/100D/100L), **Y(k4) = 0.500** (0W/100D/100L), **Delta = 0.000**
  - Seat detail (verified by replay): policy-as-O draws every game vs optimal X; policy-as-X loses every game vs optimal O.

### 3.3 FINDINGS (reported, not papered over; frozen hyperparameters untouched)

**F1 — TTT self-play degenerated; trained policy is WORSE than the random floor.**
Self-play converged to X winning 99.8% against its own copy, yet vs the optimal solver the policy loses in BOTH seats (Y=0.0 < random floor 0.10). Move traces show the policy failing to block trivial threats (e.g., as O it does not block the solver's top-row 0-1-2). Classic self-play pathology: REINFORCE converged to an unsound equilibrium that exploits its own predecessor's quirks. Consequence for the estimand: with Y pinned at 0 for both k3 and k4, Delta is trivially 0 — the depth question is unmeasurable on this policy at this budget.
Proposed fixes (NOT applied — would violate the frozen spec; require prereg amendment BEFORE confirmatory seeds are spent):
1. Opponent mixing: play self-play against a frozen/random/solver-history pool each update.
2. Entropy bonus or PPO-style clipped updates to prevent premature determinism.
3. Larger games-per-update or more updates (budget change — needs amendment).
4. Evaluate with temperature-sampled actions instead of pure argmax (changes the frozen eval — needs amendment).

**F2 — C4 learned draw-safe play but no depth effect at this seed.** Y=0.5 > random floor 0.225 (draws as O vs optimal X), Delta=0.000. Self-play collapsed to ~all-draws by mid-training (consistent with the 4x4 game value being a draw), so the loss trace is exactly 0 for the back half of the budget — the last ~2000 updates carry zero signal. Depth effect may only be visible at seeds/configs where the policy is non-degenerate; single dev seed, no inference.

**F3 — Eval resolution is coarse under the frozen protocol.** Argmax policy vs deterministic solver ⇒ the "100 games per seat" are duplicates of ONE deterministic game per seat. Y ∈ {0, 0.5, 1} and Delta ∈ {-1,-0.5,0,+0.5,+1} per run. Run as written (frozen), flagged for the record: per-config paired-t over 10 seed Deltas will be on a coarse discrete scale; with 10 seeds the +3pp adjudication threshold maps to essentially "any positive Delta at ≥3 configs".

## 4. Measured wall-time (CPU) and extrapolation to 80 confirmatory runs

Measured (8 torch threads, ~7.8 effective cores/run; hub has 32 CPUs):

| game | H | train s (4000 upd) | eval s | total s |
|---|---|---|---|---|
| ttt | 32 | ~39.6 (bench 9.9 ms/upd) | 0.26 | ~39.9 |
| ttt | 64 | 37.1 (measured) | 0.26 | **37.4** |
| ttt | 128 | ~42.4 (bench 10.6 ms/upd) | 0.26 | ~42.7 |
| ttt | 256 | ~48.0 (bench 12.0 ms/upd) | 0.26 | ~48.3 |
| c4 | 32 | ~76.4 (bench 19.1 ms/upd) | 1.76 | ~78.2 |
| c4 | 64 | 77.8 (measured) | 1.76 | **79.6** |
| c4 | 128 | ~76.4 (bench 19.1 ms/upd) | 1.76 | ~78.2 |
| c4 | 256 | ~90.0 (bench 22.5 ms/upd) | 1.76 | ~91.8 |

- Per seed (2 games × 4 H): ≈ **496 s ≈ 8.3 min**.
- **80 confirmatory runs sequential: ≈ 4,960 s ≈ 1.38 h.**
- 80 runs 4-way parallel (4 × 8 threads = 32 cores): ≈ **~21 min** (+ solver warm/IO overhead → budget ~25 min).
- GPU-vs-CPU: nets are tiny (H≤256, batch=32 games); 8-thread CPU already uses ~7.8 cores and per-update cost is dominated by batched env stepping + small matmuls. The 5070 Ti wall-time was NOT measured (mandated venv is CPU-only; cu128 venv not to be used yet). Expect GPU to give little or no speedup at this scale and to forfeit CPU bit-determinism (T4). Recommendation: run the confirmatory battery on CPU, 4-way parallel (~25 min total); the `--device cuda` path exists if the parent decides otherwise, in which case re-run T4 on GPU first.

## 5. Spec ambiguities resolved (how)

1. **f_tied bias**: spec formulas show `h0 = W_in x` and `logits = W_out h_k` (no bias) but "one hidden tanh layer". Resolved: W_in, W_out bias-free linear; f_tied = one linear+tanh block WITH bias (the hidden tanh layer).
2. **Last-move bitplane**: one-hot of the cell of the most recent move in absolute board coordinates; all-zero before the first move.
3. **Argmax tie-break**: `torch.argmax` returns the first maximal index = lowest action index, matching the frozen solver tie-break.
4. **100 games/seat determinism**: argmax policy vs deterministic solver makes games within a seat identical; run as frozen (duplicates), flagged in F3.
5. **Solver board formats**: ttt solver takes a flat 9-tuple; c4 solver takes column tuples built from heights — conversion lives in `ba1_core.py` only; solvers imported unmodified.

## 6. Reproduction commands

```
cd E:/research/cirno-lane/probes/ba1
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_selftests.py
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_run.py --game ttt --H 64 --seed 9000 --device cpu --threads 8
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_run.py --game c4  --H 64 --seed 9000 --device cpu --threads 8
```

Confirmatory lane (NOT launched by this task): seeds 100–129 require `--confirmatory`; 10 seeds × 2 games × 4 H = 80 runs.

---

## 7. AMEND-2 implementation (2026-12-25)

PREREG AMEND-2 implemented exactly; all prior sections 1–6 describe the ORIGINAL (argmax-eval) harness and are retained for provenance.

### 7.1 What changed

- **A2' sampled eval**: `evaluate()` now SAMPLES policy actions at tau=1.0 from the legality-masked softmax via inverse CDF on a uniform stream frozen per (checkpoint, seat). Seeds are a deterministic function of (game, H, run seed) (`eval_action_seeds`, SHA-256-derived), drawn on the CPU RNG (lane-independent, bit-stable), and the SAME stream is shared across k=3 and k=4 of one checkpoint (common random numbers). Uniforms are pre-drawn per seat up to `max_policy_decisions` columns (ttt 9, c4 42). Reference solvers unchanged (optimal, lowest-index tie-break). `results.json` records `eval_seeds`, `eval_tau`, and per-seat W/D/L (`wdl_k3.seat_wdl`, `wdl_k4.seat_wdl`).
- **A2'' opponent mixing**: within each update batch, per game the opponent is the current policy with prob 0.5, else a frozen snapshot from a ring buffer of the 5 most recent prior update state_dicts (`torch.randint` over pool slots). Ring appends post-update detached clones each update; update 0 has an empty pool → pure self-play (frozen fallback). Mixed-game agent seat is X with prob 0.5 (frozen choice, avoids one-seat-only training). Only agent moves carry gradients (per-step trainable-row masks); opponent moves run under `no_grad`. Everything else identical: 4000 updates × 32 games, Adam 3e-4 constant, k_train=3, final checkpoint only.
- **A2''' competence gate**: `gate_pass = Y_k3 >= gate_threshold` with frozen thresholds ttt 0.25 / c4 0.375, computed from the sampled eval; stored in `results.json` (`gate_pass`, `gate_threshold`, `gate_rule`). NOT adjudicated here (parent task owns adjudication).
- **Lanes**: CPU dev = `E:\lpf_pipeline\.venv` (torch 2.14.0+cpu). GPU = `E:\research\cirno-lane\.venv` (torch 2.11.0+cu128), always invoked with `CUDA_VISIBLE_DEVICES=1` so `cuda` = RTX 5070 Ti (5090 is index 0, untouched). `ba1_selftests.py --lane cpu|gpu` writes `selftest_results.json` / `selftest_results_gpu.json`.

### 7.2 Self-tests (exact numbers)

CPU lane (torch 2.14.0+cpu, 8 threads) — `selftest_results.json`, ALL PASS:

| Test | ttt | c4 | pass |
|---|---|---|---|
| T1 reference solver (sampled eval path) | Y=1.000 (0W/200D/0L), 0.21s | Y=1.000 (0W/200D/0L), 0.92s | ✓ |
| T2 uniform-random floors | Y=0.090 (0W/18D/182L) < 0.15 ✓ | Y=0.175 (0W/35D/165L) < 0.40 ✓ | ✓ |
| T3 loop k=1 == plain head | max abs diff 0.0 (both shapes) | — | ✓ |
| T4 determinism (H32, seed 9001, 200 upd ×2 procs) | loss trace identical, max diff 0.0; eval WDL identical; Y_k3=0.055, Y_k4=0.055; walls 6.7s/6.9s | loss trace identical, max diff 0.0; eval WDL identical; Y_k3=0.190, Y_k4=0.180, Δ=−0.01; walls 11.7s/11.5s | ✓ |

T2 note: both old argmax-era floors HOLD under the sampled eval (no retuning needed; no flag triggered).

GPU lane (torch 2.11.0+cu128, RTX 5070 Ti, CUDA_VISIBLE_DEVICES=1) — `selftest_results_gpu.json`, ALL PASS:

| Test | ttt | c4 | pass |
|---|---|---|---|
| T1 reference solver | Y=1.000 (0W/200D/0L), 15.8s | Y=1.000 (0W/200D/0L), 2.2s | ✓ |
| T2 random floors | Y=0.090 < 0.15 ✓ | Y=0.175 < 0.40 ✓ | ✓ |
| T3 loop k=1 == plain head | max abs diff 0.0 (both shapes) | — | ✓ |
| T4 determinism (H32, seed 9001, 200 upd ×2 procs, cuda) | loss trace BIT-identical (max diff 0.0); eval WDL identical; Y_k3=0.070, Y_k4=0.020; walls 48.7s/39.0s | loss trace BIT-identical (max diff 0.0); eval WDL identical; Y_k3=0.180, Y_k4=0.170, Δ=−0.01; walls 42.9s/39.4s | ✓ |

**GPU bit-stability verdict: BIT-STABLE.** Loss traces bit-identical and eval WDL identical across separate processes on the 5070 Ti (cu128 venv). Per AMEND-2, the GPU lane is eligible for confirmatory runs — but see 7.4: it is ~4× SLOWER than the CPU lane at these model sizes, so the CPU lane is recommended.

### 7.3 Dev smoke (full frozen budget 4000×32, H64)

| run | lane | seed | Y_k3 | Y_k4 | Δ | seats X W/D/L | seats O W/D/L | gate_pass | train s | eval s | total s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ttt | CPU | 9002 | 0.485 | 0.500 | +0.015 | 0/97/3 (Y=0.97) | 0/0/100 (Y=0.00) | **True** (0.485≥0.25) | 74.7 | 0.22 | 74.9 |
| c4 | CPU | 9002 | 0.000 | 0.000 | 0.000 | 0/0/100 | 0/0/100 | **False** (0.000<0.375) | 135.7 | 1.71 | 137.4 |
| ttt | CPU | 9003 | 0.225 | 0.095 | −0.130 | 0/45/55 (Y=0.45) | 0/0/100 | False (0.225<0.25) | 74.2 | 0.23 | 74.4 |
| ttt | GPU 5070Ti | 9003 | 0.095 | 0.315 | +0.220 | 0/19/81 (Y=0.19) | 0/0/100 | False (0.095<0.25) | 281.1 | 0.48 | 281.6 |

Δ is fine-grained (values like 0.015, −0.13, +0.22 — not {0, 0.5, 1}) except the degenerate c4 case where both Y are exactly 0. Gate arithmetic verified: 0.485≥0.25→True; 0.000<0.375→False; 0.225<0.25→False; 0.095<0.25→False.

### 7.4 CPU vs GPU wall-times and 80-run projection

Measured (H64 full budget): ttt CPU 74.9s vs GPU 281.6s → **GPU ≈ 3.8× slower**; c4 CPU 137.4s (GPU c4 not run at full budget; extrapolate ≈516s at the same ratio). At H32/200-update (T4), GPU/CPU ratio ≈ 6×. These tiny nets (H≤256, batch 32) are kernel-launch-bound; the 5070 Ti cannot beat 8-thread CPU torch here.

Projection for 80 confirmatory runs (10 seeds × 2 games × H∈{32,64,128,256}), assuming time ∝ H (loop width; game lengths fixed): per-seed CPU ≈ (0.5+1+2+4)×(74.9+137.4) ≈ 1592s → **≈4.4 h CPU serial**; GPU ≈ 3.8× ≈ **16–17 h GPU serial**. The old pre-mixing CPU-parallel estimate was ~21–25 min; opponent mixing costs ~1.7–2.0× training time (measured: ttt 37.4→74.7s, c4 79.6→135.7s), so the same CPU parallelism now projects **~40–47 min**.

**Recommendation: run the 80 confirmatory runs on the CPU lane** (`E:\lpf_pipeline\.venv`, `--device cpu --threads 8`, multiple parallel workers). The GPU lane is verified bit-stable and correct but ~4× slower per run for this workload; use it only if CPU contention forces it. Cross-lane caveat: training RNG streams diverge between CPU and CUDA (multinomial draws come from the device generator), so the same seed gives different trajectories per lane (e.g. ttt s9003: Y_k3=0.225 CPU vs 0.095 GPU). Determinism holds WITHIN a lane; pick one lane and stick with it for the whole battery.

### 7.5 AMEND-2 reproduction commands

```
cd E:/research/cirno-lane/probes/ba1
# CPU lane self-tests + smoke
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_selftests.py --lane cpu
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_run.py --game ttt --H 64 --seed 9002 --device cpu --threads 8 --outdir runs/smoke
E:/lpf_pipeline/.venv/Scripts/python.exe ba1_run.py --game c4  --H 64 --seed 9002 --device cpu --threads 8 --outdir runs/smoke
# GPU lane self-tests (5070 Ti; CUDA_VISIBLE_DEVICES=1 is mandatory)
CUDA_VISIBLE_DEVICES=1 E:/research/cirno-lane/.venv/Scripts/python.exe ba1_selftests.py --lane gpu
CUDA_VISIBLE_DEVICES=1 E:/research/cirno-lane/.venv/Scripts/python.exe ba1_run.py --game ttt --H 64 --seed 9003 --device cuda --outdir runs/smoke
```

Seed guard unchanged: 100–129 refused without `--confirmatory` (never passed in dev/smoke). No git commands used; all writes under `probes/ba1/`.