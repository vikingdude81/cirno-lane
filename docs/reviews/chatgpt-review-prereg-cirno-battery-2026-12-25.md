# ChatGPT ("Dot") design review of PREREG_cirno_battery_2026-12-24.md

- Lane: BrowserOS neo -> chatgpt.com, thread https://chatgpt.com/c/6b2eb85b-8c48-83e8-98b9-f0b7ccdb6a6f
- Date: 2026-12-25 (pre-execution gate per PREREG ship plan)
- Scope given to reviewer: design-only critique of the frozen prereg; no experiment battery on the claimant's paper (numeric audit already closed).
- VERDICT: REJECT-as-frozen; approve B-A1 + B-A3 for narrowly amended investigation; B-A2 demoted to reference solver; B-A4 -> DEFERRED immediately.
- Headline findings: (1) claim misattribution risk - reviewer says the 90% figure belongs to the trained 4K model and the claimant's zero-parameter equation is self-described as 60-75% (MUST verify against primary X source before amending); (2) both selected games are draws under perfect play -> win-rate vs optimal is a degenerate floor, vs random a ceiling; primary metric must be seat-balanced non-loss vs optimal; (3) PASS/NULL rules can both fire simultaneously -> replace with SUPPORTED / BELOW TARGET / INCONCLUSIVE on CI bounds; (4) B-A3 conflates inverted scaling vs depth-capacity substitution vs algebraic lift - logically independent; fix estimand to seed-level OLS slope (pp per log2 params) at one frozen primary depth; (5) "inverted scaling => liftable structure" phrase must be dropped (no operational definition of liftability); (6) 10 seeds give CI half-width 0.715*s_delta; point-estimate >=3pp across 3/4 configs passes only 31.25% of the time if true effects are exactly 3pp.
- TREATMENT: this file is the verbatim capture (page innerText extraction, may include minor UI chrome). Decisions remain ours. AMEND-1 to be appended to the PREREG only after the claim-attribution check against the primary X thread.

---

ow more
Worked for 2m 38s
ChatGPT said:
Verdict — REJECT

Reject the frozen version as a falsification battery. Approve B-A1 and B-A3 for a narrowly amended investigation of the underlying computational phenomena.

There are three fundamental problems. One claim has been materially misattributed, both selected games have a structural problem with the primary metric, and B-A3's proposed statistic does not identify the mechanism that the ship plan intends to publish.

The good news is that the scientifically interesting portion is salvageable without expanding the experimental scope.

1. A material error in the target claim

I recovered the December 18 Disclosure through a public mirror of the exact X status. The distinction matters considerably.

Stage	Claimant's reported result
Initial 32K model	Loses 80–90% against larger models
Looped model plus training schedule	Wins 40%
Algebraically transformed model	Wins 70%
Reduced 16K model	Performance improves
Trained 4K model	Wins 90% against SOTA
Zero-parameter analytical equation	Wins 60–75%

The 90% figure belongs to the trained 4K model. The claimant explicitly describes the analytical equation as weaker. He also describes the original game as sufficiently complex to make exhaustive enumeration impractical. 
[mirror-source citation]
+1

B-A2 consequently targets a stronger composite claim than the one published.

There is a second important distinction. The reported 3→4 inference improvement occurs before the purported algebraic transformation. The subsequent inverted scaling occurs within the transformed representation.

These are separate observations in his account. The preregistration currently conflates them.

2. Per-arm verdicts
Arm	Verdict	Principal defect
B-A1	APPROVE-WITH-AMENDMENTS	Degenerate primary metric and unspecified comparison
B-A2	REJECT	Misattributed claim and invalid inference from finite solvability
B-A3	APPROVE-WITH-AMENDMENTS	Valuable empirical question, unsupported mechanism inference
B-A4	REJECT / DEFER	Proposed comparison does not instantiate the claimed mechanism
B-P1	CLOSED	Prior audit accepted as supplied
Numbered amendments
3. B-A1 — Correct the structural floor and ceiling

Severity — Blocking.

Both ordinary tic-tac-toe and gravity-based 4×4 Connect Four are draws under perfect play from the initial position. 
ksvi.mff.cuni.cz
+1

