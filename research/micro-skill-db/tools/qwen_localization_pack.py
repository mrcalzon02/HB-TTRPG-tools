"""Validate actual localization evidence and export a lossless browser-readable atlas.
This is a derived inspection artifact, not a causal graph or a new model.
"""
import argparse,json,math,zipfile
from pathlib import Path
import numpy as np
from qwen_localization_scan import ROLES,FEATURES,entry
from qwen_pulse_compare import sha,require,MODEL_SHA
from qwen_intervention_study import write

def pack(root,out):
    scan=root/"scan/localization.json";features=root/"scan/features.npz";study=root/"study.json"
    require(scan.stat().st_size<=4*1024**2 and study.stat().st_size<=2*1024**2 and features.stat().st_size<=16*1024**2,"source size")
    a=json.loads(scan.read_text());s=json.loads(study.read_text())
    require(a["schema"]=="qwen.localization-scan@1" and s["schema"]=="qwen.localization-study@1" and a["modelSha256"]==s["modelSha256"]==MODEL_SHA,"source identity")
    require(a["featuresSha256"]==sha(features) and s["scanSha256"]==sha(scan),"source digests")
    require(a["featureNames"]==FEATURES and a["matrixCount"]==168 and a["tiles"]==268800 and a["scalars"]==357826560,"coverage")
    names=[f"blk.{b}.{role}.weight" for b in range(24) for role in ROLES]
    require([m["tensor"] for m in a["matrices"]]==names,"matrix order")
    with zipfile.ZipFile(features) as z:
        entries=z.infolist()
        require(len(entries)==168 and len({x.filename for x in entries})==168 and sum(x.file_size for x in entries)<=16*1024**2,"NPZ decompression budget")
    top=[];matrices=[];control=None
    with np.load(features,allow_pickle=False) as f:
        require(set(f.files)==set(names),"feature tensor set")
        for m in a["matrices"]:
            n=m["tensor"];v=f[n];require(v.shape==(40,40,5) and v.dtype==np.float64 and np.isfinite(v).all() and np.all(v>=0),"feature array")
            nr,nc=m["shape"];require(type(nr) is int and type(nc) is int and nr>=40 and nc>=40 and nr*nc==m["scalars"],"shape")
            rb=np.arange(41)*nr//40;cb=np.arange(41)*nc//40
            scale=m["normalizer"];require(math.isfinite(scale) and scale>0 and np.allclose(v[:,:,4],v[:,:,3]/scale,rtol=1e-14,atol=0),"relative normalization")
            order=sorted(range(1600),key=lambda k:(-float(v[k//40,k%40,4]),k))[:32]
            best=[entry(n,v,rb,cb,k//40,k%40) for k in order]
            require(best[:5]==m["top"],"matrix ranking mismatch");top.extend(best)
            matrices.append({"tensor":n,"shape":m["shape"],"scalars":m["scalars"],"normalizer":scale,"reconstructionMaxError":m["reconstructionMaxError"],"features":v.reshape(1600,5).tolist()})
            if n==a["control"]["tensor"]:
                i,j=a["control"]["tile"];control=entry(n,v,rb,cb,i,j)
                r,c=a["target"]["tile"];require((i,j)!=(r,c),"control identity")
                candidates=[]
                for x in range(40):
                    for y in range(40):
                        if (x,y)==(r,c) or rb[x+1]-rb[x]!=rb[r+1]-rb[r] or cb[y+1]-cb[y]!=cb[c+1]-cb[c]:continue
                        dist=float(np.linalg.norm(np.log((v[x,y,:3]+1e-12)/(v[r,c,:3]+1e-12))))
                        candidates.append((dist,x,y))
                dist,x,y=min(candidates);require((x,y)==(i,j) and math.isclose(dist,a["control"]["matchingDistance"],rel_tol=1e-14),"control rank")
    top.sort(key=lambda e:(-e["relativeDelta"],e["tensor"],e["tile"]))
    require(top[:32]==a["top32"] and top[0]==a["target"]==s["target"] and a["control"]==s["control"] and control=={k:v for k,v in a["control"].items() if k!="matchingDistance"},"global ranking/selection")
    require(s["controlsExact"] is True and s["traces"]==18 and len(s["cases"])==2 and len(s["totals"])==3,"study coverage")
    for case in s["cases"]:
        require(len(case["arms"])==9,"arm coverage")
        for arm in case["arms"]:
            if arm["group"] in ("baseline","sham","restored"):require(arm["deltaExpectedProbability"]==arm["jsNats"]==0,"control exactness")
    for t in s["totals"]:
        factor=t["factor"];require(factor in (0.5,0,-1),"dose")
        u=[next(x for x in c["arms"] if x["group"]=="target" and x["factor"]==factor) for c in s["cases"]]
        v=[next(x for x in c["arms"] if x["group"]=="control" and x["factor"]==factor) for c in s["cases"]]
        for k,expected in [("targetMeanDeltaP",np.mean([x["deltaExpectedProbability"] for x in u])),("controlMeanDeltaP",np.mean([x["deltaExpectedProbability"] for x in v])),("pairedMeanContrast",np.mean([x["deltaExpectedProbability"]-y["deltaExpectedProbability"] for x,y in zip(u,v)]))]:
            require(math.isclose(t[k],float(expected),rel_tol=1e-13,abs_tol=1e-15),"aggregate mismatch")
    report={"schema":"qwen.localization-view@1","modelSha256":MODEL_SHA,"scanSha256":sha(scan),"featuresSha256":sha(features),"studySha256":sha(study),"featureNames":FEATURES,"matrixCount":168,"tiles":268800,"scalars":357826560,"matrices":matrices,"top32":top[:32],"target":a["target"],"control":a["control"],"totals":s["totals"],"cases":[{"case":c["case"],"arms":[{k:x[k] for k in ("arm","group","factor","chosen","expectedRank","expectedProbability","deltaExpectedProbability","jsNats","correct","comparisonSha256")} for x in c["arms"]]} for c in s["cases"]],"scope":"Derived lossless numerical feature atlas, ranking and controls rechecked from supplied evidence. Source digests bind files, not an external signature. Focus position only; no causal or semantic inference."}
    with out.open("x") as fp:json.dump(report,fp,separators=(",",":"),allow_nan=False)
    print("LOCALIZATION_PACK",json.dumps({"matrices":168,"tiles":268800,"values":268800*5,"sha256":sha(out),"bytes":out.stat().st_size}),flush=True)
    return report
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("evidence",type=Path);p.add_argument("output",type=Path);a=p.parse_args();pack(a.evidence,a.output)
