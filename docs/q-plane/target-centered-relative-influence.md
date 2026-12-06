# Q-Plane — target-centred relative influence

Research continuation, 2026-12-06 Alaska. Owner clarification: consider the target itself as zero, and describe another object's passage and observed effects relative to it. [Cross-system influence](cross-system-influence-and-electrical-response.md) · [Originating traversal plane](origin-traversal-plane-correction.md) · [Moving reference frames](moving-reference-frames-and-quantum-observation.md).

Status: proposed target-centred Q representation, established relative-coordinate identities, and generic dimensionless numerical checks. Not a physical interaction law, radiological calculation, particle-transport model, or experimental validation.

## 1. Target as referential zero

For target position x_T and another object's position x_P at a corresponding event/time in a common frame, define r=x_P-x_T. The target is identically at the coordinate origin by construction; this does not imply it is stationary or unaffected in an external frame. Retain target identity, state and uncertainty. For r!=0, d=||r|| is separation and u=r/d is the relative line-of-sight direction from target to other object. In classical smooth kinematics, v_rel=v_P-v_T and d_dot=u dot v_rel; negative indicates decreasing separation, positive increasing separation. The minimal angular velocity of the line of sight is r cross v_rel / ||r||²; it differs from the rate of change of the velocity heading, spin, and a physical interaction. At coincident positions the line of sight is undefined. These are coordinate identities, not an assumed continuous quantum trajectory.

The actual originating traversal plane remains authoritative for signed spatial Delta. Translating the coordinate origin to the target does not silently relocate or rotate that plane. If an additional target-centred plane through the target with inherited normal is useful, label it separately; only when it coincides with the relevant originating plane may the target-relative normal coordinate be called the original Delta. A single direction or point alone does not determine a plane. Retain inherited plane and independent target-centred geometry.

## 2. Relative influence versus geometric proximity

Suppose an independently measured, spatial vector-valued target response Y_T is compared to an explicitly justified reference or counterfactual Y_ref in the same units and frame. Define response w=Y_T-Y_ref. Relative to u at a declared corresponding observation, decompose

    w_rad = w dot u
    w_lat = w - w_rad u
    ||w||² = w_rad² + ||w_lat||².

Positive w_rad indicates a response component directed toward the other object's location; negative indicates away; w_lat represents the transverse component. This is a projection of an observed vector response, not proof of the cause, a force law, or a rule for predicting a response from separation. A zero response has no heading. If the response is in another space (e.g. complex impedance), do not dot its components with a spatial direction: retain the measured response and its own coordinate meaning separately, linked through independently justified observation/response models. Proximity, directional alignment, response amplitude and causality are different quantities. The target may respond to more than one influence.

## 3. Quantum interpretation

For quantum systems, the target position need not be sharply known; use a specified joint relative-position measurement or a justified conditional probability measure with uncertainty. Relative position is a quantum observable, not permission to assign exact simultaneous classical paths and responses to both objects. Joint outcome distributions, correlations and conditional target responses can be investigated only for specified measurement models and independently available data. An observation of a passing system does not uniquely identify the target response; correlations alone do not establish causal influence. The previous Q prime ranges may organize relative directional and separation uncertainty after their scale and measure are declared, but do not supply an interaction strength. No new physical predictions are made here.

## 4. Executed mathematical checks

1000 abstract dimensionless relative-vector fixtures; 7000 repeated assertions passed. Tested common translation/rotation of the target and second point, heading covariance, radial and transverse response decomposition, and finite differences of generic smooth range/direction functions. Not physical particle simulations. Seed 0x51544152. Largest discrepancies: {"target-relative separation invariant":2.220446049250313e-15,"target-relative heading covariance":8.899114524108741e-16,"response radial projection invariant":1.0685896612017132e-15,"response lateral orthogonality":6.730727086790012e-16,"response decomposition magnitude":1.1171619185290638e-15,"relative range rate finite difference":1.8349555208629909e-10,"line of sight direction derivative":7.475313887807327e-10}. The explicit response vectors are unrelated synthetic inputs; no interaction response has been inferred or calibrated.