That creates disastrous measurement conditions.

Policy quality	Win rate against optimal opponent
Terrible	0%
Competent	0%
Perfect	0%

An enormous improvement in policy quality can produce exactly zero movement in the registered endpoint.

Against random opponents, the opposite problem arises. A competent policy may already be too close to the ceiling to gain three percentage points.

Minimum amendment

Designate one primary endpoint in advance.
Use seat-balanced non-loss probability against the optimal opponent as the primary measure of defensive competence.
Retain win rate against random as a separate descriptive endpoint.
Report wins, draws and losses separately.
Freeze optimal-action tie-breaking, seat allocation and evaluation-game counts.
Flag insufficient headroom explicitly.

The random and optimal opponents must never be interchangeable opportunities to declare PASS.

4. B-A1 — Freeze the actual 3→4 estimand

Severity — Blocking.

The current grid permits several interpretations of improvement.

Register precisely:

Δ
𝑐
,
𝑠
=
𝑌
𝑐
,
𝑠
(
𝑘
i
n
f
e
r
=
4
)
−
𝑌
𝑐
,
𝑠
(
𝑘
i
n
f
e
r
=
3
)
,
𝑘
t
r
a
i
n
=
3
Δ
c,s
	​

=Y
c,s
	​

(k
infer
	​

=4)−Y
c,s
	​

(k
infer
	​

=3),k
train
	​

=3

where 
𝑐
c denotes the game–architecture configuration and 
𝑠
s the training seed.

Both measurements must use the same trained checkpoint and matched evaluation conditions. The remaining inference depths are descriptive.

Also freeze the training schedule, checkpoint-selection rule, action-selection policy, recurrent block definition and treatment of failed training runs.

A fourth application of shared weights increases inference computation. It does not quadruple independently learned parameters.

Furthermore, inference-depth extrapolation in recurrent transformers already has an established research literature, including successful extrapolation and degradation from excessive recurrence. 
arxiv.org
+1

Claim ceiling: A positive result establishes a local inference-depth benefit. It cannot establish the necessity of an algebraic lift.

5. Replace the contradictory PASS/NULL rules

Severity — Blocking.

The current definitions overlap.

Suppose three configurations produce gains of:

+3.4 pp, CI [−1.2, 8.0]
+4.1 pp, CI [−0.8, 9.0]
+3.2 pp, CI [−2.0, 8.4]

The battery simultaneously satisfies PASS and NULL.

Conversely, a precisely estimated +2.5 pp improvement satisfies neither.

Register three outcomes instead.

Decision	Rule
SUPPORTED	At least three configurations have lower confidence bounds ≥3 pp
BELOW TARGET	At least two configurations have upper confidence bounds <3 pp
INCONCLUSIVE	Everything else

This correctly distinguishes evidence for the specified magnitude from insufficient precision.

The 3 pp threshold is your operational definition of meaningful improvement. The claimant supplied no corresponding quantitative threshold for the extra inference loop.

6. Seed counts and confidence-interval sizing

Severity — Major.

Ten seeds are not inherently inadequate. Their adequacy depends on the variability of the paired differences.

For ten independent training seeds, the ordinary two-sided 95% paired-
𝑡
t interval has approximate half-width

ℎ
=
2.262
𝑠
Δ
10
=
0.715
𝑠
Δ
.
h=2.262
10
	​

s
Δ
	​

	​

=0.715s
Δ
	​

.

These calculations use standard Student-
𝑡
t critical values. 
itl.nist.gov
+1

Across-seed SD	95% CI half-width	Observed gain needed for lower bound ≥3 pp
2 pp	1.43 pp	4.43 pp
4 pp	2.86 pp	5.86 pp
6 pp	4.29 pp	7.29 pp
10 pp	7.15 pp	10.15 pp

There is another subtle weakness. Under symmetric, independent estimation errors, if all four true effects are exactly +3 pp, the current point-estimate rule passes only

𝑃
(
𝑋
≥
3
)
,
𝑋
∼
B
i
n
o
m
i
a
l
(
4
,
0.5
)
=
5
16
=
31.25
%
.
P(X≥3),X∼Binomial(4,0.5)=
16
5
	​

