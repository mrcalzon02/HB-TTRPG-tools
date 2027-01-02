"""Typed private SS14 operator mailbox consumer. No arbitrary console commands."""
import datetime,fcntl,json,math,os,re,stat,time,uuid
from pathlib import Path
from station_access import _read,_write,_start,_birth,_now

SCHEMA="station-console-operator.v1"
OPS={"announce","pause-lobby","resume-lobby"}

def directory(profile):
    p=Path(profile["data"]).expanduser().absolute()/".station-console-operator";st=p.lstat()
    if p.resolve()!=p or not stat.S_ISDIR(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077:raise ValueError("Private native operator directory unavailable.")
    return p

def _when(v):
    at=datetime.datetime.fromisoformat(str(v).replace("Z","+00:00"))
    if at.tzinfo is None:raise ValueError("Native timezone missing.")
    return at

def unavailable(reason):return {"available":False,"reason":str(reason)}

def status(profile,pid):
    if profile.get("engine")!="ss14" or not profile.get("operator_control"):
        return unavailable("Enable private native operator controls on a compatible SS14 server.")
    if not pid:return unavailable("Server stopped.")
    try:
        start=_start(pid);p=directory(profile);data=_read(p/"status.json");born=_birth(pid,start);now=_now()
        if data.get("schema")!=SCHEMA or data.get("pid")!=pid or not re.fullmatch(r"[0-9a-f]{32}",str(data.get("boot_nonce",""))):raise ValueError("Native status identity mismatch.")
        at=_when(data.get("generated_at_utc"))
        if at<born-datetime.timedelta(seconds=2) or not 0<=(now-at).total_seconds()<=5:raise ValueError("Native operator status stale.")
        tick=data.get("observed_ticks_per_second")
        if type(tick) not in (int,float) or not math.isfinite(tick) or not 0<=tick<=1e6:tick=None
        if _start(pid)!=start:raise ValueError("Native server changed while reading.")
        return {"available":True,"pid":pid,"boot_nonce":data["boot_nonce"],"round_id":data.get("round_id"),"run_level":data.get("run_level"),"default_map_id":data.get("default_map_id"),"lobby_paused":data.get("lobby_paused"),"founder_admission_held":data.get("founder_admission_held"),"request_held":data.get("request_held"),"observed_ticks_per_second":tick,"target_ticks_per_second":data.get("target_ticks_per_second"),"capabilities":[x for x in data.get("capabilities",[]) if x in OPS|{"status"}],"unavailable":data.get("unavailable",[]),"generated_at_utc":data.get("generated_at_utc")}
    except (OSError,ValueError,TypeError,KeyError,StopIteration):return unavailable("No fresh native operator status for this process; a compatible opt-in server build is required.")

def request(profile,pid,operation,message=None,confirm=False,timeout=10):
    if operation not in OPS:raise ValueError("Unsupported typed native operator action.")
    current=status(profile,pid)
    if not current.get("available"):return current
    if operation not in current.get("capabilities",[]):return unavailable("The actual native adapter does not expose that action.")
    if current.get("request_held"):return unavailable("Native operator mailbox held; reconcile before retrying.")
    if operation=="announce":
        if not isinstance(message,str) or not message.strip() or len(message.encode("utf-16-le"))//2>512 or any(ord(c)<32 or 127<=ord(c)<160 for c in message):raise ValueError("Announcement must be 1–512 characters, single-line and control-free.")
    else:message=None
    if operation in ("pause-lobby","resume-lobby") and (current.get("run_level")!="PreRoundLobby" or current.get("founder_admission_held")):
        return unavailable("Native pre-round lobby must be active and not held.")
    p=directory(profile);start=_start(pid);nonce=str(uuid.uuid4());req=p/"request.json";resp=p/"response.json"
    fd=os.open(p/".manager.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        st=os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077:raise ValueError("Unsafe operator lock.")
        try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return unavailable("An operator request is in progress.")
        if req.exists() or req.is_symlink() or (p/"processing.json").exists():
            return unavailable("A prior native operator request is pending/held. Do not replay.")
        timestamp=_now().strftime("%Y-%m-%dT%H:%M:%S.%f")+"0+00:00"
        _write(req,{"schema":SCHEMA,"pid":pid,"boot_nonce":current["boot_nonce"],"request_id":nonce,"issued_at_utc":timestamp,"operation":operation,"message":message,"confirm":bool(confirm)})
        deadline=time.monotonic()+timeout
        while time.monotonic()<deadline:
            if _start(pid)!=start:return unavailable("Server restarted; operation outcome unknown.")
            if resp.is_file():
                try:r=_read(resp)
                except (OSError,ValueError):r={}
                if r.get("schema")==SCHEMA and r.get("pid")==pid and r.get("boot_nonce")==current["boot_nonce"] and r.get("request_id")==nonce and r.get("operation")==operation:
                    if not 0<=(_now()-_when(r.get("generated_at_utc"))).total_seconds()<=30:return unavailable("Stale native operator receipt; outcome unknown.")
                    result=r.get("status")
                    if result not in ("applied","dispatched","rejected","error"):return unavailable("Invalid native result; outcome unknown.")
                    return {"available":True,"ok":result in ("applied","dispatched"),"status":result,"message":str(r.get("detail",""))[:1024],"round_id":r.get("round_id"),"run_level":r.get("run_level")}
            time.sleep(.2)
        try:
            if _read(req).get("request_id")==nonce:req.unlink()
        except (OSError,ValueError):pass
        return unavailable("No matching native terminal receipt; do not retry automatically.")
    finally:os.close(fd)
