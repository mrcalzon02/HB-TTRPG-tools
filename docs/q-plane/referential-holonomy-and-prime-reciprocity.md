# Q-Plane — referential holonomy and prime reciprocity

Research continuation, 2026-12-06 Alaska. Base revision d9c4c12962283a55d56c8c2019f1bc19c61de651. [Prime-angle stereographic projection](prime-angle-stereographic-projection.md) · [Spherical interpolation](joint-directional-coherence-and-slerp.md) · [Originating traversal plane](origin-traversal-plane-correction.md) · [Cross-domain agenda](cross-domain-mathematical-research-agenda.md).

Status: established spherical parallel transport and exact identities derived under a previously proposed prime-chart convention, with executed abstract mathematical checks. Not a claim of new differential geometry, prime-dependent physical laws, actual quantum geometric phase, or validated external application. The transport rule and notation are optional Q research conventions. Preserve the originating traversal plane, source and endpoint identities, signed Delta, and peak heading B; the tangent plane of a direction sphere is a separate mathematical object.

## 1. Directional path memory

A unit direction specifies a point on S², not a complete oriented frame. An attached unit tangent t at direction a satisfies a dot t=0. For non-antipodal a,b, define P_ab as parallel transport along their unique shorter great-circle arc (coincident directions give identity). In ambient R³ this is the minimal rotation about a cross b taking a to b; Rodrigues rotation supplies a direct implementation. At antipodal points the geodesic is ambiguous: require a path or preserve a family. Near-antipodal cases need numerical conditioning and uncertainty handling.

For a chain a->b->c, direct transport P_ac and composed transport P_bc P_ab take the initial tangent into the same final tangent plane but generally differ by an in-plane rotation. The closed-loop operator P_ca P_bc P_ab fixes a. Its signed angle H about a, with outward sphere orientation, is the spherical holonomy. For a triangle with specified short geodesic edges,

    H = 2 atan2(a dot (b cross c), 1+a dot b+b dot c+c dot a) mod 2*pi.

This is the signed spherical excess (solid angle) modulo a full rotation. The angle may be represented in (-pi,pi] for comparison; an unwrapped accumulated angle requires path and branch provenance. For mutually orthogonal directions a=x, b=y, c=z, the loop rotates the starting tangent y into z, H=+90 degrees. Reversing the loop negates the signed holonomy. A proper common rotation preserves it. Reflection with a fixed handedness convention reverses its sign while preserving all three pairwise angular distances.

