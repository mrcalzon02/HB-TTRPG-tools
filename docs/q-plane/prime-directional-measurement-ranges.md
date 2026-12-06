# Q-Plane — prime-regulated directional measurement ranges

Owner clarification, Alaska research session 2026-12-05/06. Continues [curvature-constrained interpolation](curvature-constrained-delta-interpolation.md) and [v0.2 probability exclusion](research-continuation-v0.2.md). Status: mathematical design requirement and illustrative probability bookkeeping; no validated prime-specific probability law.

The owner intends prime progression to participate in the directional measurement itself, not merely serve as a post-processing index of reconstructed curves. An observed or inferred direction is represented together with prime-regulated ranges of possible angular relationships. This applies to the full spherical Strange Entry and return domains, and remains anchored to the original Q traversal frame and attachment identities.

For a declared unit reference direction u0 in that frame, one candidate unsigned discrepancy coordinate is theta(u)=acos(clamp(u0 dot u)), in [0,pi]. Preserve spherical orientation, signed branch/polarity, and attachment provenance separately; theta alone is not a full direction or signed Q measurement. Define a prime progression p_n and a proposed mapping to ordered angular boundaries b_n (include zero and a residual domain to pi, with no overlaps or gaps under the declared endpoint convention). The mapping is not established: prime-valued angles, prime gaps, cumulative distance and fractional/reciprocal progressions are not interchangeable. In particular, actual attachment angles need not increase monotonically with prime index; nesting requires a justified range coordinate and order. A scalar scattering separation constrains a directional cone, not a unique direction.

Let mu_D be a normalized conditional directional measure on the sphere for the available evidence D. The cumulative prime range probability is F_n=mu_D(theta<=b_n); the exclusion tail is T_n=1-F_n; each shell probability is F_n-F_(n-1), with the chosen boundary convention. The tails cannot increase for nested ranges, whereas unequal-width shells need not have decreasing mass. The prime progression defines the candidate measurement range structure; a prior, likelihood or independently justified measure is still required to assign probabilities. If evidence is represented by an admissible region, intersect ranges with it, preserve partially excluded ranges and unknowns, and condition only if remaining mass is positive. Geometry alone does not imply a likelihood or a unique physical trajectory.

## Illustrative calculation, not an adopted prime-angle scale

For an abstract local direction example only, take b_n in degrees equal to 2,3,5,7,11,13,... within the domain. A hard admissible angular interval [6,10] degrees intersects two prime bands: (5,7] and (7,11], retaining [6,7] and (7,10] respectively. If the conditional measure is uniform per solid angle over this annulus and azimuth, its angular mass is proportional to cos(lo)-cos(hi), not angular width. The two retained probabilities are 20.338839% and 79.661161%. The formula follows from spherical area; the uniform-solid-angle assumption is illustrative and is not a physical measurement model. The arithmetic was evaluated in-session.

## Integration and test criteria

- Store prime progression, range mapping, reference direction and inherited traversal plane with the directional observation and uncertainty.
- Derive conditional range mass from an explicitly defined directional measure. Test normalization, nonnegative masses, tail monotonicity, endpoint conventions, full-sphere coverage, azimuth seam and pole degeneracy.
- Test partial-band restriction and multi-observation consistency; do not remove a complete band merely because a portion lies outside a constraint. Allow evidence to shift probability outward as warranted.
- Combine independently justified directional ranges with the abstract geometric coherence/curvature admissibility constraints; preserve joint candidate uncertainty and do not double-count the same observations.
- Compare prime-regulated measurements with equal-budget uniform angular, equal-solid-angle, shuffled-gap and adaptive alternatives on generic synthetic data. Use held-out proper scoring and interval coverage; do not assume prime-specific improvement.
- Preserve B, Strange Entry, return direction, eccentricity and signed Delta relative to the actual originating traversal plane.

No new general numerical benchmark or physical experiment was performed. The illustrative mapping and probability measure are editorial trial conventions; the owner's prime-regulated directional measurement requirement is the substantive clarification.

## Subsequent research: geometric prime-angle projection

See [prime-to-angle mapping by spherical stereographic projection](prime-angle-stereographic-projection.md) for a candidate normalized prime radial coordinate, reciprocal angular complement, exact isotropic exclusion tails, and executed spherical probability comparisons. The benchmark does not establish a prime-specific advantage. The chart is not the originating traversal plane, and neither the mapping nor the probability law is adopted as a universal physical law.
