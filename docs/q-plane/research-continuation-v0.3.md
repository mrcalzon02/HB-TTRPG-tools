# Q-Plane / Q-Range Vector Mathematics — research continuation v0.3

**Recorded:** 2026-12-05 (Alaska)  
**Status:** owner-directed mathematical requirements, exact conditional geometric identities, and unresolved research hypotheses. Not a validated physical theory.  
**Prior records:** [v0.1 foundational specification](../q-plane-math-theory.md), [v0.2 spatial Q-transit and test register](research-continuation-v0.2.md), [environmental hypotheses](environmental-coherence-hypotheses.md), [executed v0.1 validation](validation.md).

This addendum records the discussion following the v0.2 spatial-transit publication. Preserve prior research, original artwork and numerical results. The owner's latest corrections are: B is the angular heading at Maximum Delta, partially derived from Strange Entry; Maximum Delta is fundamental to deriving intrinsic coherence; and coherence may denote several distinct intra- and inter-referential relationships, including possible proximity correlations and directionality in a surrounding medium. These requirements refine v0.2 without adopting an empirical physical law.

## 1. Q-Delta admissibility rather than arbitrary reconstruction

Given an incomplete initial referential Q0 and observations D, let D_Q(Q0,D,F) denote the set of admissible candidate Delta curves in frame F. This is a proposed set-valued admissibility operator, not yet a complete algorithm. Include attachment identity, declared progression, signed half-space constraint, endpoint and directional constraints, regularity, and all available uncertainty. Each candidate retains its independent geometric descriptors. The original non-crossing half-wave is a restricted baseline; general spatial transit is a fundamental requirement.

Do not choose a unique candidate merely because it fits the observed endpoints. Internal consistency can restrict candidates, but does not introduce independent information. Carry the admissible family into prime-distance probability exclusion, coherence evaluation and the Critical Delta adequacy criterion. Distinguish the failure of one curve from failure of the entire current model family. A successor is a representational decision, not automatically an observed physical interaction.

## 2. Corrected notation: B is an angle, not an arbitrary coefficient

The owner clarified that B describes the angle at Maximum Delta and is at least partially derived from the Strange Entry angle.

| Symbol | Meaning |
|---|---|
| S, E | Source and return attachments |
| L | Chord length, if nonzero |
| alpha, beta | Strange Entry azimuth and elevation in a declared local frame |
| q | Normalized progression, not necessarily time |
| A | Maximum normal Delta displacement for the single-plane arc |
| q* | Position of that maximum in the declared parameterization |
| B | Heading angle of the curve tangent at Maximum Delta, relative to the declared in-plane reference axis |
| e | Independent eccentricity descriptor; the baseline sine has a particular scalar convention |
| lambda | Auxiliary deformation coefficient used only in the examples below; not B |

The B-as-tangent-heading interpretation is the current proposed mathematical implementation of the owner's angular requirement. It is not an already derived physical law. Store the full tangent and reference frame as well as B. Do not confuse B with beam context (denoted mathcal B in v0.2), the Strange Entry elevation beta, quantum phase, or a length.

Let (a,b,n) be the right-handed orthonormal local basis and r(q) a regular candidate curve. Let its signed height relative to the reference plane through S be h(q)=(r(q)-S) dot n, and suppose q* is an interior differentiable maximum of |h(q)|, with nonzero height. Then h'(q*)=r'(q*) dot n=0. Thus the tangent at this normal-height maximum is parallel to the Q-plane. Its elevation relative to the plane is zero; its in-plane heading can still vary:

B = atan2(r'(q*) dot b, r'(q*) dot a).

Use a documented angular range, wrap convention and units. B is undefined if the projected tangent vanishes. For multiple equal maxima, preserve the set of peak headings or an explicitly documented selection rule. Endpoints, nondifferentiable peaks, and maxima relative to a line or another curve need separate treatment; their tangents are not generally parallel to the reference plane.

The proposed dependency is B=f(alpha,beta,e,A,L,progression,curve constraints,...). Strange Entry must constrain the construction, but the function f has not been derived. Entry and peak angles alone are not sufficient to prove a unique spatial curve.

## 3. Conditional derivations and non-uniqueness

### 3.1 Baseline eccentricity and Maximum Delta

For the v0.1 baseline z(q)=s A sin(pi[q+e q(1-q)]), with s in {-1,+1}, A>0, |e|<1 and 0<=q<=1, the phase is strictly increasing. The absolute maximum is A at q* satisfying q*+e q*(1-q*)=1/2. Consequently e=(1/2-q*)/[q*(1-q*)]. This is an exact identity for that shape and parameterization, not a universal definition for an arbitrary spatial curve.

