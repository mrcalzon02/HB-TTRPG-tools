# Q-Plane — cross-system influence and electrical response

Research continuation, 2026-12-06 Alaska. Owner question: can anchored Q-vectors characterize the degree, direction and persistence of influence between interacting systems, including electrical responses associated with radiological events? [Cross-domain experiments](cross-domain-application-experiments.md) · [Typed coherence](research-continuation-v0.3.md) · [Quantum measurement and observability](quantum-measurement-and-joint-range-observability.md).

Status: proposed general response descriptor using established local linear sensitivity mathematics, illustrative impedance bookkeeping, and executed dimensionless synthetic checks. No physical interaction law is derived from prime numbers; no radiological experiment, detector design, material model, source or power-system design, or empirical calibration is supplied.

## 1. Physical motivation and distinctions

Ionizing radiation may produce mobile charge carriers and electrical signals; material interactions may also produce transient conductivity changes or lasting electrical-property changes. The radiovoltaic effect is a distinct established energy-conversion phenomenon. The original particle direction, motion of generated charges, direction of an induced signal, and a change in material conductivity are not interchangeable. A signal need not imply permanent impedance change. Electrical neutrality does not preclude indirect charge-generating interactions. An electrical signal by itself does not uniquely identify the incident particle's momentum, trajectory or interaction strength.