```js
function exercise(){
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0),add=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i]),mul=(a,k)=>a.map(v=>v*k),norm=a=>Math.hypot(...a),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 let seed=0x51544152;function rand(){seed=(seed+0x6D2B79F5)>>>0;let t=seed;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}
 const vec=()=>Array.from({length:3},()=>2*rand()-1),unit=a=>mul(a,1/norm(a));
 const rot=(v,n,t)=>add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(v,n)*(1-Math.cos(t))));
 const counts={},errors={};function check(k,e,tol=1e-11){if(!Number.isFinite(e)||e>tol)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 for(let i=0;i<1000;i++){
  const target=vec(),r=mul(unit(vec()),.5+2*rand()),other=add(target,r),v=vec(),response=vec(),n=unit(vec()),theta=2*Math.PI*rand(),d=vec(),R=a=>rot(a,n,theta),rr=sub(add(R(other),d),add(R(target),d)),u=unit(r),uu=unit(rr),p=dot(response,u),perp=sub(response,mul(u,p)),w=mul(cross(r,v),1/dot(r,r)),h=1e-5;
  check("target-relative separation invariant",Math.abs(norm(rr)-norm(r)));
  check("target-relative heading covariance",norm(sub(uu,R(u))));
  check("response radial projection invariant",Math.abs(dot(R(response),uu)-p));
  check("response lateral orthogonality",Math.abs(dot(perp,u)));
  check("response decomposition magnitude",Math.abs(dot(response,response)-p*p-dot(perp,perp)));
  check("relative range rate finite difference",Math.abs((norm(add(r,mul(v,h)))-norm(sub(r,mul(v,h))))/(2*h)-dot(u,v)),2e-8);
  check("line of sight direction derivative",norm(sub(mul(sub(unit(add(r,mul(v,h))),unit(sub(r,mul(v,h)))),1/(2*h)),cross(w,u))),2e-8);
 }
 return {fixtures:1000,seed:"0x51544152",total:Object.values(counts).reduce((s,v)=>s+v,0),counts,errors};
}
console.log(JSON.stringify(exercise(),null,2));
```

Next research question: which independent, observable target response variables and uncertainties would make a relative influence relationship identifiable? Establish this for abstract vector data and ordinary non-radiological measured systems before claiming a physical interpretation. No source handling, radiation experiment, apparatus or material design. Standalone runtime and website deployment unverified.

## 5. Owner insight — target-relative prime falloff ranges

The target-centred origin gives the previously proposed prime-regulated falloff ranges a concrete representational purpose: nested ranges relative to the recipient of an observed response, rather than ranges with respect to an unspecified origin. This is an owner-identified research direction, not a confirmation that physical effects follow prime-number laws.

Retain three different objects: (1) the declared radial or directional range boundaries and their units/scale; (2) the conditional probability measure of a specified relative-position observation, including uncertainty and azimuth; (3) an independently observed response and its own units, direction or other outcome coordinates. Do not conflate the nested tail probability with the probability mass of one shell, the magnitude of a response, or a causal interaction strength. A tail is monotone because its events are nested; a response need not be monotone, and geometry alone cannot determine it. Unequal-width shells need not have monotonically decreasing masses. Preserve the originating traversal plane and distinguish the target-centred separation from the original normal Delta.

This creates a general research question about target-anchored influence representations: can one preserve and compare independently observed response information across declared relative ranges without discarding direction, provenance or uncertainty? Any claim that primes improve the representation must be evaluated against matched nonprime alternatives. The observation bookkeeping is distinct from a physical interaction model. No radiological response calculation, particle prediction, new physical experiment or numerical validation is added by this clarification.

## 6. Owner insight — self-referential passage versus strike

The owner proposes a geometric role for the self-referential Delta excursion: a nonzero excursion can represent passage around a target-centred origin rather than a relation intersecting the target. As the excursion collapses toward zero, a same-axis relationship may degenerate into a geometric intersection instead of a passage. Preserve this as a research hypothesis and distinguish the limiting family from actual intersection at a particular progression.

Original signed Delta is measured relative to the inherited originating traversal plane. A zero Delta is a plane membership condition, not necessarily target coincidence; the in-plane coordinates and the target's actual location matter too. For the abstract point-target case, coincidence means equality of the two positions, while passage means the represented relation does not intersect that point. If information is incomplete, preserve the unresolved classification. Closure of a relation's attachment identity is not by itself coincidence with the target. Do not replace the originating plane with an arbitrarily selected target-centred plane.

Use the proposed term "strike candidate" for abstract geometric coincidence only. This is not a physical collision criterion, probability of interaction, or causal response law. Quantum observations do not generally establish exact continuous paths; interactions can occur without geometric coincidence, and geometric proximity alone does not establish a measured interaction. Actual response events require independent observation and a justified measurement model. Maximum Delta, target-relative separation, prime probability ranges, and an observed interaction remain distinct. No physical strike prediction, radiological calculation, material model, or experiment is added by this conceptual clarification.

## 7. Owner hypothesis — angular dependence of electrical response

The owner proposes investigating whether the angular relationship of an incident influence to a receiving referential is associated with a useful electrical response. Distinguish incident direction relative to a surface's normal, change of direction associated with an interaction, and direction of a response in its own measured coordinate space. These are not interchangeable angles. A measured current or impedance change is not itself evidence of usable electrical energy conversion. Multiple receiving systems can alter each other's conditions; their responses cannot be assumed to add independently.

The Q representation may organize independently established angle and response observations, with their uncertainty, frame, and provenance. It does not currently identify an optimal angle, predict a radiological interaction, or justify a physical collection arrangement. The proposed physical application remains unvalidated. No radiological apparatus geometry, operating parameters, material selection, collection optimization or experiment is specified. A non-ionizing optical or abstract synthetic example is a possible separate test of the general mathematical representation, not validation of the radiological hypothesis.

Background: [Semiconductor materials and radiation detection](https://journals.iucr.org/s/issues/2006/02/00/gf0007/) discusses the distinction between energy deposition and electrical charge collection in established detector physics.