### 3.2 Spatial counterexample with fixed endpoint tangents

Take a generic dimensionless or consistently length-scaled local example, with q in [0,1], L>0, A>0, and a signed normal orientation s=+1 or -1:

    x(q) = L q
    y(q) = lambda q^2(1-q)^2(2q-1)
    z(q) = s A sin(pi q)

The endpoints are (0,0,0) and (L,0,0). Since the lateral polynomial and its first derivative vanish at both endpoints, the entry tangent is (L,0,s A pi) and the return tangent is (L,0,-s A pi) for every lambda. The normal displacement has one absolute maximum A at q*=1/2, independent of lambda. The x coordinate is strictly increasing, so the curve is regular and injective; its interior remains in the selected open half-space.

At the peak, put u=q-1/2. The lateral polynomial is lambda(u/8-u^3+2u^5). Therefore r'(q*)=(L,lambda/8,0), and

    B = atan2(lambda/8,L)
    lambda = 8 L tan(B)  (for -pi/2 < B < pi/2 in this restricted example).

The second equation is an inversion within this particular family, not a general law mapping Strange Entry to B. This restricted monotone-chord family does not cover every spherical heading. The example fixes entry and return directions while allowing B to vary; an additional shape rule is necessary to derive B from entry.

For lambda != 0 the example has nonzero torsion at the peak. The peak derivatives are r''=(0,0,-s A pi^2) and r'''=(0,-6 lambda,0). Under the standard torsion convention,

    tau(q*) = -6 s L lambda / [A pi^2 (L^2+(lambda/8)^2)].

This follows from det(r',r'',r''') / ||r' x r''||^2. It illustrates genuine spatial deformation rather than a merely tilted planar arc.

### 3.3 Fixing B still does not determine the entire curve

Add to y(q) the perturbation

    k q^2(1-q)^2(q-1/2)^2,

where k is any finite auxiliary coefficient in consistent units. This term and its first derivative vanish at both endpoints and at q*=1/2. It preserves the attachment points, entry/return tangent vectors, normal Maximum Delta, peak location and B. It changes the intervening shape for nonzero k. The monotone x coordinate and strict normal half-space remain unchanged.

More generally a smooth perturbation that vanishes with its first derivative at the endpoints and at a specified interior peak preserves those boundary data, provided all remaining admissibility conditions hold. Even a known B is a constraint, not a guarantee of unique reconstruction. Prime exclusion and uncertainty must retain unresolved alternatives.

## 4. Maximum Delta as the foundation of intrinsic Q-coherence

The owner's direction is to use Maximum Delta to derive coherence. A candidate geometric coherence functional is

    C_Delta = F_Delta(A,B,e,alpha,beta,L,progression,reference,...).

No specific functional form, monotonicity, or probability interpretation has yet been adopted. A is a displacement, not itself a dimensionless score. If an illustrative normalization uses A/L or a matched critical displacement, record the reference, units, interval and domain; different normalizations have different meanings. A normal-height maximum is not the same as deviation from a reference line, trajectory variance of an ensemble, an angular error, or a phase change.

B and the entry direction describe how the excursion develops; they must not be lost in a peak-only scalar. A large excursion may return, and an angular change can be significant without a large normal excursion. Intrinsic coherence and Critical Delta remain distinct: the first characterizes geometric compatibility, while the second is a proposed adequacy/transition criterion.

Retain the earlier prime-gap compatibility and directional cosine scores as separate restricted proposals, not replacements for the owner's Maximum-Delta-based coherence requirement.

## 5. Coherence is a typed state, not one interchangeable scalar

Use explicit names to avoid the previous collision between C_P (prime-gap compatibility) and proximity coherence. A proposed coherence record is

    C_Q = (C_Delta, C_prox, C_dir, C_env, C_phase)

with prime-gap compatibility C_prime retained separately (the historical C_P). Each component includes its definition, units or normalization, referentials, provenance, uncertainty and defined/unknown/not-applicable status. The tuple is a structured record, not necessarily a mathematical vector space or a set of commensurate numerical scores.