Reference: [Cambridge repository article, section 3.3, Holonomy](https://api.repository.cam.ac.uk/server/api/core/bitstreams/a1ae2950-179d-4e1c-ac43-855ea8735b78/content#page=5); [Aalto spherical trigonometry, spherical excess](https://users.aalto.fi/~mvermeer/geom_en.pdf#page=10). These are established mathematics, not Q validation.

Distinguish transport-induced geometric orientation from actual observed rotations of a calibrated frame. Exact passive frame transformations on a consistent loop still compose to identity; nonzero expected holonomy from a specified curved transport is not a violation of that rule. Also distinguish this angle from the Q peak heading B, the original normal displacement, phase in a quantum state, spin, and physical trajectory memory. It does not prescribe how a physical Q-vector changes direction.

## 2. Prime-radius product relation

Adopt the prior candidate stereographic convention in a right-handed local basis (a,e1,e2), where e1,e2 are orthogonal to the reference direction a. Let b and c have angular separations theta1,theta2 from a, radii r1=tan(theta1/2), r2=tan(theta2/2), and azimuth difference phi (azimuth c minus azimuth b). For finite radii, and nondegenerate short-edge triangle, set q=r1*r2. Substitution into the area formula yields

    numerator = sin(theta1) sin(theta2) sin(phi)
    denominator = (1+cos(theta1))(1+cos(theta2))
                   + sin(theta1) sin(theta2) cos(phi).

Divide both by the positive product (1+cos(theta1))(1+cos(theta2)). The exact compact result is

    H(q,phi) = 2 atan2(q sin(phi),1+q cos(phi)) mod 2*pi.

Equivalently H=2 arg(1+q exp(i phi)) modulo 2*pi. No new physical phase is implied. With the same declared scale p0>0 and degree d>0 for both radii, r_i=(p_i/p0)^d, the product becomes q=(p1*p2/p0²)^d. This identity holds equally for positive nonprime radii. It does not mean actual four-branch attachment geometry must follow this optional chart.

Two distinct ordered attachment pairs can have the same product; the angular expression loses source/endpoint identity. Swapping the traversal order changes phi's sign and reverses holonomy. If an independently determined product is known exactly with fixed p0,d and both labels required to be primes, unique integer factorization identifies at most one unordered prime pair; it still does not determine order, azimuth, branch, curve, or provenance. Measurement uncertainty or fractional/general progressions remove that exact factorization guarantee.

## 3. Reciprocal relation and inverse restriction

Invert both radii, retaining their original azimuths and common reference. Then q->1/q. Since

    (1+q exp(i phi))(1+q^(-1) exp(i phi))
      = exp(i phi) [q+q^(-1)+2 cos(phi)],

and the bracket is positive except at q=1, phi=pi mod 2*pi,

    H(q,phi)+H(1/q,phi) = 2 phi mod 2*pi.

At q=1, H=phi mod 2*pi, except for the degenerate antipodal edge at phi=pi. Inverting only one radius gives a ratio rather than the original product; no same complementary rule is assumed for that operation. Reciprocal chart coordinates are not automatically reversed traversal, negated branch polarity or signed Delta.

If 0<q<1 and azimuth is unknown, the complex number 1+q exp(i phi) moves on a circle of radius q centered at 1, not containing zero. Its maximum absolute argument is asin(q), giving the exact sharp principal-angle restriction

    |H| <= 2 asin(q).

At q>=1 there is no smaller universal absolute principal-angle bound than pi (at q=1 the degenerate point is excluded, with pi a supremum). These are orientation limits for the specified transport, not probability weights. A conditional probability distribution over phi requires an independently specified measure.

If phi is known and the inverse is nondegenerate, then

    q = sin(H/2)/sin(phi-H/2).

This follows by rearranging the imaginary and real parts of the argument identity. H is modulo 2*pi; shifting its representative by 2*pi changes both sine signs and leaves the ratio unchanged. Require finite positive q, nonzero denominator, and compatibility with the full angle relation. Collinear azimuths, uncertain azimuth and near-singular cases can make inversion undefined or poorly conditioned. With q and one radius known, r2=q/r1; under the common prime chart p2=p0²*q^(1/d)/p1 is a candidate label to check against the declared progression, not proof of an attachment. The inverse determines a product, not a complete relation.

Example p0=7, d=1; phi=90 degrees. Angles refer to directional holonomy; the last column is a bound or supremum for unspecified azimuth:

| p1 | p2 | Product q | H at phi=90° | Max absolute principal angle |
|---:|---:|---:|---:|---:|
| 2 | 3 | 0.122449 | 13.9621° | 14.0669° |
| 3 | 5 | 0.306122 | 34.0411° | 35.6514° |
| 5 | 7 | 0.714286 | 71.0754° | 91.1694° |
| 7 | 7 | 1.000000 | 90.0000° | 180.0000° |
| 11 | 13 | 2.918367 | 142.1712° | 180.0000° |

## 4. Consequences for Q arithmetic

Direct endpoint equality does not imply equality of transported orientation. Preserve path, ordering, transport convention, reference orientation, uncertainty and attachment identity. A proposed Q orientation-closure residual should subtract expected geometric holonomy modulo 2*pi before treating a remaining difference as unexplained; this requires a specified transport path and measured orientation. If only direction endpoints are observed, the intermediate path is generally not identifiable. Prime radial labels alone are insufficient because the azimuthal relationship matters.

This suggests future tests of relation composition with explicit path labels and transported orientations, additive loop holonomy under valid subdivision, uncertainty in azimuth/product inversion, and information loss when compressing the path. Compare with standard spherical geometry and frame/rotation methods, and do not assert prime-specific advantage from the product identity. No empirical physical interpretation is assigned.

## 5. Executed verification

Seed 0x51484f4c, Mulberry32. 3000 random non-nearly-antipodal spherical triangles; proper common rotations, reflections, direct/indirect transport, reverse loops, edge inverses, tangent norm and edge subdivision. Random triangles with any pair dot product less than -1+1e-8 are skipped. 3456 chart triangles with labels [2,3,5,7,11,13,17,19], scales 3,7,19, degrees 0.5,1,2, and six azimuth differences -170,-90,-30,30,90,170 degrees. Compare actual ambient rotations with the closed-form identity, reciprocal relation, product inversion, and applicable orientation bounds. Tolerances: 1e-10 default, 2e-8 scaled inverse error, exact identity in explicit domain checks. 36,099 repeated numerical assertions passed; these are not independent experiments.

| Check | Count | Max discrepancy |
|---|---:|---:|
| spherical area versus transported loop | 3000 | 1.0658141036401503e-14 |
| direct versus indirect arrival | 3000 | 1.0658141036401503e-14 |
| reverse loop negates orientation | 3000 | 1.294103713078698e-15 |
| transport tangency and norm | 3000 | 1.7763568394002505e-15 |
| edge inverse | 3000 | 1.8318679906315083e-15 |
| geodesic edge subdivision | 3000 | 1.8225926500672344e-15 |
| proper rotation covariance | 3000 | 1.0769163338864018e-14 |
| mirror reverses orientation with same side lengths | 3000 | 0 |
| octant loop ninety degrees | 1 | 0 |
| antipodal edge requires extra path | 1 | 0 |
| coincident edge is identity | 1 | 0 |
| prime radial product holonomy | 3456 | 3.797643038629971e-15 |
| reciprocal complementary holonomy | 3456 | 3.797643038629971e-15 |
| inverse radial product on defined branch | 3456 | 1.366876936283417e-12 |
| small-product principal-angle bound | 1674 | 0 |
| unit-product azimuth identity | 54 | 0 |

No external application, standalone runtime or physical validation performed in this session. Website deployment not checked. Full executed code:

```js
function exercise(){
 const pi=Math.PI,deg=x=>x*180/pi,rad=x=>x*pi/180;
 const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>Math.hypot(...a),mul=(a,k)=>a.map(x=>x*k),add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),unit=a=>mul(a,1/norm(a)),clamp=x=>Math.max(-1,Math.min(1,x)),wrap=x=>Math.atan2(Math.sin(x),Math.cos(x));
 const counts={},errors={};
 function check(k,e,t=1e-10){if(!Number.isFinite(e)||e>t)throw Error(k+": "+e);counts[k]=(counts[k]||0)+1;errors[k]=Math.max(errors[k]||0,e)}
 function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296}}
 const r=rng(0x51484f4c);
 function sphere(){const z=2*r()-1,p=2*pi*r(),h=Math.sqrt(1-z*z);return [h*Math.cos(p),h*Math.sin(p),z]}
 function rotate(v,n,t){return add(add(mul(v,Math.cos(t)),mul(cross(n,v),Math.sin(t))),mul(n,dot(n,v)*(1-Math.cos(t))))}
 function transport(a,b,v){const c=clamp(dot(a,b)),k=cross(a,b),s=norm(k);if(s<1e-13){if(c>0)return v.slice();return null}return rotate(v,mul(k,1/s),Math.atan2(s,c))}
 function tangent(a){return unit(cross(a,Math.abs(a[2])<.9?[0,0,1]:[0,1,0]))}
 function angle(a,v,w){return Math.atan2(dot(a,cross(v,w)),dot(v,w))}
 function excess(a,b,c){return 2*Math.atan2(dot(a,cross(b,c)),1+dot(a,b)+dot(b,c)+dot(c,a))}
 function loop(a,b,c,t=tangent(a)){const v=transport(a,b,t),w=transport(b,c,v),z=transport(c,a,w);return {h:angle(a,t,z),z,v,w,t}}
 const generic=3000;
 for(let i=0;i<generic;i++){
  const a=sphere(),b=sphere(),c=sphere(),t=tangent(a);
  if(Math.min(1+dot(a,b),1+dot(b,c),1+dot(c,a))<1e-8){i--;continue}
  const h=loop(a,b,c,t),area=excess(a,b,c),direct=transport(a,c,t),reverse=loop(a,c,b,t);
  check("spherical area versus transported loop",Math.abs(wrap(h.h-area)));
  check("direct versus indirect arrival",Math.abs(wrap(angle(c,direct,h.w)-area)));
  check("reverse loop negates orientation",Math.abs(wrap(reverse.h+h.h)));
  check("transport tangency and norm",Math.max(Math.abs(dot(h.z,a)),Math.abs(dot(h.v,b)),Math.abs(dot(h.w,c)),Math.abs(norm(h.z)-1)));
  check("edge inverse",norm(sub(transport(b,a,h.v),t)));
  const m=unit(add(a,b));
  check("geodesic edge subdivision",norm(sub(transport(m,b,transport(a,m,t)),h.v)));
  const axis=sphere(),ang=2*pi*r(),R=v=>rotate(v,axis,ang),rotated=loop(R(a),R(b),R(c),R(t));
  check("proper rotation covariance",Math.abs(wrap(rotated.h-h.h)));
  const reflect=v=>[v[0],v[1],-v[2]],mir=loop(reflect(a),reflect(b),reflect(c),reflect(t));
  check("mirror reverses orientation with same side lengths",Math.max(Math.abs(wrap(mir.h+h.h)),Math.abs(dot(a,b)-dot(reflect(a),reflect(b))),Math.abs(dot(b,c)-dot(reflect(b),reflect(c))),Math.abs(dot(c,a)-dot(reflect(c),reflect(a)))));
 }
 const a=[1,0,0],t=[0,1,0],oct=loop(a,[0,1,0],[0,0,1],t);
 check("octant loop ninety degrees",Math.abs(oct.h-pi/2));
 check("antipodal edge requires extra path",transport(a,[-1,0,0],t)===null?0:1,0);
 check("coincident edge is identity",norm(sub(transport(a,a,t),t)),0);
 const sphereChart=(r,phi)=>[(1-r*r)/(1+r*r),2*r*Math.cos(phi)/(1+r*r),2*r*Math.sin(phi)/(1+r*r)];
 const H=(q,phi)=>2*Math.atan2(q*Math.sin(phi),1+q*Math.cos(phi));
 const primes=[2,3,5,7,11,13,17,19],scales=[3,7,19],degrees=[.5,1,2];
 let primeFixtures=0,smallProduct=0;
 for(const p0 of scales)for(const d of degrees)for(const p1 of primes)for(const p2 of primes){
  const r1=(p1/p0)**d,r2=(p2/p0)**d,q=r1*r2;
  for(const ph of [-170,-90,-30,30,90,170]){
   const phi=rad(ph),b=sphereChart(r1,0),c=sphereChart(r2,phi),h=loop(a,b,c,t).h,expected=H(q,phi);
   primeFixtures++;
   check("prime radial product holonomy",Math.abs(wrap(h-expected)));
   const reciprocal=loop(a,sphereChart(1/r1,0),sphereChart(1/r2,phi),t).h;
   check("reciprocal complementary holonomy",Math.abs(wrap(h+reciprocal-2*phi)));
   const inferred=Math.sin(h/2)/Math.sin(phi-h/2);
   check("inverse radial product on defined branch",Math.abs(inferred-q)/Math.max(1,q),2e-8);
   if(q<1-1e-12){smallProduct++;check("small-product principal-angle bound",Math.max(0,Math.abs(h)-2*Math.asin(q)))}
   if(Math.abs(q-1)<1e-12)check("unit-product azimuth identity",Math.abs(wrap(h-phi)));
  }
 }
 const rows=[[2,3],[3,5],[5,7],[7,7],[11,13]].map(([p1,p2])=>{const q=p1*p2/49;return {p1,p2,q,holonomyAt90Deg:deg(wrap(H(q,pi/2))),maxPrincipalAbsDeg:q<1?deg(2*Math.asin(q)):180}});
 return {seed:"0x51484f4c",genericTriangles:generic,primeFixtures,smallProduct,counts,errors,total:Object.values(counts).reduce((s,v)=>s+v,0),octant:{initialTangent:t,finalTangent:oct.z,rotationDeg:deg(oct.h)},examples:rows};
}
console.log(JSON.stringify(exercise(),null,2));
```