=31.25%.

That is before adding confidence requirements.

For a simple conservative multiplicity policy covering four B-A1 configurations and one preregistered B-A3 aggregate, use 99% individual intervals for 95% simultaneous coverage through Bonferroni. The resulting B-A1 half-width becomes approximately 
1.028
𝑠
Δ
1.028s
Δ
	​

. 
itl.nist.gov
+1

Minimum amendment: Retain the declared seeds if the budget is fixed, acknowledge the achievable precision, and permit INCONCLUSIVE. Freeze the evaluation-game count. Training seeds are the independent replication units. Thousands of games from one checkpoint cannot substitute for independent training runs.

These interval calculations assume reasonably behaved independent seed-level estimates. Severe saturation or concentrated discrete outcomes weaken that approximation.

7. B-A2 — Remove the analytic-solvability deflation claim

Severity — Fatal to this arm's stated purpose.

There are three distinct propositions here.

A finite deterministic perfect-information game admits a game-theoretic solution.
Its optimal strategy can be practically computed and stored.
Its strategy admits a compact analytical representation that transfers across games.

The first does not establish either of the others.

A retrograde database contains potentially enormous amounts of game-specific information. Describing it as zero learned parameters is technically defensible. Treating its representational cost as zero is misleading.

Additionally:

Perfect tic-tac-toe guarantees non-loss, not 100% wins.
A reported SOTA percentage is insufficient to define a reproducible opponent.
The claimant explicitly describes a game resistant to enumeration.
No universal game-size threshold exists for practical retrograde feasibility independently of representation, hardware and algorithm.

Minimum amendment: Retain B-A2 solely as the exact reference underlying the other arms. Record its storage and computational costs. Remove its independent falsification verdict, the SOTA comparison and the unsupported feasibility-threshold deliverable.

This is the arm closest to deflation theater.

8. B-A3 — Separate three mathematically different hypotheses

Severity — Blocking.

This is the most important amendment for your broader research program.

The preregistration currently treats the following as interchangeable.

Hypothesis	Mathematical statement
Inverted scaling	Performance declines with increasing parameter count
Depth–capacity substitution	Fewer parameters are needed to attain a specified performance as inference depth increases
Algebraic lift	A different representation exposes a simpler underlying solution

These are logically independent.

Consider this hypothetical performance table.

Parameters	Three loops	Four loops
4K	60%	80%
16K	80%	90%
64K	90%	95%

At an 80% performance target, the required parameter count falls from 16K to 4K.

That is genuine depth–capacity substitution.

Every fixed-depth scaling slope is nevertheless positive. Your registered B-A3 would return NULL despite the phenomenon described in its setup occurring exactly.

The reverse is also possible. Negative slopes at every inference depth can occur without any depth–capacity substitution.

Minimum amendment: Restrict the confirmatory B-A3 claim to inverted scaling under the registered training and inference protocol. Remove the asserted implication from finite solvability and the equivalence with required capacity.

The existing grid can remain unchanged.

9. B-A3 — Eliminate freedom in the ≥2σ rule

Severity — Blocking.

The current registration leaves unresolved:

Which inference depth determines PASS?
Which parameter counts constitute the grid?
Whether slope is fitted separately or pooled across architectures and games.
Whether 
𝜎
σ denotes seed SD, regression residual SD or standard error.
What qualifies as seed stability.
Whether a single poor large-model configuration can drive the result.

At 20 seeds, a two-sided 95% Student-
𝑡
t threshold is 2.093 standard errors. For a 99% interval it is 2.861. 
itl.nist.gov

A search across five inference depths, two architectures and two games offers 20 opportunities for a favorable slope. Under an illustrative independent standard-normal null, the probability of at least one negative 
2
𝜎
2σ excursion is approximately 37%. Actual dependence changes that figure.

Minimum amendment: Freeze one primary inference depth, preferably four, and define the statistic as a seed-level slope in percentage points per parameter doubling.

𝛽
𝑐
,
𝑠
=
OLSslope
⁡
(
log
⁡
2
𝑃
,
 
𝑌
𝑐
,
𝑠
(
𝑃
,
4
)
)
β
c,s
	​

