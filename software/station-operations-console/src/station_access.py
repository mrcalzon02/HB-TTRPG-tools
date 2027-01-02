"""Private typed native server access-list management. Local owner only.
The manager never edits the live game database or executes console strings.
Requires an explicitly enabled compatible game-side native publisher.
"""
import datetime,fcntl,json,os,re,secrets,stat,time
from pathlib import Path

REQUEST="station-console-access-request.json"
RESPONSE="station-console-access-response.json"
READY="station-console-access-ready.json"
OPS={"list","whitelist_add","whitelist_remove","blacklist_add","blacklist_remove","ban","unban","whitelist_enable","whitelist_disable"}
MAX_BYTES=2*1024*1024
MAX_ROWS=10000

def _now():return datetime.datetime.now(datetime.timezone.utc)
def _start(pid):
    p=Path("/proc")/str(pid)
    if p.stat().st_uid!=os.getuid():raise ValueError("Server is not owned by the local operator.")
    fields=(p/"stat").read_text().rsplit(")",1)[1].split()
    if fields[0]=="Z":raise ValueError("Server has stopped.")
    return fields[19]
def _birth(pid,start):
    # Linux start ticks relative to boot with second-resolution /proc/stat btime.
    row=next(line for line in Path("/proc/stat").read_text().splitlines() if line.startswith("btime "))
    return datetime.datetime.fromtimestamp(int(row.split()[1])+int(start)/os.sysconf("SC_CLK_TCK"),datetime.timezone.utc)
