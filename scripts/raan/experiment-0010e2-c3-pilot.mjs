// RAAN-0010E2-C3: direct circuit transplantation pilot. Node.js, no dependencies.
function run() {
  const seeds=[17,103,251,409,701], modes=["aligned","unaligned","no_readout","overwrite_active"], rows=[];
  function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};}
  const dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
  for(const seed of seeds){
    const r=rng(seed), w=()=>4*r()-2;
    const vis=Array.from({length:2},()=>({w:[w(),w()],b:w(),out:w()}));
    const aud=Array.from({length:2},()=>({w:[w(),w()],b:w(),out:w()}));
    const source=(nodes,x)=>nodes.reduce((s,n)=>s+n.out*Math.tanh(dot(n.w,x)+n.b),0);
    // Donor coordinates d = A x + c; host x = [visual0,visual1,audio0,audio1].
    const A=[[0,0,.375,1.5],[0,0,-.8,0]], c=[0,.1];
    const base=vis.map(n=>({w:[...n.w,0,0],b:n.b,out:[n.out,0]}));
    for(const mode of modes){
      const slots=base.map(n=>({w:[...n.w],b:n.b,out:[...n.out]}));
      const transplanted=aud.map((n,i)=>({
        w: mode==="unaligned"?[0,0,...n.w]:Array.from({length:4},(_,j)=>n.w[0]*A[0][j]+n.w[1]*A[1][j]),
        b:mode==="unaligned"?n.b:n.b+dot(n.w,c),
        out:[mode==="overwrite_active"?vis[i].out:0,mode==="no_readout"?0:n.out]
      }));
      if(mode==="overwrite_active"){slots.splice(0,2,...transplanted);}else{slots.push(...transplanted);}
      let v2=0,a2=0,vmax=0,amax=0;
      const test=rng(seed+9999);
      for(let k=0;k<256;k++){
        const x=Array.from({length:4},()=>4*test()-2);
        const expected=[source(vis,x.slice(0,2)),source(aud,A.map((a,i)=>dot(a,x)+c[i]))];
        const got=slots.reduce((out,n)=>{const h=Math.tanh(dot(n.w,x)+n.b);return out.map((v,i)=>v+h*n.out[i]);},[0,0]);
        const ve=Math.abs(got[0]-expected[0]),ae=Math.abs(got[1]-expected[1]);v2+=ve*ve;a2+=ae*ae;vmax=Math.max(vmax,ve);amax=Math.max(amax,ae);
      }
      rows.push({seed,mode,test_cases:256,visual_rmse:Math.sqrt(v2/256),audio_rmse:Math.sqrt(a2/256),visual_max_error:vmax,audio_max_error:amax,active_nodes:slots.length,stored_scalar_slots:slots.length*7});
    }
  }
  const summary=modes.map(mode=>{const a=rows.filter(r=>r.mode===mode);return {mode,mean_visual_rmse:a.reduce((s,r)=>s+r.visual_rmse,0)/a.length,mean_audio_rmse:a.reduce((s,r)=>s+r.audio_rmse,0)/a.length,max_visual_error:Math.max(...a.map(r=>r.visual_max_error)),max_audio_error:Math.max(...a.map(r=>r.audio_max_error))};});
  if(summary[0].max_visual_error>1e-12||summary[0].max_audio_error>1e-12||summary[1].mean_audio_rmse<.01||summary[2].mean_audio_rmse<.01||summary[3].mean_visual_rmse<.01)throw Error("control failure");
  return {experiment:"RAAN-0010E2-C3-pilot",status:"executed_synthetic_algebraic",seeds,rows,summary,checks:{seed_count:seeds.length,cases_per_seed:256,unique_test_inputs:1280,mode_evaluations:5120,training_steps:0,aligned_threshold:1e-12,passed:true},limits:["Random fixed tanh circuits, not learned models or real modalities","Visual/audio labels represent distinct numeric feature pairs only","Known affine coordinate transformation; no automated alignment discovery","No latency, memory-residency, LLM integration or generalization claim"]};
}
console.log(JSON.stringify(run(), null, 2));
