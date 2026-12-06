# Q-Plane — bound referentials and force information

Research continuation, 2026-12-06 Alaska. Owner proposes considering a bound lattice rather than an isolated receiving referential. [Target-centred influence](target-centered-relative-influence.md) · [Cross-system influence](cross-system-influence-and-electrical-response.md).

Status: conceptual extension and established mechanical network identities, with dimensionless synthetic verification. No copper-specific force constants, atomic interaction potential, radiation-induced force prediction, collection apparatus design or physical experiment is supplied.

## 1. Physical context and abstract reference

Crystalline copper has the face-centred cubic structure ([OpenStax Chemistry 2e, 10.6](https://openstax.org/books/chemistry-2e/pages/10-6-lattice-structures-in-crystalline-solids)). Its geometry does not specify its binding forces. Actual metallic binding involves collective electronic structure, so individual sites are not independent isolated copper atoms. Crystal force constants are derivatives of an independently established energy model. See [Lin et al., general invariance and equilibrium conditions for lattice dynamics](https://www.nature.com/articles/s41524-022-00920-6) for the established mathematical framework.

Retain each site's identity and its own equilibrium reference, plus a common coordinate system, declared units, metric, constraints and observation provenance. Original signed Q-Delta remains displacement relative to its inherited traversal plane; generalized displacement from an equilibrium site is a separate optional quantity.

For a declared smooth conservative mechanical model with energy U(x), force is minus the gradient of U. Near a stable equilibrium x0, with small displacements u=x-x0, the conventional harmonic approximation is U(x)-U(x0) approximately (1/2)u^T K u, with K the Hessian of the energy at equilibrium. The associated restoring force is approximately -K u. K must be established independently. For physical displacement coordinates its entries have units of force per length. This is not a proposed derivation of K from prime labels or a prescription for modelling an incident particle.

## 2. Abstract scalar network model

For a purely mathematical network with scalar node displacements u_i and positive dimensionless edge weights k_ij, declare an energy E=sum_edges k_ij(u_j-u_i)^2/2. Its gradient gives an abstract restoring vector. For each edge the endpoint contributions are equal and opposite; the network force vector is -L u, with L its weighted graph Laplacian. In a physical mechanical analogue the edge coefficients would have to be independently calibrated.

Properties for this declared model:
- Uniform translation leaves internal differences and E invariant.
- The sum of all internal force components is zero, even when individual components are nonzero.
- 2E=-u dot f. This holds for this homogeneous quadratic energy, not an arbitrary nonlinear energy.
- On a connected graph of strictly positive edge weights, the only zero-energy configurations are constant node displacements.
- Multiplying every stiffness by a positive constant changes force magnitude and stored energy without changing the displacement geometry. Thus Q geometry alone does not determine force magnitude.

Three-node teaching fixture, edges 0–1 and 1–2 with unit weights. u=[0,1,0] gives abstract f=[1,-2,1] and E=1. A uniform u=[1,1,1] gives f=[0,0,0] and E=0. These numbers are dimensionless; neither example represents actual copper or a radiological event.

## 3. Proposed Q descriptors and identifiability

Record observed or inferred local displacement, relative deformation, restoring-vector direction, collective force balance, internal energy and uncertainty separately. A scalar displacement or original spatial Delta alone cannot identify the full force vector. A zero net internal force does not prove absence of internal deformation or stress. Static displacement is not necessarily a measure of externally applied force outside a stated equilibrium model. In a dynamical case inertia and time dependence also matter. Quantum effective forces require a justified energy/state model; do not infer exact particle paths or interactions from this network.

A Q lattice record could preserve distinct source/recipient relationships while representing compound deformation. Any proposed prime partition is an encoding of independently justified observations, not a force falloff law. A lattice site's geometric proximity does not establish physical causality or energy transfer. No relation to electrical resistance or collection efficiency follows from these identities without additional evidence.

## 4. Executed abstract verification

1000 randomly generated connected scalar graphs with 3–8 nodes, positive arbitrary edge weights and dimensionless displacements. Verified force balance, translation invariance, energy-gradient identity and stiffness ambiguity. 10,477 repeated assertions passed; maximum residuals {"internal force balance":1.887379141862766e-15,"energy force identity":7.105427357601002e-15,"rigid translation preserves internal force":0,"rigid translation preserves energy":0,"stiffness ambiguity at fixed geometry":0,"energy gradient":1.610720445910374e-10}. No empirical measurements, atomistic model or physical optimization performed. The model and test parameters are illustrative editorial choices. Standalone runtime and website deployment unverified.

```js
function exercise(){
 const sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>sum(a.map((v,i)=>v*b[i])),norm=a=>Math.hypot(...a);
 const counts={},errors={};function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x514c4154);
 // Abstract scalar network coordinates, not an atomistic or radiological model.
 function evaluate(u,edges){const f=u.map(()=>0);let E=0;for(const [i,j,k] of edges){const d=u[j]-u[i];E+=.5*k*d*d;f[i]+=k*d;f[j]-=k*d}return {f,E}}
 const N=1000;for(let t=0;t<N;t++){
  const n=3+Math.floor(6*r()),u=Array.from({length:n},()=>2*r()-1),edges=[];
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(j===i+1||r()<.25)edges.push([i,j,.25+2*r()]);
  const a=evaluate(u,edges),b=evaluate(u.map(x=>x+5*r()*0+3),edges),c=evaluate(u,edges.map(([i,j,k])=>[i,j,2*k]));
  check("internal force balance",Math.abs(sum(a.f)));check("energy force identity",Math.abs(2*a.E+dot(u,a.f)));check("rigid translation preserves internal force",norm(a.f.map((x,i)=>x-b.f[i])));check("rigid translation preserves energy",Math.abs(a.E-b.E));check("stiffness ambiguity at fixed geometry",norm(c.f.map((x,i)=>x-2*a.f[i])));
  const h=1e-5;for(let i=0;i<n;i++){const p=u.slice(),m=u.slice();p[i]+=h;m[i]-=h;check("energy gradient",Math.abs((evaluate(p,edges).E-evaluate(m,edges).E)/(2*h)+a.f[i]),2e-8)}
 }
 const examples={local:evaluate([0,1,0],[[0,1,1],[1,2,1]]),common:evaluate([1,1,1],[[0,1,1],[1,2,1]])};
 return {seed:"0x514c4154",fixtures:N,total:sum(Object.values(counts)),counts,errors,examples}
}
console.log(JSON.stringify(exercise(),null,2));
```

## 5. Owner correction — distributed, thermally moving referentials

The owner emphasizes that a bound crystalline site is not a fixed instantaneous atomic position. It is an equilibrium reference associated with uncertain, time-dependent atomic displacement. A bound atom can move within its local environment, with thermal fluctuations and quantum zero-point motion. Neighboring motions can be correlated. The prior scalar network is a teaching model, not an atomistic representation or a claim of fixed copper sites.

Established crystallography represents atomic displacement distributions using atomic displacement parameters (ADPs), including anisotropic covariance ellipsoids under a Gaussian approximation. These parameters may also reflect static disorder; a measured cloud is not necessarily exclusively thermal. The positional distribution of an atomic center is distinct from its electronic density, and a marginal probability distribution does not specify an exact instantaneous path or a complete joint quantum state.

References: [IUCr atomic displacement parameter nomenclature](https://www.iucr.org/who-we-are/commissions/commission-on-crystallographic-nomenclature/published-reports/adp); [Hoser and Madsen, Models of thermal motion in small-molecule crystallography, IUCrJ (2025)](https://journals.iucr.org/m/issues/2025/04/00/woz5008/).

Proposed generalized Q record: retain equilibrium referential identity separately from the distribution of deviations; declare the time or statistical ensemble, the observation basis, positional covariance and any independently supported correlations. Do not replace original signed traversal-plane Delta with equilibrium displacement. The latter is a separate quantity. A distribution width is not a rigid enclosure, an absolute maximum excursion, or a physical interaction boundary.

Abstract probability identity: for scalar random deviations U and V with equal standard deviation sigma and correlation c, Var(U-V)=2 sigma²(1-c). With standardized dimensionless sigma=1, the difference standard deviation is 0 for c=1, sqrt(2) for c=0, and 2 for c=-1. Thus identical marginal distributions can conceal very different relational uncertainty. This is ordinary covariance algebra, not a copper-specific or particle-interaction calculation. The source of the correlation must be independently established. Neither marginal clouds nor covariance determine a general joint distribution, actual time history, or quantum state.

Next research objective: abstract correlated probabilistic referentials, including uncertainty in relative relationships and collective versus independent variation. No radiological interaction calculation, strike probability, material-specific parameterization, collection geometry or apparatus optimization is developed. No physical validation is added by this clarification.

## 6. Owner extension — coupled distributed referentials and reciprocal observation

The owner proposes treating the incident system and the surrounding thermally moving bound lattice as mutually affected referentials, and retaining the relationship between both observations. Preserve the actual originating traversal plane, including its identity and declared transport convention, separately from any local lattice-oriented reference. The latter describes a receiving-system coordinate basis; it does not replace the original plane or establish an exact microscopic path. A local reference may itself move or be uncertain. A measured directional change need not be identical to a change of momentum heading, spin, phase or physical interaction.

Distinguish incident observation, receiving-system observation, relative observation, and independently supported interaction attribution. The lattice response can be collective rather than localized to one site. Established scattering physics includes energy and momentum conservation for an appropriately closed system, and inelastic interactions associated with lattice excitations (phonons). A subsystem need not account for the entire momentum change; fields, surroundings and other degrees of freedom may contribute. Do not infer a microscopic force law or reconstruct a specific interaction from geometry or marginal probability clouds alone. Background: [IUCr, Overview and principles of powder diffraction, inelastic coherent diffuse scattering](https://onlinelibrary.wiley.com/iucr/itc/Ha/ch1o1v0001/); [OpenStax, Conservation of Linear Momentum](https://openstax.org/books/university-physics-volume-1/pages/9-3-conservation-of-linear-momentum).

Proposed typed descriptors: transit compatibility, internal lattice covariance, relative observation compatibility, receiving-system response organization, and collective correlations. These are categories for separately justified quantities, not a defined new universal coherence law. The original Maximum Delta, B and Strange Entry retain their geometric definitions. Atomic displacement distributions and quantum measurements require declared joint probability or measurement models; their marginals do not establish exact trajectories.

Different radioactive isotopes and emitted radiation categories need distinct observation definitions and independently established physical models. The general Q record can retain an observation's source identity, category, measurement basis, reference convention, uncertainty and provenance without assigning physical coupling values. No isotope-specific comparison, particle-transport model, material parameters, interaction or force prediction, radiation collection design or physical optimization is performed. This section records the conceptual research requirement, not a validated new physical model.

## 7. Coupled referential uncertainty and shared information

See [coupled distributed referentials and shared information](coupled-distributed-referentials-and-shared-information.md) for the joint covariance, canonical correlation and Gaussian conditional uncertainty extension. The record includes 5,001 repeated mathematical checks and a held-out benchmark on abstract Gaussian observations. The fitted conventional linear predictor reduced mean squared error by 46.48% versus a mean-only estimate in the selected synthetic setting. It also documents an exact counterexample where forward, reverse and shared-cause constructions yield identical joint distributions. Statistical dependence is not a physical interaction law or evidence of reciprocal causation. [Reproduction script](../../scripts/q-plane-coupled-distributed-referentials.mjs). No calibrated material or radiological interaction model is added.