References for physical background:
- [Semiconductor materials and radiation detection](https://journals.iucr.org/s/issues/2006/02/00/gf0007/) (2006).
- [IEC 60544-1:2013, public excerpt on temporary electrical-property effects](https://standards.theiteh.com/catalog/standards/iec/5aaac6a9-8bff-4308-92bb-515ef5afd448/iec-60544-1-2013).
- [Research Progress on Radiation Volt-Effect Isotope Cells](https://onlinelibrary.wiley.com/doi/full/10.1002/cnl2.70039).

These establish the general physical context, not validation of Q-Plane.

## 2. Proposed Q-influence operator

Let A and B denote typed systems with declared input and response coordinates, reference states, units/metrics and observation provenance. Near a specified operating state, an independently justified differentiable response model f gives

    delta x_B = J_BA delta x_A + residual + higher-order terms,
    J_BA = derivative of f with respect to x_A.

The matrix is a conventional local response Jacobian; the Q extension is to retain the source and destination identities, inherited frame, progression and probability ranges alongside the response and uncertainty. Unknown J is not obtained from the Q geometry alone. Temporal dependence may require a response kernel or history-aware model instead of an instantaneous matrix. A correlation or apparent temporal association does not by itself identify causality.

Using declared metrics or consistently standardized coordinates, for a unit input direction u define G_BA(u)=||J_BA u|| and d_BA(u)=J_BA u/G_BA(u) when the gain is nonzero. G measures response strength per unit input; d is a direction in the response space, not necessarily physical spatial direction. Zero response has undefined heading. For commensurate Euclidean coordinate spaces the singular values give maximum and minimum gains (including zero directions if the map is rank deficient). A nontrivial nullspace makes the inverse nonunique. Neither reciprocity J_AB=J_BA nor linearity for large changes follows.

If independent additive error is assumed and covariance exists, Cov(delta x_B)=J_BA Cov(delta x_A) J_BA^T + Cov(error). Correlated errors require cross terms. An input/output coordinate change must transform the map and vectors consistently. For proper orthogonal coordinate transformations R_A,R_B, J'_BA=R_B J_BA R_A^T, so J'_BA(R_A u)=R_B J_BA u and the norm is invariant. The original Q traversal plane remains its inherited spatial reference, not the abstract response-coordinate plane.

## 3. Electrical measurement representation

For a specified small-signal electrical measurement at frequency omega and controlled conditions, use complex impedance Z(omega)=R(omega)+i X(omega), where R is resistance (real component) and X reactance (imaginary component). Define delta Z=Z_observed-Z_reference, and retain frequency, baseline and uncertainty. In the complex impedance plane its magnitude is sqrt((delta R)^2+(delta X)^2) in ohms and its orientation is atan2(delta X,delta R) when nonzero. This orientation is the direction of electrical-property change, not the direction of an incoming particle or the phase of Z itself.

Illustrative arithmetic only: Z_reference=100+i20 ohm and Z_observed=96+i23 ohm give delta Z=-4+i3 ohm, magnitude 5 ohm and orientation about 143.13 degrees in the impedance-response plane. No causal attribution follows from these readings. An electrical pulse can separately be summarized by the integral of its baseline-subtracted current over a declared time interval (units of charge), peak, duration and recovery. Net pulse charge is not energy and is not necessarily net charge generated by radiation. A transient impedance estimate requires an appropriate time-varying measurement model rather than assuming stationary Z.

A generalized Delta relative to a fixed electrical baseline may describe the magnitude and history of response, including maximum excursion, integrated absolute deviation, return time, and persistent residual. These are optional abstract-state descriptors, not physical normal displacement or the established spatial peak B. Keep directional input, electrical response and persistence distinct. A momentum change may be independently described by a vector difference in a common calibrated frame; neither that change nor a causal interaction strength is generally recoverable from a single electrical response.

## 4. Executed generic identifiability example

Dimensionless abstract map J=[[1,0,1],[0,2,0]], not a model of radiation, a detector, a material, or a real circuit. J J^T=diag(2,4). Nonzero singular values 2 and sqrt(2); the null direction is (1,0,-1)/sqrt(2). Unit inputs (1,0,0) and (0,0,1) yield identical outputs (1,0). This proves that equal responses can conceal distinct input directions. An independent constraint distinguishing the nullspace component is needed for unique reconstruction. This is a general mathematical inverse-problem example.

Executed 1000 seeded generic unit directions, response gains, nullspace shifts and independent planar coordinate rotations of input/output coordinates. 5003 repeated assertions passed; maximum gain is exactly 2 and the null direction has gain zero by algebra. Random sampled gain range 0.057105092259191824 to 1.9999846123859328; sampled extrema are not proofs. Maximum discrepancies: {"null direction":0,"identical responses from distinct directions":0,"maximum gain attained":0,"unit input":2.220446049250313e-16,"gain bound":0,"nullspace ambiguity":3.3306690738754696e-16,"independent coordinate rotation covariance":6.684427777288334e-16,"response magnitude invariant":6.661338147750939e-16}. These checks verify the stated linear algebra, not a physical interaction.

## 5. Research questions and test criteria

- Define independent input, response, metric, causality and temporal observation conventions before applying an influence descriptor.
- Compare response strength, heading, uncertainty and persistence across generic synthetic or appropriately sourced published measurement data; keep electrical-coordinate angle distinct from spatial direction and quantum phase.
- Test rank deficiency, near-zero responses, correlated inputs, ambiguous cause, nonlinear residual, and frame covariance against ordinary sensitivity analysis. Keep an admissible family instead of a single inverse when data are insufficient.
- Investigate prime-range representations of independently established response uncertainties versus matched nonprime alternatives. Do not assign a probability or response law solely from prime progression.
- Physical correspondence remains untested. No source handling, radiation exposure experiment, apparatus implementation, design optimization or particle-transport simulation is part of this record.

## Reproduction

Executed in-session. Standalone runtime and live website deployment not independently checked.

```js
function exercise(){
 const J=[[1,0,1],[0,2,0]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),norm=a=>Math.hypot(...a),apply=(A,x)=>A.map(row=>dot(row,x)),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k);
 const counts={},errors={};function check(k,e,t=1e-11){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51494e46),n=[1/Math.sqrt(2),0,-1/Math.sqrt(2)];
 check("null direction",norm(apply(J,n)));
 check("identical responses from distinct directions",norm(sub(apply(J,[1,0,0]),apply(J,[0,0,1]))));
 check("maximum gain attained",Math.abs(norm(apply(J,[0,1,0]))-2));
 const rotate=(x,t)=>[Math.cos(t)*x[0]-Math.sin(t)*x[1],Math.sin(t)*x[0]+Math.cos(t)*x[1],...x.slice(2)];
 let lo=Infinity,hi=0;
 for(let i=0;i<1000;i++){
  const z=2*r()-1,p=2*Math.PI*r(),h=Math.sqrt(1-z*z),u=[h*Math.cos(p),h*Math.sin(p),z],y=apply(J,u),g=norm(y);
  check("unit input",Math.abs(norm(u)-1));check("gain bound",Math.max(0,g-2));lo=Math.min(lo,g);hi=Math.max(hi,g);
  const k=4*r()-2,alt=u.map((x,j)=>x+k*n[j]);check("nullspace ambiguity",norm(sub(apply(J,alt),y)));
  const a=2*Math.PI*r(),b=2*Math.PI*r(),u2=rotate(u,a),y2=rotate(y,b);
  // Build the re-expressed map from its action on the transformed standard basis.
  const cols=Array.from({length:3},(_,j)=>rotate(apply(J,rotate(Array.from({length:3},(_,k)=>+(k===j)),-a)),b));
  const J2=Array.from({length:2},(_,i)=>cols.map(c=>c[i]));
  check("independent coordinate rotation covariance",norm(sub(apply(J2,u2),y2)));
  check("response magnitude invariant",Math.abs(norm(y2)-g));
 }
 return {seed:"0x51494e46",cases:1000,matrix:J,analyticSingularValues:[2,Math.sqrt(2)],nullDirection:n,randomGainRange:[lo,hi],counts,errors,total:Object.values(counts).reduce((s,x)=>s+x,0)};
}
console.log(JSON.stringify(exercise(),null,2));
```