| Component | Intended meaning | Scientific boundary |
|---|---|---|
| C_Delta | Intrinsic geometric compatibility with the original Q, derived principally from Maximum Delta and its directional geometry | Proposed Q metric, not a physical force |
| C_prox | Possible relational correlations between neighboring Q-states, including a shared origin or proximity | Proximity and shared origin alone do not establish quantum coherence or a causal interaction |
| C_dir | Alignment of directions between Q-states or relative to a declared reference direction | Directional alignment is not quantum phase coherence |
| C_env | Context-dependent compatibility/uncertainty associated with surrounding conditions such as a medium | Density alone does not determine interaction behavior; no monotonic or additive environmental law is established |
| C_phase | Phase coherence when a physically or mathematically defined phase relationship exists | Separate phase, geometric angles and empirical coherence; an arbitrary assigned phase is not measured quantum coherence |
| C_prime | Historical prime-progression/gap compatibility | Restricted score; repeated gaps are ambiguous; not calibrated physical probability |

An individual Q can have an intrinsic geometric score. A group of Q-states can have relational descriptors that require two or more members or a group reference. The owner's example of multiple neutrons emitted from a common atomic origin is recorded as a motivating question about possible correlation, not a claim of a proximity-driven physical mechanism. Likewise, apparent common directionality in a medium is a research question, not evidence that density necessarily creates coherence. Keep investigation at the level of abstract candidate curves, generic synthetic data, and established fundamental-physics observations. No particle-transport, moderation, reaction or material-design model is supplied.

For context-dependent evaluation, retain the v0.2 environmental hypothesis register and its distinction between geometry, phase, correlations, measurement uncertainty and physical state changes. Do not silently multiply or sum heterogeneous coherence scores. Do not turn missing evidence into zero correlation. No universal C_Q aggregator, environmental modulation law, or empirical calibration is defined.

## 6. Additional test criteria — proposed, not executed

The following supplement rather than replace Q02-01 through Q02-18. The algebraic identities in section 3 are conditional derivations; no independent numerical or empirical validation is reported here. Use abstract fixtures and declared tolerances.

| ID | Test | Proposed acceptance criterion |
|---|---|---|
| Q03-01 | Peak tangent geometry | For regular smooth interior normal-height maxima, confirm zero normal tangent component and recover B in the declared frame; classify boundary, flat, multiple and degenerate maxima explicitly. |
| Q03-02 | Notation and restricted inversion | Recover lambda=8L tan(B) only within the symmetric monotone-chord example; distinguish angular B from the auxiliary coefficient and preserve units. |
| Q03-03 | Entry-to-peak non-uniqueness | Construct distinct generic curves with identical entry/return tangents and A but different B; a proposed derivation must supply additional constraints rather than assume uniqueness. |
| Q03-04 | Fixed-B non-uniqueness | Use the vanishing-derivative perturbation to verify distinct shapes with the same endpoint and peak data, including B. Preserve all compatible candidates. |
| Q03-05 | Spatial torsion | Compare analytic peak torsion in the generic counterexample against independent numerical differentiation; retain explicit undefined cases and signed frame conventions. |
| Q03-06 | Maximum-Delta coherence | Require an explicit normalization, reference and dependence on A; distinguish equal-peak candidates by their angular and geometric descriptors when justified. Do not conflate excursion and statistical variance. |
| Q03-07 | Typed coherence | Preserve intrinsic, proximity, directional, environmental, phase and historical prime-gap meanings separately, with no unsupported score fusion or conversion. |
| Q03-08 | Inter-referential ambiguity | Use generic groups with coincident origins, varying separation, varying directional alignment and unknown phases; distinguish shared geometry from proven correlation. |
| Q03-09 | Context and identifiability | On generic synthetic cases, separate a context-dependent compatibility hypothesis from measurement error and geometric changes; preserve unknowns, use held-out checks and report negative findings. |
| Q03-10 | Admissibility and prime exclusion | Verify that restrictions retain admissible families and explicit residual uncertainty, distinguish failure of a candidate from failure of the referential, and compare any eventual prime-based scheme against matched non-prime baselines. |

## 7. Current research status

The proposed Q-Delta admissibility operator, derivation of B from Strange Entry, general eccentricity definition, Maximum-Delta-to-coherence function, typed coherence record and Critical Delta rule remain open research tasks. The geometric identities and counterexamples above establish limitations on possible inference, not physical predictions. The v0.1 negative prime-sampling result and all prior test statuses remain unchanged. No new numerical experiment, empirical measurement, or physical theory validation has been performed in this publication.

The next mathematical priority is to specify sufficient shape constraints and prime-range semantics to derive or bound B and the admissible curve family without assuming unique reconstruction. Then evaluate Maximum-Delta-based intrinsic coherence independently of inter-referential and context-dependent coherence. The v0.3 label, auxiliary symbols and test IDs are editorial conventions.
