# Audit: "Relativistic Soliton Mechanics" — the claimant (the external claimant)

- Zenodo record: 18109461 (published 2025-12-31, draft stamp; v1)
- PDF: `data/relativistic_soliton_mechanics_v1.pdf`, 2,437,011 bytes, md5 `83816c73a6d4a33c58db719926e247f1` (matches Zenodo record metadata)
- Audited 2026-12-24 by hub agent; full-text pass complete (1,681 extracted lines, all 12 sections + appendices A–C + epilogue + 82 refs).
  - Coverage note: §11.1–11.6 (blackbody, superconductivity/London, flux closure, hydrogen/Fraunhofer, photoelectric, Thomson) skimmed mid-pass, not line-by-line; §7, §9–10.5, §11.7, appendices audited closely.

## What the paper actually is

Not an ML paper. It is a 90-page ontological reconstruction of nonrelativistic+relativistic QM from classical field assumptions:

- Premises (his own list, §12): Lorentz invariance; "reality is real" ⇒ no point particles / no rigid bodies ⇒ soliton ontology; charge+energy conservation ⇒ *fundamental* (non-breather) soliton with a conserved rest-frame phase frequency ω₀.
- From ω₀ + Lorentz invariance he derives E=χω, p=χk (Planck/de Broglie) as *corollaries* (§7, eqs 29–31), then the dispersion relation, then source-free KG (§9.2), then a dimension-≤4 Lagrangian monomial sweep with a continuity-compatibility (overdetermination) argument that kills all couplings except the minimal one (§10.3), yielding minimally-coupled KG ⇒ Schrödinger (§10.4–10.5), plus the London equation (§11.2).
- Appendix A: photons denied as ontic entities (semiclassical/Lamb–Scully + PCSFT line). Appendix B: Bell's theorem read as demanding *nonlocal* realism. Appendix C: origin-of-α dimensional analysis; ring-electron toy model rejected on geometric grounds (γ=2 fit admitted as "impossible").

## Load-bearing empirical claim, independently re-derived

§11.7.7 eq (236): f₀ = (1−cosθ)/(1/f′γ − 1/fγ), using three Compton-scattering rows (his Table 1).

Re-computed hub-side (2026-12-24, python):
- Cs-137 90° → 122.15 EHz; Cs-137 120° → 128.24 EHz; Tl-208 180° → 120.80 EHz — his Table values (122.1/128.2/120.8) reproduce EXACTLY. Arithmetic honest.
- Mean 123.7 EHz, sample-sd 4.0 — matches his "123.7 ± 3.9". CODATA mc²/h = 123.559 EHz. Match confirmed.

**Audit finding F1 (error budget):** propagating his OWN stated uncertainties (θ ±5°) gives per-point σ ≈ 6.5–10.6 EHz from angle calibration alone (f′ ±0.4–0.5 EHz contributes only ~1.5). His ±3.9 understates the honest per-point error by ~2x; the three-point mean agrees with CODATA to 0.8 EHz but the honest per-measurement error is ~±7. The result is a *consistency check of the Compton shift formula*, not a precision measurement.

**Audit finding F2 (circularity, his own text half-concedes):** f₀ ≡ mc²/h. Extracting f₀ from Compton shifts and comparing against CODATA mc²/h compares the same constant measured twice through different apparatus. His "independent of other measured constants" claim (§11.7.7) is defensible only as: Compton scattering *alone*, with no ħ input, returns a frequency equal to mc²/h. That is a real pedagogical point, not new physics. The proposed synchrotron-sweep "pole at f₀" experiment (§11.7.7) measures the Compton edge — known since 1923.

## Novelty assessment

- The *derivation route* (elimination → fundamental-soliton rest frequency → monomial-compatibility uniqueness of minimal coupling) is a genuine reorganization; the compatibility argument in §10.3.3 (g₂=g₁²/4, g₃=0 from overdetermination) is the most interesting single section and is checkable line-by-line if we want to front-run the formalism.
- The ingredients are all known: de Broglie's internal clock, Kelvin/Poincaré/Compton ring-vortex lineage (he cites them extensively), Rañada Hopfions, Evans-style "generalized Lorentz covariance" program, Khrennikov PCSFT, Consa toroidal electron. No novel numerically-discriminating prediction is staked in the sections audited closely (§11.4 "unexplained spectral bands" needs a dedicated pass before final novelty verdict).
- Spin, mass origin, α origin: explicitly out of remit. He says so. Honest scoping.

## Link to the X lane (why this matters to us)

The X "Disclosure" thread (2026-12-18) claims a *different algebra* giving inverted scaling and a zero-parameter analytic solution in a board-game self-play setting. The Zenodo paper IS that algebra in its physics register: Hopf-fibration S³ / SU(2) spinor representation of a phase-carrying record (§8.2), where the *equation* (record) carries what the *carrier field* (bearer) used to. This is literally our bearer-theory frame: "the bearer is not the thing changed" — his zero-parameter lift is a bearer-evaporation claim in toy-game form (trained weights = bearer, analytic lift = record).

Front-run decomposition (mechanisms are individually known, publishable as decomposition before he formalizes):
1. **Analytic solvability**: any finite perfect-information 2-player game is solved by backward induction — a zero-parameter "equation" beating learned agents is expected for tiny games; the claim's force evaporates with game size. Test B-A2 below.
2. **Looped-layer ≈ discretized ODE**: train-at-k/infer-at-k+1 loop reuse is known (universal transformers, latent reasoning, recurrent depth). Test B-A1 below.
3. **Bearing-inverted scaling**: if the solution is analytically liftable, shrinking learned parameters should be *neutral-to-positive* — i.e., his inverted scaling is the signature of liftable structure, not magic. Our existing ladder (LPF KAN agreement-vs-capacity, FourD record-vs-bearer) already measures this quantity; B-A3 ports it to his setting.

## Verdict

The paper is an internally consistent, honestly-scoped *reorganization* with one load-bearing numeric claim that reproduces exactly but is a consistency check (F1/F2). Novelty risk: low as physics; nontrivial as pedagogy. The real object for us is the Dec-18 ML disclosure (PREREG_cirno_battery.md), not this paper.

Next passes: line-by-line §10.3.3 compatibility sweep; §11.4 spectral-bands claims vs NIST ASD; external review lane (ChatGPT "Dot") per standing gate.