=OLSslope(log
2
	​

P, Y
c,s
	​

(P,4))

Preregister the equal-weight configuration aggregate within each seed. Use its 20 seed-level values for inference. Retain the individual configuration slopes as descriptive results.

Define stability numerically in advance. For example, at least 15 of 20 aggregate seed slopes negative, with zero treated as a nonnegative result.

A statistically negative slope establishes a directional association. Its practical magnitude should be reported separately.

10. B-A3 — Bound the optimization confound

Severity — Major.

The claimant could fairly argue that:

Larger models received insufficient optimization.
A common learning rate disadvantaged particular widths.
Self-play generated different training distributions across capacities.
The smaller models enjoyed stronger implicit regularization.
The alleged scaling inversion depended on an algebraic representation absent from your implementations.

All five are legitimate objections.

Freeze what the training budget means, including updates, self-play exposure, optimization schedule and checkpoint selection. Record the hardware-lane assignment independently of capacity.

Even after those amendments, the permissible conclusion remains:

Under the specified training protocol, decreasing parameter count improved measured performance over the registered capacity range.

That would be publishable empirical content. It would leave the causal explanation open.

11. B-A4 — Invoke DEFERRED immediately

Severity — Fatal to the proposed interpretation.

I located the December 24 follow-up, although the accessible mirror did not expose its attached technical image. My assessment therefore relies on your supplied OCR description. 
[mirror-source citation]

Latency coding and rate coding already differ in information transmission, temporal resolution and spike requirements. A generic performance difference between them has several conventional explanations. 
frontiersin.org

A positive result would establish no resonant spinor mechanism. A negative result would leave the claimant free to object that the proposed physical dynamics were absent.

The assumption that a genuine timing law must improve these particular board-game policies has no established justification.

Minimum amendment: Mark B-A4 DEFERRED before execution. The scientific mismatch is sufficient reason independently of the one-afternoon engineering limit.

12. Internal contradictions
Preregistration statement	Contradiction
Zero-parameter solver beats SOTA 90%	Disclosure assigns 90% to the trained 4K model
Solver expected to win 100% at tic-tac-toe	Optimal play produces a draw
B-A1 PASS ≥3 pp / NULL if CI includes zero	Both verdicts can occur simultaneously
B-A2 establishes liftability	Exhaustive solvability does not establish compact representation
B-A3 measures needed capacity	Its endpoint measures performance at fixed capacity and depth
Negative slope ≥2σ	Direction and uncertainty convention are underspecified
Same statistic across three research lanes	Comparable numerical form does not establish comparable scientific meaning
Publish mechanism decomposition	No registered contrast identifies the proposed mechanism
B-A4 minimal timing control	The claimed physical mechanism is absent from the comparison
13. Is B-A3 the genuinely valuable cross-lane result?

Potentially, yes. But I would preserve B-A1 alongside it.

The interesting connection to your existing research is the distinction between the information represented and the computational resources used to express it.

Research lane	Relevant question
LPF / KAN	How does agreement depend on representational capacity?
FourD	Which observed properties survive changes in the computational bearer?
B-A1	Can additional computation improve performance with identical stored weights?
B-A3	Can greater stored capacity systematically degrade performance under a fixed protocol?

B-A1 supplies an independent computational dimension that makes B-A3 more interpretable. B-A2 supplies the reference solution.

The most interesting conceptual distinction is between stored parameters, executed computation and achieved competence.

However, those three lanes cannot be treated as evidence of one mechanism merely because their plots have similar slopes. Their capacity definitions, outcome variables and interventions differ.

I would also remove the ship-plan phrase “inverted scaling ⇒ liftable structure.” The design contains no independent operational definition of liftability with which to establish that implication.

A defensible publication framing would be:

Inference Depth and Representational Capacity in Solved Self-Play Games

That remains scientifically meaningful regardless of the external claimant's eventual disclosure.

Final disposition
Decision	Recommendation
Spend seeds under the current freeze	NO
Append a pre-execution amendment	YES
Preserve B-A1	Yes, with corrected scoring and adjudication
Preserve B-A2	Reference solver only
Preserve B-A3