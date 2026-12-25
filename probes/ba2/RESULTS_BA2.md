# RESULTS — Battery Arm B-A2: Exact Reference Solvers + Vacuity Boundary

> **STATUS NOTE (AMEND-1, 2026-12-25):** Per PREREG AMEND-1 (`docs/PREREG_cirno_battery_2026-12-24.md`), B-A2 is NOT an independent falsification arm — finite solvability of these games does not address the claimant's stated game ("impossible to fully enumerate"). What survives and is used: (i) these solvers are the **exact optimal/reference opponent** for B-A1's amended primary endpoint; (ii) the infeasibility table delimits the **vacuity boundary** — at or below 4x5 the zero-parameter claim is settled by construction, above 5x5 enumeration cannot settle it, which is exactly the regime the claimant's own language places his game in; (iii) the ~90% win-rate-vs-weak-baseline figure reproduced here with **zero parameters** shows that a "beats baselines ~90% of the time" statistic carries no evidence of structure without a stated opponent class.
> **Independent re-verification (hub, same day):** `verify_ba2.py` re-run — all win/draw/loss counts, game values, state counts, and cross-check results byte-identical; only wall-clock timings differ.

**Pre-registration:** `E:\research\cirno-lane\docs\PREREG_cirno_battery_2026-12-24.md` (frozen; arm B-A2)
**Date run:** 2026-12-25 | **Environment:** Python 3.11.9, Windows, pure stdlib (no GPU, no network, no learning)
**Namespace:** `E:\research\cirno-lane\probes\ba2\` | **Random seed (declared before run):** 20261224
**Determinism:** every number below is reproducible by re-running the listed scripts; no stochasticity outside seeded random opponents.

> **Zero-learning note (required by PREREG):** every table in this document is generated
> from game rules alone — retrograde analysis and backward induction over the game graph.
> There is no training, no fitting, no parameters, and no data anywhere in this arm.
> The solvers are exact by construction, not learned approximations.

---

## 1. What was built

| File | Role |
|---|---|
| `ttt_solver.py` | Exact retrograde solver, 3×3 tic-tac-toe, D4 symmetry reduction (765 canonical positions) |
| `connect4_solver.py` | Exact retrograde solver, Connect-4 (W×H, k-in-a-row, gravity), memoized backward induction; budgets + progress hook |
| `crosscheck_c4.py` | Independent validation: full-graph backward induction over ALL parity-feasible boards (flat 2-bit/cell integer encoding) — different algorithm AND representation from the DFS solver |
| `verify_ba2.py` | Plays each solver vs mirror baseline and 500 seeded random opponents; naive-minimax and self-play sanity checks |
| `feasibility_probe.py` | Node counts + wall-time + exact state-space bounds for 4×4, 4×5, 5×5 (and bounds-only 6×6, 7×6) |
| `verify_ba2_results.json`, `feasibility_report.json`, `feasibility_probe_log.txt` | Machine-readable outputs of the runs |

Value convention everywhere: **+1 = X (first player) wins, 0 = draw, −1 = O wins.**

---

## 2. Solver results (exact, zero parameters)

### Tic-tac-toe (3×3)
- Reachable positions: **5,478** (raw) → **765** canonical under D4 symmetry (7.16× compression).
- Game value (X perspective): **0 = draw** — the Zermelo-optimal result, as known since 1913.
- Solve time: 0.074 s. Naive no-memo minimax agrees (value 0). Perfect self-play: draw.

### Connect-4, 4×4 board, k=4 (gravity)
- States solved: **139,625** distinct positions, 278,795 `value()` calls, **0.88 s**.
- Game value (X perspective): **0 = draw**.
- **Cross-validated:** the independent full-graph retrograde solver (all 201,755 parity-feasible
  gravity boards, integer encoding, decreasing-piece-count induction) returns the identical value.
  Naive minimax agrees on 3×3k3 and 3×4k4. Perfect self-play reproduces the computed value.

---

## 3. Win rates (primary metric vs baselines)

Solver colors alternate by game index; random opponents are uniform over legal moves,
seeded `Random(20261224 + i)` per game. 500 games per solver.

| Matchup | Win | Draw | Loss | Win rate | Non-loss rate |
|---|---|---|---|---|---|
| TTT solver vs 500 random | 449 | 51 | **0** | 89.8% | **100%** |
| Connect-4 4×4 solver vs 500 random | 413 | 87 | **0** | 82.6% | **100%** |
| TTT solver (X) vs mirror baseline | — | draw | — | — | — |
| TTT solver (O) vs mirror baseline | win | — | — | — | — |
| Connect-4 4×4 solver (X) vs mirror | — | draw | — | — | — |
| Connect-4 4×4 solver (O) vs mirror | — | draw | — | — | — |

**Invariant enforced and verified:** the exact solver never loses a single game
(`solver_never_loses: true` over all 1,004 played games). This is a theorem-level
property of perfect play, not an empirical trend.

Mirror baseline = deterministic symmetry heuristic (mirror the opponent's last move
across the board's vertical axis / column mirror; fixed fallback when the mirror cell
is occupied). It is a baseline, not a perfect player — hence the TTT solver wins as O.

---

## 4. Claim deflation

The external claim: *"a zero-parameter equation beats 90% SOTA on self-play games."*

1. **On the cited game class (finitely solved games), the claim is vacuous.**
   Tic-tac-toe has been finitely solved since Zermelo (1913); 4×4 Connect-4 is solved
   here in under a second by pure rules. An exact solver attains the theoretical maximum
   — 100% non-loss, guaranteed by construction — so there is no headroom for any
   "equation" to beat. Note also that the ~90% figure itself is reproducible with zero
   parameters: our exact TTT solver beats random opponents 89.8% of the time. A "90%"
   number against weak baselines is a baseline artifact, not evidence of a formula.
2. **The claim only has potential content above the retrograde-feasibility threshold**
   (Section 5). Below it, "beats SOTA" is refuted by trivial exact play; above it, the
   claimant must name a game class and mechanism — enumeration no longer settles it,
   and the battery flags that region as requiring real content rather than deflating it.

---

## 5. Infeasibility threshold (where retrograde stops being feasible)

Budgets: 6,000,000 states / 1,800 s. Measured throughput ≈ 98k–159k states/s
(Python 3.11.9, this workstation, ~6 GB RAM available).

| Board (W×H, k=4) | Parity-feasible boards (exact DP) | States evaluated | Wall-time | Status |
|---|---|---|---|---|
| 4×4 | 201,755 | 139,625 | 0.88 s | **solved** (draw) |
| 4×5 | 3,039,959 | 1,385,521 | 9.79 s | **solved** (draw) |
| 5×5 | 171,976,899 | 6,000,001 (cut off) | 61.1 s | **budget-exceeded** |
| 6×6 | 600,524,301,377 | — | — | bounds only (never run) |
| 7×6 (standard Connect-4) | 70,728,639,995,483 | — | — | bounds only (never run) |

Raw gravity-board bound `(2^(H+1)−1)^W`: 4×4 = 923,521; 4×5 = 15,752,961; 5×5 = 992,436,543;
6×6 ≈ 4.20×10^12; 7×6 ≈ 5.33×10^14. The parity-feasible column is the tighter, exact
upper bound on reachable states (#X − #O ∈ {0,1} is necessary for reachability).

**Threshold statement:** exact retrograde analysis is comfortably feasible through
**4×5 Connect-4** (1.39M states, 9.8 s). The boundary is **5×5**: ≥ 171,976,899
parity-feasible states; the probe was cut off at 6,000,001 states / 61.1 s (~98k/s),
and a full solve would need **~77 GB of memo RAM at ~450 B/state** (vs ~6 GB available)
and ≥ ~29 minutes extrapolated at measured throughput — infeasible on both axes
(RAM is the binding constraint; throughput degrades further as the memo outgrows cache).
At 6×6 (6.0×10^11) and the standard 7×6 game (7.1×10^13 boards) enumeration is
astronomically infeasible by pure rules on any commodity hardware.

---

## 6. Reproduction

```bash
cd E:\research\cirno-lane\probes\ba2
python ttt_solver.py            # TTT exact solve + statistics
python connect4_solver.py 4 4 4 # Connect-4 4x4 exact solve
python crosscheck_c4.py 4 4 4   # independent full-graph validation (expect AGREE)
python verify_ba2.py            # 500 random + mirror games, sanity checks -> verify_ba2_results.json
python feasibility_probe.py     # scaling probe -> feasibility_report.json (+ log)
```

All scripts are deterministic; re-running reproduces every number in this document
(random games use the declared seed 20261224).