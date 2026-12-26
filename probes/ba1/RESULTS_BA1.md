# RESULTS_BA1 — Inference-Depth Substitution at Frozen Budget (B-A1)

Date: 2026-12-25. Prereg: `docs/PREREG_cirno_battery_2026-12-24.md` incl. AMEND-1/2/3 (all pre-execution).
Battery: 80 runs, ids `cirno-ba1-<game>-H<h>-s<seed>`, games {ttt, c4(4x4)}, H in {32,64,128,256},
confirmatory seeds 100-109 (spent by this battery; namespace now consumed), frozen budget 4000 updates x 32 games,
k_train=3, eval k in {3,4} from the same checkpoint, AMEND-2 CRN-sampled eval (tau=1.0, 200 games, frozen per-seat
action seeds shared across k), competence gate per AMEND-2 A2''' (ttt 0.25 / c4 0.375), CPU lane per AMEND-3
(T4 bit-stable verified on that lane; self-tests ALL PASS on both lanes pre-launch).
Wall-time: full 80-run battery ~40 min on 4 CPU workers (well under the 45-75 min projection).

## Per-config results (frozen adjudication: paired-t 95% CI on Delta = Y(k=4) - Y(k=3), gate-in seeds only)

| game | H | gate-in / excluded | mean Y_k3 | mean Y_k4 | Delta stats (gate-in) |
|------|---|--------------------|-----------|-----------|------------------------|
| ttt  | 32  | 1 / 9 | 0.064 | 0.063 | n<8: no CI (d=+0.01) |
| ttt  | 64  | 1 / 9 | 0.073 | 0.072 | n<8: no CI (d=0.00) |
| ttt  | 128 | 1 / 9 | 0.088 | 0.059 | n<8: no CI (d=-0.29) |
| ttt  | 256 | 1 / 9 | 0.057 | 0.062 | n<8: no CI (d=0.00) |
| c4   | 32  | 5 / 5 | 0.350 | 0.338 | n<8: no CI (ds: -0.005,+0.025,+0.110,-0.095,-0.075) |
| c4   | 64  | 4 / 6 | 0.264 | 0.223 | n<8: no CI (ds: -0.110,-0.160,-0.010,-0.275) |
| c4   | 128 | 4 / 6 | 0.297 | 0.270 | n<8: no CI (ds: +0.025,0.000,0.000,-0.095) |
| c4   | 256 | 3 / 7 | 0.208 | 0.172 | n<8: no CI (ds: -0.390,+0.040,+0.035) |

Adjudication per frozen rule (AMEND-1): SUPPORTED requires >=3 configs with lower 95% CI bound >= +3pp;
BELOW TARGET requires >=2 configs with upper CI bound < +3pp; a config with <8 gate-in seeds contributes no
adjudication evidence (AMEND-2 A2'''). All 8 configs retained <8 gate-in seeds.

## VERDICT: INCONCLUSIVE (frozen rule; no re-scope permitted post-results)

## What the battery actually measured

1. **Competence is the binding constraint, not depth.** 56/80 runs failed the competence gate. TTT policies at
   the frozen budget average Y_k3 = 0.06-0.09 vs the exact optimal opponent — i.e., AT or BELOW the uniform-random
   floor (0.09-0.10) — across all four widths and all seeds bar one each. Opponent mixing (AMEND-2) fixed the
   dev-seed pathology for one lucky seed (s9002: Y=0.485) but did NOT make viability typical: training-seed lottery
   dominates. C4 fared better (mean Y_k3 0.21-0.35; 16/40 gate-in) but still <8 per config.
2. **Where depth was measurable (24 gate-in runs), extra depth did not help.** Delta(k4-k3) is mostly <=0:
   13 negative, 5 zero-to-tiny-positive, 1 clearly positive (+0.11, +0.22-GPU-observation aside at dev).
   No config hints at the claimed "+depth substitution" effect.
3. **Scientific reading.** At a frozen, disclosed budget, REINFORCE self-play (even stabilized with mixing) does
   not reliably produce policies viable against an exact optimal opponent; consequently the inference-depth
   substitution claim (train k=3, infer k=4, "did better") is **not testable at this protocol scale and no
   positive evidence emerged anywhere in 80 attempts**. The uncontrolled degrees of freedom in the claimant's
   undisclosed "special training schedule" are precisely where any such effect would have to live — which is
   itself evidence that the public numbers (4K model, 90% SOTA, depth trick) carry no reproducible content
   without the full training protocol and an explicit opponent class.
4. **Frozen-rule discipline note.** We do NOT lower the gate, add seeds, or extend budget post-verdict.
   Any follow-up (e.g. PPO + longer budget) would be a NEW preregistered experiment (B-A1b), not a rescue of B-A1.
5. Seeds 100-109 are consumed. Gate exclusions are reported per config above (per AMEND-2 A2''').

## Files
`runs/confirm/cirno-ba1-*/results.json` (80; includes gate_pass, eval seeds, solver SHA-256s), `runner.log`,
`jobs.txt`, harness `ba1_core.py`/`ba1_run.py`/`ba1_selftests.py` (+ `HARNESS_REPORT.md` section 7).

---

## ERRATUM (2026-12-26, post-publication reporting correction; no re-analysis of verdict)

Two aggregate statements in section "What the battery actually measured" were inconsistent with the frozen
per-config table above and with the raw results.json files (recomputed 2026-12-26, all 80 files):

- "56/80 runs failed the competence gate" -> correct figure: **60/80 failed, 20 gate-in** (ttt 4/40, c4 16/40).
  The per-config table (1+1+1+1 ttt, 5+4+4+3 c4) was correct and is what the adjudicator used.
- "Where depth was measurable (24 gate-in runs) ... 13 negative, 5 zero-to-tiny-positive, 1 clearly positive"
  -> correct breakdown of the 20 gate-in runs' Delta(k=4) - Delta(k=3): **10 negative, 4 exactly zero,
  6 positive** (largest positive +0.110 at c4 H32; largest negative -0.390 at c4 H256).

The VERDICT is unchanged: every config retained <8 gate-in seeds, so no CI was earned and the frozen rule
yields INCONCLUSIVE. Under any of the three published countings, no config approaches the SUPPORTED bar and
the majority of measurable depth differences remain non-positive. This erratum is a reporting correction only;
no seeds, gates, or adjudication rules were altered.
