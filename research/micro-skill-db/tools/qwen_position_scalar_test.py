"""Position-aware scalar proof using completed native mechanism captures."""
import argparse,json
from pathlib import Path
import numpy as np
from qwen_scalar_inspect import inspect
from qwen_pulse_compare import require,sha,MODEL_SHA
from qwen_intervention_study import write

def run(model,study,out):
    require(sha(model)==MODEL_SHA and not out.exists(),"source/output")
    report=json.loads((study/"position-study.json").read_text())
    require(report["schema"]=="qwen.key-position-study@1" and report["modelSha256"]==MODEL_SHA and report["controlsExact"] is True,"study identity")
    d=study/"4-1-addition";out.mkdir(parents=True,exist_ok=False);checks=0
    def take(arm,pos):
        nonlocal checks
        f=d/(arm+"-overlay.json");patch=json.loads(f.read_text()) if f.exists() else None
        a=inspect(model,d/arm,"11:attn_k",124,828,4,23,patch,token_position=pos)
        require(a["edgeCount"]==92 and a["focusPosition"]==pos and a["traceFocusPosition"]==3 and a["reconstructionMaxError"]<5e-4,"scalar proof")
        write(out/(arm+"-"+str(pos)+".json"),a);checks+=1;return a
    def values(a,key):return np.array([r[key] for r in a["rows"]])
    for j in range(4):
        baseline=take("baseline",j);single=take("position-1",j);global_edit=take("global-target",j)
        require(np.array_equal(baseline["inputActivations"],single["inputActivations"]) and np.array_equal(baseline["inputActivations"],global_edit["inputActivations"]),"input invariance")
        require(single["effectiveOverlay"]==(j==1) and global_edit["effectiveOverlay"] and not baseline["effectiveOverlay"],"effective overlay label")
        for key in ("weights","contributions","captured","reconstructed"):
            require(np.array_equal(values(single,key),values(global_edit if j==1 else baseline,key)),"position-specific numerical identity "+key)
        require(np.array_equal(values(global_edit,"weights"),-values(baseline,"weights")),"inversion arithmetic")
        checks+=7
    patch=json.loads((d/"position-1-overlay.json").read_text())
    def reject(fn):
        nonlocal checks
        try:fn()
        except ValueError:checks+=1
        else:raise AssertionError("invalid inspection accepted")
    reject(lambda:inspect(model,d/"position-1","11:attn_k",124,828,4,23,patch))
    reject(lambda:inspect(model,d/"position-1","11:attn_k",124,828,4,23,patch,token_position=4))
    reject(lambda:inspect(model,d/"position-1","11:attn_q",124,828,4,23,patch,token_position=1))
    reject(lambda:inspect(model,d/"position-1","11:attn_k",124,828,4,23,None,token_position=1))
    print("POSITION_SCALAR_VERIFIED",json.dumps({"checks":checks,"receipts":12,"scalarProducts":1104}),flush=True)
    write(out/"summary.json",{"schema":"qwen.position-scalar-proof@1","checks":checks,"receipts":12,"scalarProducts":1104,"scope":"One completed case, original/global/singleton at all four token positions, exact slice arithmetic and invalid request rejection."})
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("model",type=Path);p.add_argument("study",type=Path);p.add_argument("output",type=Path);a=p.parse_args();run(a.model,a.study,a.output)
