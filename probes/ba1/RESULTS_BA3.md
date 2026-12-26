# RESULTS_BA3 — Inverted-Scaling Signature (B-A3)

Date: 2026-12-25. Prereg: `docs/PREREG_cirno_battery_2026-12-24.md` AMEND-1 A4 + AMEND-4 (both pre-execution).
Battery: 160 runs `cirno-ba3-<game>-H<h>-s<seed>`, games {ttt, c4(4x4)}, H in {32,64,128,256}
(P: ttt 2688/7424/23040/78848; c4 2816/7808/24320/79872), confirmatory seeds 110-129 (namespace now consumed),
B-A1 harness unmodified (AMEND-2 CRN-sampled eval; primary statistic uses Y at k_infer=4), CPU lane per AMEND-3.
Wall-time: ~65 min, 4 CPU workers, exit 0, 160/160 results present.

## Frozen statistic (AMEND-4)
Per (game, seed): beta = OLS slope of Y(k=4) on log2 P over the 4 capacities (pp per parameter doubling).
Seed gate-in rule: mean Y(k=4) across capacities >= 0.25 (ttt) / 0.375 (c4). Adjudication requires >=16/20 gate-in;
PASS-his-claim additionally requires 99% CI upper bound on mean beta < 0 AND >=15/20 gate-in betas negative.

## Results

| game | gate-in / gate-out | mean beta (pp/doubling) | sd | 99% CI | neg betas | descriptive only |
|------|--------------------|--------------------------|-----|--------|-----------|------------------|
| ttt  | 3 / 17 | +3.67 | 7.46 | [-21.49, +28.84] | 2/3 | conventional (bigger better) leaning |
| c4   | 8 / 12 | -5.86 | 15.69 | [-24.48, +12.75] | 5/8 | mixed, CI covers 0 |

Gate-in seed betas (pp per parameter doubling): ttt — s115 -0.58, s122 +12.29, s123 -0.69.
c4 — s111 +12.8, s113 +3.7, s117 -14.6, s118 +19.3, s119 -21.1, s121 -21.1, s126 -15.1, s129 -10.8.

## VERDICT: NO EVIDENCE (both games; gate-in 3/20 ttt and 8/20 c4, below the frozen 16/20 floor)

Per AMEND-4 this is not a NULL (which would require a measurable slope that is >=0 or seed-unstable);
the arm could not reach a measurable regime at the frozen budget.

## Reading
1. **The competence wall again.** B-A1's finding replicates harder: at the disclosed frozen budget, only
   3/40 ttt and 8/40 c4 seed-capacity cells produce policies viable vs the exact solver (ttt gate-ins sit
   exactly at the 0.25 boundary). The training-seed lottery, not capacity, dominates viability.
2. **Descriptive slope directions.** Among gate-in seeds there is no consistent inverted signature:
   ttt leans conventional (+3.7pp), c4 leans mildly inverted (-5.9pp) but 5/8 negative is far from the
   frozen >=15/20 stability bar and the CI swamps it. The claimant's "4K beats 16K" ordering shows no
   systematic analogue here at viable competence.
3. **Combined B-A1 + B-A3 ship statement (defensible, frozen-phrasing compliant).** In tractable solved
   self-play games, under fully disclosed frozen protocols, neither inference-depth substitution
   (B-A1: 24 measurable Deltas, mostly <= 0) nor inverted scaling (B-A3: no consistent viable-regime
   signature) reproduces at the claimed direction; the claimant's undisclosed "special training schedule"
   and unstated opponent class carry the entire evidentiary burden of his numbers.
4. **Frozen-rule discipline.** No grid widening, gate lowering, or seed-namespace extension post-verdict.
   A viability-first design (train to a fixed solver-win-rate budget per capacity instead of fixed updates)
   would be a NEW arm (B-A3b) requiring its own prereg.
5. Seeds 110-129 consumed. Gate exclusions reported per game above (17 ttt, 12 c4).

## Files
`runs/confirm_ba3/cirno-ba3-*/results.json` (160), `runner.log`, `jobs_ba3.txt`; adjudication
`C:\Users\akbon\AppData\Local\hermes\cache\scratch\ba3_adjudication.json` (reproducible with
`ba3_adjudicate.py` against these result files; solver SHA-256s recorded in every results.json).

---

## ERRATUM / CLARIFICATION (2026-12-26; reporting only, verdict unchanged)

Denominator clarification requested by external review: two different gate constructs appear in this lane.

- REGISTERED statistic gate (AMEND-4, seed level): a (game, seed) qualifies if its MEAN Y(k=4) across the
  four capacities >= 0.25 (ttt) / 0.375 (c4). Result: ttt 3/20, c4 8/20; adjudication floor 16/20 -> NO EVIDENCE.
  These are the registered figures.
- Run-level AMEND-2 competence field (per (game, H, seed) run, Y(k=3) >= threshold): 52/160 pass overall
  (ttt 14/80, c4 38/80). Descriptive only; B-A3 adjudication never used this field.

Section "Reading" item 1 said "3/40 ttt and 8/40 c4 seed-capacity cells" - the precise statement is
3/20 and 8/20 SEEDS under the registered seed-level rule (each seed contributing 4 capacity cells).
Item 3's "24 measurable Deltas" belongs to B-A1 and is itself corrected to 20 by the RESULTS_BA1.md erratum.
