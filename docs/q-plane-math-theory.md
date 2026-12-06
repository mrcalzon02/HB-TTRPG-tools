# Q-Plane Math Theory
## Q-Range Vector Mathematics — foundational research record v0.1
Date: 2026-12-05 (Alaska). Origin: collaborative discussion and radial sketch by the project owner. Status: speculative mathematical construction; not an established new branch of mathematics or a validated physical theory.

## 1. Foundational requirements
The Q-plane is a radial reference structure centered on X, with four signed branches: positive/negative tangential (VT+, VT−) and positive/negative receding (VR+, VR−). A Q-unit is primarily the directed angular connection from a source prime attachment to a terminal prime attachment, normally between opposite polarities and distinct vector families. Source identity matters as much as endpoint identity; vectors are bound to attachments, not freely translated. Magnitude is secondary. Direct same-family self-reference within one progression is prohibited, not zero; it requires a parasitic Delta extension. Branch polarity, reciprocal range, and Delta polarity are independent.
 
Each branch can have its own prime-variable progression P_b. Distinguish prime-valued radii r_n=p_n, prime-valued increments r_n=sum(p_i), and optional prime-power radii r=p^d with real degree d. These are alternative progression modes, not interchangeable. Inverse branches r=1/p or p^(-d) approach zero without changing polarity; extreme long/short ratios and fractional degrees are allowed. Distinguish numerical, structural and relational equality. For instance 2^3=3^(log_3 8)=8 but the prime bases differ. Structural identity preserves branch, progression, index, source, endpoint and frame.

## 2. Directed angular unit and arithmetic
A candidate embedding uses attachment positions x_b(n)=X+r_b(n)u_b(n) with unit directions u_b. Store Q=(P,S,E,theta,frame), where theta=atan2((E−S)_y,(E−S)_x) relative to a declared source reference direction. Degrees are the primary display unit; computations use radians. The central angle at X is a separate observable, not the primary source-relative angle. Collinear opposing branches give constant direction regardless of prime and thus cannot alone realize variable angular degrees; branch orientation or local reference geometry must be chosen accordingly. Coincident attachments have undefined direction.
 
Direct addition/subtraction of Q-planes requires matching prime progression and compatible reference frames. The actual arithmetic operator, source selection, angle wrapping and closure remain open; summing angle values alone does not guarantee an admissible attachment. Conflicting progressions are tangentially allowed through fractional reconciliation: for r_i <= r <= r_(i+1), map to index i+(r−r_i)/(r_(i+1)−r_i). Example: prime 7 in progression [2,5,11,17,...] is index 2+1/3 (one-based). Fractions represent attachment relationships, not fractional primes. Interpolation is a proposed convention; preserve source progression and conversion provenance. Investigate angular degree variation, inverse branches, nontransitivity, mediation, singularities, extreme ratios, addition/subtraction closure and Q-topology.

## 3. Parasitic Delta dimension
Delta permits same-family self-referential links outside the ordinary plane. A single measured referential is one non-crossing sine arc, either above or below the plane, returning to the plane only at its two attachments. Standard planar measurements do not depend on Delta frequency or other dormant sinusoidal variables. Delta is a curve, not merely a height. Record maximum displacement, arc length, curvature, departure/arrival directions, eccentricity and (in space) torsion. Equal arc lengths or planar angles need not imply structural equivalence. At zero amplitude a self-reference is again prohibited, even though the limit exists geometrically.
 
An initial parabola z=4sA t(1−t) was considered. A sine with endpoint-preserving eccentricity is preferred:
 
z(t)=s A sin(pi [t+e t(1−t)]), 0<=t<=1, A>0, s in {−1,+1}, |e|<1.
 