def _root(profile):
    p=Path(profile["data"]).expanduser().absolute()/".station-console-admin";st=p.lstat()
    if p.resolve()!=p or not stat.S_ISDIR(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077:
        raise ValueError("Native access control needs the actual owner-controlled server data directory.")
    return p
def _read(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        st=os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_nlink!=1 or st.st_mode&0o077 or not 0<st.st_size<=MAX_BYTES:
            raise ValueError("Native access record is not a private regular file.")
        with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read(MAX_BYTES+1)
        after=os.fstat(fd);current=path.lstat()
        if len(raw)!=st.st_size or (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns) or (current.st_dev,current.st_ino)!=(st.st_dev,st.st_ino):
            raise ValueError("Native access record changed while reading.")
        def unique(pairs):
            obj={}
            for k,v in pairs:
                if k in obj:raise ValueError("Duplicate native access record key.")
                obj[k]=v
            return obj
        obj=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(obj,dict):raise ValueError("Malformed native access response.")
        return obj
    finally:os.close(fd)
def _write(path,obj):
    temp=path.with_name("."+path.name+"."+secrets.token_hex(8))
    fd=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:json.dump(obj,f,ensure_ascii=False);f.write("\n")
        os.replace(temp,path)
    finally:temp.unlink(missing_ok=True)
def _bounded(v,limit):
    if not isinstance(v,str) or len(v.encode("utf-16-le"))//2>limit or any(ord(c)<32 or 127<=ord(c)<160 for c in v):
        raise ValueError("Invalid native access text.")
    return v
def _validate_result(result):
    if not isinstance(result,dict) or not isinstance(result.get("whitelist_enabled"),bool):raise ValueError("Native whitelist state unavailable.")
    out={"whitelist_enabled":result["whitelist_enabled"],"whitelist":[],"blacklist":[],"bans":[]}
    for key in ("whitelist","blacklist","bans"):
        rows=result.get(key)
        if not isinstance(rows,list) or len(rows)>MAX_ROWS:raise ValueError("Native access list unavailable or too large.")
        seen=set()
        for row in rows:
            if not isinstance(row,dict):raise ValueError("Malformed native access row.")
            new={"id":_bounded(str(row.get("id","")),128),"name":_bounded(str(row.get("name") or ""),128)}
            if not new["id"] or new["id"] in seen:raise ValueError("Missing or repeated native access row ID.")
            seen.add(new["id"])
            if key=="bans":
                if type(row.get("active")) is not bool:raise ValueError("Native ban active state unavailable.")
                new.update(reason=_bounded(str(row.get("reason") or ""),1024),expires=_bounded(str(row.get("expires") or ""),128),active=row["active"])
            out[key].append(new)
    if isinstance(result.get("capabilities"),list):out["capabilities"]=[x for x in result["capabilities"] if x in OPS]
    for k in ("whitelist_complete","blacklist_complete","bans_complete"):
        out[k]=result.get(k) is True
    for k in ("next_whitelist_offset","next_blacklist_offset","next_ban_offset"):
        value=result.get(k)
        out[k]=value if type(value) is int and 0<=value<=1000000 else None
    for complete,next_offset in (("whitelist_complete","next_whitelist_offset"),("blacklist_complete","next_blacklist_offset"),("bans_complete","next_ban_offset")):
        if out[complete] and out[next_offset] is not None:raise ValueError("Inconsistent native list completeness.")
    lookup=result.get("lookup_user_id")
    if isinstance(lookup,str) and re.fullmatch(r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}",lookup):out["lookup_user_id"]=lookup
    return out
def request(profile,pid,operation="list",target="",reason="",duration_minutes=None,timeout=10.0,whitelist_offset=0,blacklist_offset=0,ban_offset=0,limit=128):
    """Return actual native operation receipt, or a precise unavailable status."""
    if profile.get("engine")!="ss14":
        return {"available":False,"reason":"This engine/fork has no verified native access-list adapter."}
    if not profile.get("admin_control"):
        return {"available":False,"reason":"Enable private native access control in the profile and restart a compatible server build."}
    if not pid:return {"available":False,"reason":"Server is stopped."}
    if operation not in OPS:raise ValueError("Unsupported access operation.")
    whitelist_offset=int(whitelist_offset);blacklist_offset=int(blacklist_offset);ban_offset=int(ban_offset);limit=int(limit)
    if not 0<=whitelist_offset<=1000000 or not 0<=blacklist_offset<=1000000 or not 0<=ban_offset<=1000000 or not 1<=limit<=256:raise ValueError("Invalid native list page.")
    target=_bounded(target.strip(),128);reason=_bounded(reason.strip(),512)
    if operation in ("whitelist_add","whitelist_remove","blacklist_add","blacklist_remove","ban","unban") and not target:raise ValueError("Choose a native account name or ID.")
    if operation=="ban" and not reason:raise ValueError("A native ban reason is required.")
    if operation=="unban" and not re.fullmatch(r"\d{1,10}",target):raise ValueError("Enter the exact numeric native ban ID.")
    if duration_minutes in ("",None):duration_minutes=None
    else:
        duration_minutes=int(duration_minutes)
        if not 1<=duration_minutes<=525600:raise ValueError("Ban duration must be positive (minutes); blank means permanent.")
    wire_target=target or None
    if operation in ("whitelist_enable","whitelist_disable"):wire_target=None
    wire_reason=reason if operation=="ban" else None
    if operation!="ban":duration_minutes=None
    try:root=_root(profile);start=_start(pid)
    except (OSError,ValueError) as e:return {"available":False,"reason":str(e)+". Restart the compatible server with private native management enabled."}
    try:
        ready=_read(root/READY);instance=ready.get("instance_id","")
        if ready.get("schema")!="station-console-access-ready.v1" or ready.get("pid")!=pid or not re.fullmatch(r"[0-9a-f]{32}",str(instance)):raise ValueError("No matching native access readiness marker.")
        when=datetime.datetime.fromisoformat(str(ready.get("generated_at_utc","")).replace("Z","+00:00"))
        if when.tzinfo is None or when<_birth(pid,start)-datetime.timedelta(seconds=2) or when>_now()+datetime.timedelta(seconds=1):raise ValueError("Native readiness predates this process.")
    except (OSError,ValueError,StopIteration) as e:return {"available":False,"reason":"Native access adapter not ready for this server: "+str(e)}
    nonce=secrets.token_hex(16);request_path=root/REQUEST;response_path=root/RESPONSE
    lockfd=os.open(root/".station-console-access.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        lockstat=os.fstat(lockfd)
        if not stat.S_ISREG(lockstat.st_mode) or lockstat.st_uid!=os.getuid() or lockstat.st_mode&0o077:raise ValueError("Private access lock unavailable.")
        try:fcntl.flock(lockfd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return {"available":False,"reason":"Another native access request is in progress."}
        if request_path.exists() or request_path.is_symlink():
            previous=_read(request_path)
            try:old=datetime.datetime.fromisoformat(previous.get("generated_at_utc","").replace("Z","+00:00"))
            except (TypeError,ValueError):raise ValueError("An unrecognized native access request is present.")
            if old.tzinfo is None:raise ValueError("Existing native request has no timezone.")
            if previous.get("pid")==pid and previous.get("instance_id")==instance and (_now()-old).total_seconds()<15:raise ValueError("A native access request is already pending.")
            if previous.get("schema")!="station-console-access-request.v1":raise ValueError("Unrecognized native request retained.")
            request_path.unlink()
        _write(request_path,{"schema":"station-console-access-request.v1","pid":pid,"instance_id":instance,"request_id":nonce,"generated_at_utc":_now().isoformat(),"operation":operation,"target":wire_target,"reason":wire_reason,"duration_minutes":duration_minutes,"whitelist_offset":whitelist_offset,"blacklist_offset":blacklist_offset,"ban_offset":ban_offset,"limit":limit})
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            if _start(pid)!=start:raise ValueError("Native server restarted during access request.")
            if response_path.exists():
                try:obj=_read(response_path)
                except (OSError,ValueError):obj={}
                if obj.get("schema")=="station-console-access-response.v1" and obj.get("pid")==pid and obj.get("instance_id")==instance and obj.get("request_id")==nonce:
                    when=datetime.datetime.fromisoformat(str(obj.get("generated_at_utc","")).replace("Z","+00:00"))
                    if when.tzinfo is None or not 0<=(_now()-when).total_seconds()<=15:raise ValueError("Stale native access response.")
                    if type(obj.get("ok")) is not bool:raise ValueError("Native response has no exact success flag.")
                    if not obj["ok"]:return {"available":True,"ok":False,"reason":_bounded(str(obj.get("error") or "Native request rejected."),1024)}
                    result=_validate_result(obj["result"])
                    if operation!="list":
                        mutation=obj["result"].get("mutation")
                        if not isinstance(mutation,dict) or mutation.get("verified") is not True or mutation.get("operation")!=operation or mutation.get("requested_target")!=wire_target or type(mutation.get("changed")) is not bool:
                            return {"available":True,"ok":False,"reason":"Native mutation lacked exact readback. Refresh lists before retrying; outcome is unknown."}
                        native_id=_bounded(str(mutation.get("native_id") or ""),128);outcome=mutation.get("outcome")
                        if operation in ("ban","unban"):valid_id=bool(re.fullmatch(r"[1-9][0-9]{0,9}",native_id)) and (operation!="unban" or native_id==target)
                        elif operation in ("whitelist_enable","whitelist_disable"):valid_id=native_id=="whitelist.enabled"
                        else:valid_id=bool(re.fullmatch(r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}",native_id))
                        expected_outcome="already-in-state" if not mutation["changed"] else "applied-runtime-only" if operation in ("whitelist_enable","whitelist_disable") else "applied"
                        if not valid_id or outcome!=expected_outcome:return {"available":True,"ok":False,"reason":"Native mutation ID/outcome invalid; refresh lists before retrying."}
                        result["mutation"]={"operation":operation,"requested_target":wire_target,"verified":True,"changed":mutation["changed"],"native_id":native_id,"outcome":outcome}
                    return {"available":True,"ok":True,**result}
            time.sleep(.15)
        # If no native consumer claimed our request, cancel only our file.
        # An already consumed request may have executed; report uncertainty.
        try:
            current=_read(request_path)
            if current.get("request_id")==nonce:request_path.unlink()
        except (OSError,ValueError):pass
        return {"available":False,"reason":"No matching native response. Adapter missing, stopped or busy; do not assume a mutation succeeded. Refresh actual lists before retrying."}
    finally:os.close(lockfd)

def ready(profile,pid):
    """Read only the native identity marker; do not issue a mailbox request."""
    if profile.get("engine")!="ss14" or not profile.get("admin_control") or not pid:return False
    try:
        root=_root(profile);start=_start(pid);marker=_read(root/READY)
        when=datetime.datetime.fromisoformat(str(marker.get("generated_at_utc","")).replace("Z","+00:00"))
        return bool(marker.get("schema")=="station-console-access-ready.v1" and marker.get("pid")==pid and re.fullmatch(r"[0-9a-f]{32}",str(marker.get("instance_id",""))) and when.tzinfo is not None and _birth(pid,start)-datetime.timedelta(seconds=2)<=when<=_now()+datetime.timedelta(seconds=1) and _start(pid)==start)
    except (OSError,ValueError,TypeError,StopIteration):return False
