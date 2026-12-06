"""P02b: complete bounded stock archive discovery, read-only."""
import argparse
import collections
import json
import re
import tempfile
import zipfile
from pathlib import Path
from inventory import walk
from preserve import ensure_path
from reference_audit import game_locations,open_archive,load_json,shape

RELEVANT=re.compile(r"zone|objective|gateway|cargo|trailer|delivery|region|level_us_01|level_us_02|ssl",re.I)
TEXT_RE=re.compile(r"\.(?:xml|json|ssl|txt|cfg|sso|bin|stg)$",re.I)
KEY_RE=re.compile(r"(?:zone[_-]?settings|objective[_-]?settings|region[_-]?desc|zone[_-]?desc|objective[_-]?desc)",re.I)
MAX_ARCHIVES=150
MAX_REFERENCES=15

def inventory_one(p,game,read_configs=True):
    row={"archive":p.relative_to(game).as_posix()}
    try:
        ensure_path(p)
        with open_archive(p) as z:
            members=z.infolist()
            row["entries"]=len(members)
            row["member_types"]=dict(collections.Counter(Path(x.filename).suffix.lower() or "<none>" for x in members).most_common(12))
            row["root_groups"]=dict(collections.Counter(x.filename.replace("\\","/").split("/",1)[0] for x in members).most_common(12))
            matches=[]
            refs=[]
            for x in members:
                name=x.filename.replace("\\","/")
                if len(name)>240 or any(ord(c)<32 for c in name):continue
                if RELEVANT.search(name) and TEXT_RE.search(name):
                    if len(matches)<35:matches.append({"member":name,"bytes":x.file_size,"encrypted":bool(x.flag_bits&1)})
                if read_configs and name.lower().endswith(".json") and KEY_RE.search(name) and len(refs)<5:
                    try:
                        _,obj=load_json(z,x)
                        refs.append({"member":name,"shape":shape(obj)})
                    except (ValueError,OSError,RuntimeError,zipfile.BadZipFile):
                        refs.append({"member":name,"status":"unreadable-or-unsupported"})
            row["related_members"]=matches
            if len(members)<=30:row["member_names"]=[x.filename for x in members if len(x.filename)<=240 and not any(ord(c)<32 for c in x.filename)]
            if refs:row["references"]=refs
    except (OSError,ValueError,RuntimeError,NotImplementedError,zipfile.BadZipFile):
        row["status"]="unreadable-or-limit"
    return row

def scan():
    result=[]
    for game,build in game_locations():
        ensure_path(game)
        files=[]
        loose=[]
        for p in walk(game,depth=8,cap=60000):
            if not p.is_file():continue
            if p.suffix.lower()==".pak":files.append(p)
            elif len(loose)<100 and KEY_RE.search(p.name) and TEXT_RE.search(p.name):
                loose.append(p.relative_to(game).as_posix())
        # Always scan shared/initial archives before level packages.
        files.sort(key=lambda p:(p.stem.lower().startswith("level_"),p.stem.lower(),str(p)))
        rows=[]
        for p in files[:MAX_ARCHIVES]:
            rows.append(inventory_one(p,game))
        refs=sum(sum("shape" in v for v in row.get("references",[])) for row in rows)
        result.append({"build_id":build,"pak_count":len(files),"scanned":len(rows),
                       "limit_hit":len(files)>MAX_ARCHIVES,"loose_config_candidates":loose,
                       "reference_shapes":refs,"archives":rows})
    return result

def self_test():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);p=root/"initial.pak"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("[media]/zones/zone_settings.json",'{"SslType":"ZoneDescStorageContainerBase","SslValue":{}}')
            z.writestr("[scene]/data_for_ssl.bin",b"fixture")
        row=inventory_one(p,root)
        assert row["entries"]==2 and len(row["related_members"])==2
        assert row["references"][0]["shape"]["ssl_types"]["ZoneDescStorageContainerBase"]==1
    print("PLAMER_P02B_SELF_TEST_PASS")

def main():
    a=argparse.ArgumentParser();a.add_argument("--self-test",action="store_true");a.add_argument("--output",type=Path)
    args=a.parse_args()
    if args.self_test:self_test();return
    if not args.output:a.error("--output required")
    ensure_path(args.output.parent)
    result=scan()
    with args.output.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,ensure_ascii=True);f.write("\n")
    for game in result:
        rows=game["archives"]
        # Print only focused metadata, not stock source contents. Full inventory stays private.
        shared=[r for r in rows if not Path(r["archive"]).stem.lower().startswith("level_")]
        base=[r for r in rows if Path(r["archive"]).stem.lower() in ("level_us_01_01","level_us_01_02","level_us_02_01")]
        refs=[{"archive":r["archive"],**x} for r in rows for x in r.get("references",[]) if "shape" in x]
        report={"build_id":game["build_id"],"pak_count":game["pak_count"],"scanned":game["scanned"],
                "limit_hit":game["limit_hit"],"reference_shapes":game["reference_shapes"],
                "loose_config_candidates":game["loose_config_candidates"],
                "shared_archives":[{k:r[k] for k in ("archive","entries","member_types","root_groups","related_members","status") if k in r} for r in shared],
                "base_map_archive_examples":base,"references":refs[:MAX_REFERENCES]}
        print("PLAMER_P02B_SUMMARY "+json.dumps(report,ensure_ascii=True,separators=(",",":")))
    if not result:raise SystemExit(2)

if __name__=="__main__":main()