Here t is normalized progression, A is amplitude, e is directional eccentricity (not conic eccentricity). An alternative explored earlier is sin(pi t^(2^e)); it has potentially singular endpoint slopes and is not the baseline. The chosen phase map is strictly increasing, so the arc has one extremum and no interior plane crossings. Its peak is t*=1/(1+e+sqrt(1+e²)) for e≠0, equivalently (1+e−sqrt(1+e²))/(2e), obtained by rationalization. At e=0, t*=1/2. Arc length for a planar chord of length L>0 is integral_0^1 sqrt(L²+z'(t)²) dt. Curvature is |r' cross r''|/|r'|³ for a regular spatial curve. Frequency, phase, sine/cosine/tangent analogues may exist, but only one half-wave is measured per referential. Repeated oscillation belongs to transmission.

## 4. Prime-regulated normalization and transmission
Let g_S and g_E be positive local forward gaps of the source and return progressions. For standard primes, gaps at 7,23,29,31,89,113 are 4,6,2,6,8,14. Inverse or fractional progressions require separately defined positive local scales. Candidate prime-induced eccentricity e=(g_S−g_E)/(g_S+g_E). Earlier amplitude proposal A=a(g_S+g_E)/2; the normalized version is A/L=nu(g_S+g_E)/2, nu>0 an abstract coefficient with units determined by the chosen geometry. No force is assigned.
 
With longitudinal coordinate x=Lt, differentiation gives departure slope m_S=s pi(A/L)(1+e)=s pi nu g_S and arrival m_E=−s pi(A/L)(1−e)=−s pi nu g_E. These are derived identities under this model.
 
An unaffected transmitted wave alternates Delta polarity at each boundary. Each arc is individually non-crossing. For equal A,L, a smooth junction requires e_next=−e, equivalently z_next(t)=−z(1−t); this reversed profile is the preferred baseline. Retained profile is mathematically possible if (A_next/L_next)(1+e_next)=(A/L)(1−e); for retained e, multiply A/L by (1−e)/(1+e). Thus a change in amplitude or longitudinal interval can compensate. These are C1 slope conditions, not proof of a physical propagation law. For shared local gap and unchanged nu, consecutive opposite-sign arcs have matching scalar slopes even with varying amplitudes, lengths and eccentricities. In space the full tangent direction must also match.
 
Example: attachments 7→23→29→31→113, gaps 4,6,2,6,14; successive (e,A/L) are (−0.2,5nu),(0.5,4nu),(−0.5,4nu),(−0.4,10nu). Investigate affected transmission, attenuation/amplification, phase change, refraction, reflection, resonance and interference. No physical conservation law is assumed.

## 5. Strange Entry: full spherical directional domain
An incoming vector may have any direction on S². At each attachment define an oriented local frame and azimuth alpha in [0,360), elevation beta in [−90,90]. Unit travel direction u=(cos(beta)cos(alpha),cos(beta)sin(alpha),sin(beta)). The position from which it arrives is opposite its travel direction. At either pole azimuth is degenerate. Store receiving progression, attachment, frame, u, and optional abstract magnitude mu. Entry and return directions are independent; local origins and orientations may change following interactions (referential succession).
 
If the incoming planar projection aligns with the chord and the entry is nonvertical, scalar smooth entry requires tan(beta)=s pi nu g_S. Otherwise the scalar relation is insufficient; use full 3D tangent compatibility. Pure Delta entry at ±90 degrees has no finite slope and needs a separate parameterization. Potential incompatible-entry operations: fractionalization, refraction, reflection, normalization, curvature accommodation, or undefined singularity. Do not assume any particular response law.
 
A simple spatial extension is r(t)=S+t(E−S)+A sin(pi[t+e t(1−t)]) w with unit displacement orientation w in R³. Unlike the original scalar sign, displacement has a full vector orientation. This fixed-w curve is planar in the span of chord and w and cannot exhibit nonzero torsion. Require w_z nonzero for a non-crossing Delta arc, or use a variable orientation with normal component of fixed sign throughout its interior. The actual entry tangent is r'(0), not w. Arbitrary exact entry and return tangents (including vertical/backward directions) need a more general curve model; a smooth non-crossing arc can only depart into its chosen half-space. Preserve azimuth/elevation, amplitude, eccentricity, curvature and torsion separately.

## 6. Vector Coherence Attraction (QCA)
The key idea: compare the strange entry direction, full Delta curve and first return attachment to the receiving prime progression. Rate both entry and return, and retain prime distortion separately from directional alignment. For the scalar aligned nonvertical model only, infer effective return gap g*=2A/(nu L)−|tan(beta)|/(pi nu). Derivation: eliminate e between the normalized arrival and departure slopes. Validity requires positive g*, A,L,nu and |e|<1. An invalid candidate is undefined, not automatically zero coherence.
 
For positive g*,g_E, candidate prime coherence C_P=1−|g*−g_E|/(g*+g_E). It lies in (0,1], equals one at matching gaps, and approaches zero for extreme ratios. Gaps alone cannot distinguish different primes with equal gaps, so preserve location and progression identity. For full 3D unit tangent u_E and receiving direction u_P, angular discrepancy Omega=acos(clamp(u_E dot u_P,−1,1)); candidate spherical directional coherence C_Omega=(1+cos(Omega))/2. A planar predecessor used the same cosine mapping for azimuth deviation only; replace it with the full spatial comparison. Combine provisionally as C_Q=C_P C_Omega. Coherence recovery R_Q=C_return−C_entry. A positive value signifies greater compatibility, not a proven force or dynamical attraction. A spatial field can be formed by explicit interpolation of attachment scores; gradients require differentiable interpolation.
 
Worked scalar example: beta=−70 degrees, A/L=0.8, nu=0.1 gives g*≈7.254. Candidate return primes 29,7,23,89,113 have gaps 2,4,6,8,14, so prime 89 has greatest gap-only coherence among those candidates. This is conditional on the candidate set, not a spatial prediction.

## 7. Q-probability fields
Treat primes as a deterministic irregular reference lattice for possible outcomes, not randomly generated physical locations. Given a finite admissible candidate set and nonnegative coherence scores C_i, define weights w_i=C_i^kappa, kappa>0, and P_Q(i)=w_i/sum_j(w_j) when the sum is positive. These form a valid discrete probability distribution by construction. Zero total weight requires an explicit undefined/no-match policy; infinite sets require convergence. Candidate priors or spatial measures may be added explicitly, not silently. Coherence weights are not empirical probabilities until calibrated. Example exploration used effective return gap 7.4 and selectivity 2. Quantum phase phi and geometric angle theta are distinct; interference requires a separately defined amplitude/phase composition rule, not ordinary probability addition.
 
Related established mathematics includes the prime number theorem (asymptotic density near n is 1/log n), Cramér's heuristic random model of primes, random matrix statistics of Riemann zeta zeros, and Berry–Keating quantum-chaos research. These are analogies and research leads, not proof that prime intervals govern particle motion. Suggested background: Cramér, On the order of magnitude of the difference between consecutive prime numbers (1936); Berry and Keating, The Riemann zeros and eigenvalue asymptotics (1999).

## 8. Candidate applications and scientific boundary
The discussion considered irregular directional tracking, signal/wave analysis, and neutron wave behavior as possible motivations. Neutrons display diffraction/interference and quantum probability amplitudes; classical transport represents straight free-flight segments between scattering events. A Q-Delta arc is an abstract relational representation, not evidence of a literal sinusoidal neutron trajectory. Distinguish actual spatial coordinates, reference frames and quantum state. No nuclear-reaction simulation, empirical particle model, force law, or equivalence to the Born rule has been established. The current project is generic mathematical research with no physical application assigned.

## 9. Verification and development agenda
1. Formalize branch embeddings, angular references and signed arithmetic; test closure, identity, inverse and fractional reconciliation.
2. Verify arc endpoints, one interior extremum, non-crossing, source reversal, exact derivatives, reciprocal C1 continuity, length, curvature and extreme ratios.
3. Construct a general 3D boundary-value arc model supporting admissible spherical entry and return directions; handle polar degeneracy, backward entry, torsion and frame covariance.
4. Separate gap coherence from position, direction and uncertainty; test repeated-gap ambiguity and undefined cases.
5. Compare prime-lattice representations against uniform and matched irregular non-prime baselines using synthetic directional data. Test probability normalization, calibration and out-of-sample error; avoid selecting favorable examples alone.
6. Develop interactive radial, spatial Delta, reciprocal transmission and probability-field visualizers. Preserve formulas, input parameters, provenance and reproducible test fixtures.
 
The above records the owner's design requirements and provisional equations developed in discussion. It is not a proof of mathematical novelty. The precise arithmetic operators, progression selection, generalized spherical curve and probability interpretation remain research questions.

## 10. Validation and visual archive
See [executed validation](q-plane/validation.md), [raw results](q-plane/results.json), and [diagram atlas](q-plane/diagram-atlas.md). The numerical baseline does not prove novelty or empirical physics.

## 11. Research continuation v0.2

See [latest assumptions, spatial Q-transit theory and proposed test criteria](q-plane/research-continuation-v0.2.md) and [deferred environmental-coherence hypotheses](q-plane/environmental-coherence-hypotheses.md). Full spherical Strange Entry and general three-dimensional transit are now explicit research requirements; the v0.1 scalar sine is a restricted baseline. New criteria are pending, not executed. Historical formulas, diagrams and results above remain unchanged.

## 12. Research continuation v0.3

See [Maximum Delta, peak heading B, Q-Delta admissibility and typed coherence](q-plane/research-continuation-v0.3.md). This continuation records the owner's refinements, exact conditional geometric identities and ten additional proposed tests. No new numerical or physical validation is reported.

## 13. Prime-regulated directional probability ranges

**Owner's research conclusion:** prime progression is part of the directional measurement structure itself, not merely an index for reconstructed Delta curves. Preserve the full spherical Strange Entry and return directions, originating traversal plane, attachment identity, prime progression, signed polarity, and directional uncertainty.

For a candidate angular discrepancy coordinate θ and ordered prime-regulated boundaries bₙ, let μ_D be a normalized directional probability measure conditional on evidence D. The cumulative range probability is Fₙ = μ_D(θ ≤ bₙ), the remaining exclusion tail is 1 − Fₙ, and a disjoint interval carries mass Fₙ − Fₙ₋₁. Retain partial intervals and residual probability; nested exclusion tails are monotone, but individual prime intervals need not have decreasing probability mass.

The [prime-regulated directional measurement theory and test criteria](q-plane/prime-directional-measurement-ranges.md) record the full conclusion, including the illustrative 6°–10° restriction and its 20.338839% / 79.661161% solid-angle probability split. That example assumes prime-valued degree boundaries and a uniform solid-angle conditional measure; neither assumption is an established universal Q-plane law.

Related derivations: [originating traversal plane correction](q-plane/origin-traversal-plane-correction.md), [inverse coherence geometric bound](q-plane/inverse-coherence-geometric-bound.md), [coherence admissibility envelope](q-plane/origin-coherence-admissibility-envelope.md), and [curvature-constrained Delta interpolation](q-plane/curvature-constrained-delta-interpolation.md).

The prime-to-angle mapping and probability law remain open research problems. This clarification establishes the design requirement, not experimental confirmation of prime-dependent physical behavior.

## 14. Quantum observation and joint-range observability

The Q-system now distinguishes the quantum state, the specified measurement, its prime-regulated outcome representation, and the admissible geometric Delta relationships. A prime partition can group outcomes of an explicitly defined measurement; it does not generate quantum probabilities independently of the measurement model. Preserve phase information, joint magnitude/direction/azimuth, zero-magnitude outcomes, the inherited traversal plane, reference-frame transformations, and observation provenance.

The [quantum measurement and joint-range observability record](q-plane/quantum-measurement-and-joint-range-observability.md) derives sharp event-probability bounds from known finite support and retained cell masses, tests two-state phase observability, and measures the information lost through coarse-graining. In 600 abstract 1,024-outcome fixtures, the mean positive-normal probability interval width decreased from 99.49% for prime radial ranges alone to 15.05% for the joint magnitude/direction representation. The storage budgets differ across these representation levels. Matched nonprime partitions performed better on some targets, so no general prime-specific advantage is established. A total of 85,805 repeated mathematical assertions passed. [Reproduction script](../scripts/q-plane-quantum-measurement-observability.mjs).

Related continuations: [stereographic prime mapping](q-plane/prime-angle-stereographic-projection.md), [signed spherical ranges and SLERP](q-plane/joint-directional-coherence-and-slerp.md), [directional probability convergence](q-plane/directional-probability-convergence.md), [population coherence and information exclusion](q-plane/population-coherence-and-information-exclusion.md), and [moving reference frames and quantum observation](q-plane/moving-reference-frames-and-quantum-observation.md).

These are mathematical research results under declared assumptions, not empirical quantum trajectory measurements, a new physical law, or validation of the proposed Q-plane model. The next objective is measurement-aware, joint uncertainty and admissibility evaluation with explicit identification limits.

## 15. Referential consistency and joint probability transport

The observation layer now includes a proposed minimum unexplained probability discrepancy, D_Q. For a fixed known transformation, finite support and retained source range masses, define all permitted transfers from source cells to destination cells. The minimum total variation distance from their feasible target distributions to the observed target distribution equals one minus the maximum matched probability mass in a flow network. A minimum-cut witness identifies a jointly incompatible subset of destination ranges, even when all individual range checks pass.

See [referential consistency and joint probability transport](q-plane/referential-consistency-and-joint-transport.md) and the [reproduction script](../scripts/q-plane-referential-consistency.mjs). Executed 33,403 repeated mathematical assertions, including 700 randomized small graph fixtures and 400 abstract finite-support probability scenarios. Joint magnitude/direction data detected all deliberately introduced alternatives at the illustrative 1% discrepancy threshold; coarse radial-only data missed most. Equal-solid-angle partitions had stronger mean discrepancy discrimination than prime partitions in these selected tests. All unchanged fields were compatible within numerical tolerance.

An uncertain shared frame must be treated consistently across all transfers; independently combining possible edges from different frames can hide incompatibility. The research record derives deterministic total variation error bounds and distinguishes compatibility, unexplained discrepancy and physical state change. These are not a calibrated succession criterion, physical Critical Delta law, or proof of a prime-specific advantage. Preserve the originating traversal plane, phase, measurement definitions, support and provenance.

## 16. Cross-domain mathematical application register

Q-Plane mathematics is not restricted to neutron observation or sinusoidal relationships. The [cross-domain research agenda](q-plane/cross-domain-mathematical-research-agenda.md) and [20-track application register and seven executed synthetic experiments](q-plane/cross-domain-application-experiments.md) define optional generalizations to abstract state spaces, with declared metrics, reference structures, uncertainty, provenance and domain-specific assumptions. Preserve the original signed spatial Delta and attachment geometry.

The first experimental pass covers geometric reconstruction, waveform recognition, fixed-reference system diagnostics, network constraints, oriented history, contextual AI retrieval and downstream probability-query compression. It passed 40,000 repeated assertions and reports separate classification/error metrics. Three waveform descriptors matched full-template classification on the selected five noisy shape families; reference-subspace deviation detected the selected off-reference shift in 68.9% of synthetic cases. Context-conditioned retrieval matched its identical conventional cosine control. Prime partitions and task-adaptive partitions were not consistently superior. All results are scoped to synthetic fixtures; there is no external application validation, new physical law or established prime-specific advantage. [Reproduction script](../scripts/q-plane-cross-domain-applications.mjs).

## 17. Referential path memory, spherical holonomy and prime reciprocity

The [referential holonomy research record](q-plane/referential-holonomy-and-prime-reciprocity.md) explores an optional path-sensitive Q orientation operator using standard parallel transport on the unit direction sphere. Identical endpoint directions need not imply identical transported orientations. This does not replace the inherited traversal plane, peak heading B, or physical frame transformations.

With the previously proposed prime chart r_i=(p_i/p0)^d, two finite radial coordinates define q=r1*r2. For a nondegenerate short-geodesic triangle with relative azimuth phi, H=2 atan2(q sin(phi),1+q cos(phi)) modulo 2*pi. Inverting both radii gives H(q,phi)+H(1/q,phi)=2 phi modulo 2*pi; for q<1 the sharp absolute principal-angle bound is 2 asin(q). An independently supplied H and phi can constrain the radial product when the inverse is well-defined. These identities also hold for nonprime radii; the chart and transport rule remain provisional. No prime-specific physical advantage is claimed.

Executed 36,099 mathematical assertions across 3,000 randomized triangles, 3,456 prime-chart cases and explicit domain checks. See the [reproduction script](../scripts/q-plane-referential-holonomy.mjs). A geometric loop holonomy must not be mistaken for inconsistency of exact passive frame transformations or a quantum phase. No physical validation or external application is established.

