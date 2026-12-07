"""Read-only qualification of an already staged native logistics laboratory.
Invoke as a file, not a quoted Python -c argument through Windows PowerShell.
"""
import argparse
from pathlib import Path,PurePosixPath
from preserve import ensure_path,digest
from island_restore import root_media
from layer_scale_audit import verified_json

def main(a):
    s=verified_json(a.receipt,a.sha256)
    fixture=s["fixture"]
    if fixture!="level_plamer_e08_lab_47926790912" or len(s["files"])!=182 or len(s["zone_ids"])!=5 or len(s["vehicles"])!=2:
        raise ValueError("fixture identity or coverage")
    root=root_media()
    names=set()
    for f in s["files"]:
        rel=f["relative"]
        p=PurePosixPath(rel)
        if p.is_absolute() or ".." in p.parts or rel in names or not (rel==fixture+".xml" or rel.startswith(fixture+"/")):
            raise ValueError("unexpected source path")
        names.add(rel)
        path=ensure_path(root/"prebuild"/Path(rel))
        if path.stat().st_size!=f["bytes"] or digest(path)!=f["sha256"]:
            raise ValueError("staged source drift "+rel)
    cfg=ensure_path(root/"levels"/fixture/"zone_settings.json")
    if digest(cfg)!=s["config_sha256"]:raise ValueError("staged config drift")
    print("PLAMER_E08D_REUSE_STAGE_VERIFIED "+fixture+" files="+str(len(names)))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--receipt",required=True,type=Path)
    p.add_argument("--sha256",required=True)
    main(p.parse_args())
