#!/usr/bin/env python3
"""Local station save backups and recovery — Python standard library only.

The caller must stop the selected server and hold its management operation
throughout backup/restore. Only that profile's actual data directory is read.
No game launch, database repair, runtime copy, map/source change, or overwrite.
"""
from __future__ import annotations
import contextlib
import ctypes
import datetime
import errno
import fcntl
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import time
import uuid
from pathlib import Path, PurePosixPath

_SCHEMA="station-console-backup.v1"
_MAX_ENTRIES=150000
_MAX_FILE=64*1024**3
_MAX_TOTAL=256*1024**3
_MAX_META=64*1024**2
_MAX_DEPTH=64
_RESERVE=2*1024**3
_CHUNK=1024**2
_UID=os.getuid()
_HEX64=re.compile(r"^[a-f0-9]{64}$")
_ID=re.compile(r"^[a-f0-9]{32}$")
_DIR_FLAGS=os.O_RDONLY|os.O_DIRECTORY|getattr(os,"O_NOFOLLOW",0)|os.O_CLOEXEC
_FILE_FLAGS=os.O_RDONLY|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0)|os.O_CLOEXEC

def _need(ok,msg):
    if not ok:raise ValueError(msg)

def _within(path,parent):
    try:path.relative_to(parent);return True
    except ValueError:return False

def _abs(value):
    _need(isinstance(value,(str,Path)) and bool(str(value)),"path required")
    p=Path(value).expanduser().absolute()
    _need(".." not in p.parts and "\0" not in str(p),"redirected path")
    return p

def _owner(st):
    return st.st_uid==_UID and not st.st_mode&0o022 and not st.st_mode&(stat.S_ISUID|stat.S_ISGID)

def _dir(path):
    path=_abs(path)
    st=path.lstat()
    _need(path.resolve(strict=True)==path and stat.S_ISDIR(st.st_mode) and _owner(st),"directory must be owner-controlled, actual and not symlinked")
    return path

def _create_dir(path):
    path=_abs(path)
    # Create only under the nearest existing owner directory. Refuse
    # redirects/special files and do not chmod existing user paths.
    missing=[];base=path
    while not os.path.lexists(base):
        missing.append(base);base=base.parent
    _dir(base)
    for p in reversed(missing):
        p.mkdir(mode=0o700)
        _dir(p)
    return _dir(path)

def _profile(profile,require_data=True):
    _need(isinstance(profile,dict),"profile required")
    vals=[profile[k] for k in ("data","data_dir","data_path") if profile.get(k)]
    _need(bool(vals),"profile has no data directory")
    data=_abs(vals[0])
    if require_data or os.path.lexists(data):data=_dir(data)
    else:
        ancestor=data.parent
        while not os.path.lexists(ancestor):ancestor=ancestor.parent
        _dir(ancestor)
    _need(all(_abs(x)==data for x in vals),"ambiguous profile data directory")
    key=profile.get("key") or profile.get("id") or profile.get("profile_id")
    if key is not None:
        _need(isinstance(key,str) and 0<len(key)<=128 and not any(ord(c)<32 for c in key),"invalid profile key")
        scope="profile:"+key
    else:scope="data:"+str(data)
    token=hashlib.sha256(scope.encode()).hexdigest()[:32]
    name=profile.get("name") or "Station"
    _need(isinstance(name,str) and 0<len(name)<=128 and not any(ord(c)<32 or 127<=ord(c)<=159 or 0xd800<=ord(c)<=0xdfff for c in name),"invalid profile name")
    return data,token,name

def _label(value):
    if value is None or value=="":return "Manual backup"
    _need(isinstance(value,str) and 0<len(value)<=128 and not any(ord(c)<32 or 127<=ord(c)<=159 or 0xd800<=ord(c)<=0xdfff for c in value),"invalid backup label")
    return value

def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00","Z")

def _identity(st):
    return st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns

def _parts(rel):
    _need(isinstance(rel,str) and len(rel)<=4096 and "\0" not in rel and "\\" not in rel,"invalid relative backup path")
    p=PurePosixPath(rel)
    _need(not p.is_absolute() and p.as_posix()==rel and 0<len(p.parts)<=_MAX_DEPTH and
          all(x not in ("",".","..") and not any(ord(c)<32 or 0xd800<=ord(c)<=0xdfff for c in x) for x in p.parts),"invalid relative backup path")
    return p.parts

def _mount_id(fd):
    # st_dev alone misses same-filesystem bind mounts. Linux fdinfo gives
    # the actual mount identity for open directory/file descriptors.
    raw=Path("/proc/self/fdinfo/"+str(fd)).read_text()
    m=re.search(r"(?m)^mnt_id:\s+(\d+)$",raw)
    _need(m is not None,"mount identity unavailable")
    return int(m[1])

def _open_file(rootfd,rel):
    parts=_parts(rel)
    fd=os.dup(rootfd);mount=_mount_id(rootfd)
    try:
        for name in parts[:-1]:
            nxt=os.open(name,_DIR_FLAGS,dir_fd=fd)
            os.close(fd);fd=nxt
            _need(_owner(os.fstat(fd)) and _mount_id(fd)==mount,"nonowner or mounted ancestor in source tree")
        child=os.open(parts[-1],_FILE_FLAGS,dir_fd=fd)
        try:
            _need(_mount_id(child)==mount,"mounted file in source tree")
            return child
        except Exception:
            os.close(child);raise
    finally:os.close(fd)

def _scan(rootfd):
    """FD-relative nonfollowing walk; exact inventory excludes atime only."""
    rootst=os.fstat(rootfd)
    _need(stat.S_ISDIR(rootst.st_mode) and _owner(rootst),"source root changed")
    dev=rootst.st_dev;mount=_mount_id(rootfd);rows={};total=0
    def walk(fd,prefix,depth):
        nonlocal total
        _need(depth<=_MAX_DEPTH,"backup tree too deep")
        with os.scandir(fd) as entries:
            for entry in entries:
                name=entry.name
                rel="/".join((*prefix,name));_parts(rel)
                _need(rel not in rows and len(rows)<_MAX_ENTRIES,"backup entry count limit")
                st=os.stat(name,dir_fd=fd,follow_symlinks=False)
                _need(st.st_dev==dev and _owner(st),"foreign owner, unsafe permissions or mounted subtree")
                if stat.S_ISDIR(st.st_mode):
                    rows[rel]=("directory",_identity(st))
                    sub=os.open(name,_DIR_FLAGS,dir_fd=fd)
                    try:
                        _need(_identity(os.fstat(sub))==_identity(st) and _mount_id(sub)==mount,"directory changed or mounted while scanning")
                        walk(sub,(*prefix,name),depth+1)
                        _need(_identity(os.fstat(sub))==_identity(st),"directory changed while scanning")
                    finally:os.close(sub)
                else:
                    _need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and 0<=st.st_size<=_MAX_FILE,
                          "symlink, hardlink, special file or oversized file refused")
                    total+=st.st_size
                    _need(total<=_MAX_TOTAL,"backup size limit")
                    rows[rel]=("file",_identity(st))
                _need(_identity(os.stat(name,dir_fd=fd,follow_symlinks=False))==_identity(st),"source changed while scanning")
    # A new open file description for each inventory pass; scandir(fd)
    # must not reuse the root's directory iteration offset.
    scanfd=os.open(".",_DIR_FLAGS,dir_fd=rootfd)
    try:
        _need(_identity(os.fstat(scanfd))==_identity(rootst) and _mount_id(scanfd)==mount,"source root reopened differently")
        walk(scanfd,(),1)
    finally:os.close(scanfd)
    _need(_identity(os.fstat(rootfd))==_identity(rootst),"source root changed during scan")
    return rows,total,_identity(rootst)

def _safe_emit(emit,msg):
    if emit is not None:
        try:emit(msg)
        except Exception:pass

class _Progress:
    def __init__(self,emit,total,action):
        self.emit=emit;self.total=total;self.action=action;self.n=0;self.mark=0.;self.bytes_mark=0
    def add(self,n):
        self.n+=n;t=time.monotonic()
        if t-self.mark>=1.0 or self.n-self.bytes_mark>=128*1024**2:
            _safe_emit(self.emit,f"{self.action}: {self.n:,} / {self.total:,} bytes")
            self.mark=t;self.bytes_mark=self.n

def _hash_fd(fd,expected_size,progress=None,out=None):
    h=hashlib.sha256();n=0
    with os.fdopen(fd,"rb",closefd=False) as f:
        while True:
            b=f.read(_CHUNK)
            if not b:break
            n+=len(b)
            _need(n<=expected_size,"file expanded while copying")
            h.update(b)
            if out is not None:out.write(b)
            if progress is not None:progress.add(len(b))
    _need(n==expected_size,"file shrank while copying")
    return h.hexdigest()

def _space(path,total):
    _need(shutil.disk_usage(path).free>=total+_RESERVE,"insufficient free space plus 2 GiB reserve")

def _ordered(rows):
    return sorted(rows,key=lambda r:(len(PurePosixPath(r).parts),rows[r][0]!="directory",r))

def _copy_snapshot(rootfd,rows,dest,total,emit):
    """The exact preflight source inventory is rechecked file-by-file."""
    _space(dest.parent,total)
    dest.mkdir(mode=0o700)
    progress=_Progress(emit,total,"Copying backup")
    records=[]
    for rel in _ordered(rows):
        kind,identity=rows[rel];mode=stat.S_IMODE(identity[2]);size=identity[5];mtime=identity[6]
        path=dest.joinpath(*_parts(rel))
        row={"path":rel,"type":kind,"mode":mode,"mtime_ns":mtime}
        if kind=="directory":
            path.mkdir(mode=0o700)
        else:
            _need(shutil.disk_usage(dest).free>=size+_RESERVE,"disk space fell below reserve")
            fd=_open_file(rootfd,rel)
            try:
                _need(_identity(os.fstat(fd))==identity,"source file identity changed")
                outfd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
                with os.fdopen(outfd,"wb") as out:
                    digest=_hash_fd(fd,size,progress,out);out.flush();os.fsync(out.fileno())
                _need(_identity(os.fstat(fd))==identity,"source file changed while copying")
            finally:os.close(fd)
            row.update(size=size,sha256=digest)
            path.chmod(mode);os.utime(path,ns=(mtime,mtime),follow_symlinks=False)
        records.append(row)
    # Apply directory metadata last so nested creation cannot alter it.
    for row in reversed(records):
        if row["type"]=="directory":
            path=dest.joinpath(*_parts(row["path"]))
            path.chmod(row["mode"]);os.utime(path,ns=(row["mtime_ns"],row["mtime_ns"]),follow_symlinks=False)
    return sorted(records,key=lambda row:row["path"])

def _canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()

def _dup_free(pairs):
    out={}
    for k,v in pairs:
        _need(k not in out,"duplicate manifest field");out[k]=v
    return out

def _write_manifest(path,obj):
    raw=_canonical(obj)
    _need(len(raw)<=_MAX_META,"manifest too large")
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
    with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    return hashlib.sha256(raw).hexdigest()

def _read_manifest(path):
    fd=os.open(path,_FILE_FLAGS)
    try:
        st=os.fstat(fd)
        _need(stat.S_ISREG(st.st_mode) and _owner(st) and st.st_nlink==1 and 0<st.st_size<=_MAX_META,"manifest file unsafe")
        with os.fdopen(fd,"rb",closefd=False) as f:raw=f.read(_MAX_META+1)
        _need(len(raw)==st.st_size and _identity(os.fstat(fd))==_identity(st) and _identity(path.lstat())==_identity(st),"manifest changed")
        obj=json.loads(raw,object_pairs_hook=_dup_free)
        _need(isinstance(obj,dict) and _canonical(obj)==raw,"invalid canonical manifest")
        return obj,hashlib.sha256(raw).hexdigest()
    finally:os.close(fd)

def _validate_manifest(obj,token,bid):
    _need(obj.get("schema")==_SCHEMA and obj.get("backup_id")==bid and obj.get("profile_token")==token and
          obj.get("status")=="complete","backup ID or profile scope mismatch")
    _need(_ID.fullmatch(bid) and isinstance(obj.get("source_data"),str) and Path(obj["source_data"]).is_absolute(),"invalid source metadata")
    _label(obj["label"]);_label(obj["profile_name"])
    created=datetime.datetime.fromisoformat(obj["created_at_utc"].replace("Z","+00:00"))
    _need(created.utcoffset()==datetime.timedelta(0),"invalid backup creation UTC")
    rows=obj["entries"]
    _need(isinstance(rows,list) and len(rows)<=_MAX_ENTRIES,"manifest entry limit")
    paths={};total=0;files=dirs=0
    def mode(m):
        _need(type(m) is int and 0<=m<=0o777 and not m&0o022,"unsafe recorded mode")
    def mtime(ns):
        _need(type(ns) is int and 0<=ns<=2**63-1,"invalid recorded modification time")
    mode(obj["root_mode"]);mtime(obj["root_mtime_ns"])
    for row in rows:
        _need(isinstance(row,dict),"invalid manifest entry")
        rel=row["path"];parts=_parts(rel)
        _need(rel not in paths and row.get("type") in ("directory","file"),"duplicate or invalid entry")
        mode(row["mode"]);mtime(row["mtime_ns"])
        if row["type"]=="file":
            _need(set(row)=={"path","type","mode","mtime_ns","size","sha256"} and type(row["size"]) is int and
                  0<=row["size"]<=_MAX_FILE and isinstance(row["sha256"],str) and _HEX64.fullmatch(row["sha256"]),"invalid file receipt")
            total+=row["size"];files+=1
            _need(total<=_MAX_TOTAL,"manifest size limit")
        else:
            _need(set(row)=={"path","type","mode","mtime_ns"},"invalid directory receipt")
            dirs+=1
        paths[rel]=row
    for rel,row in paths.items():
        parent=PurePosixPath(rel).parent
        if str(parent)!=".":_need(str(parent) in paths and paths[str(parent)]["type"]=="directory","missing directory receipt")
    _need(obj.get("size_bytes")==total and obj.get("file_count")==files and obj.get("directory_count")==dirs and
          isinstance(obj.get("entries_sha256"),str) and hashlib.sha256(_canonical(rows)).hexdigest()==obj["entries_sha256"],
          "backup totals or manifest entry digest mismatch")
    return paths,total

def _verify_data(data,paths,total,emit,action="Verifying backup"):
    fd=os.open(data,_DIR_FLAGS)
    try:
        inv,actual,_=_scan(fd)
        _need(actual==total and set(inv)==set(paths),"backup file inventory or size differs")
        progress=_Progress(emit,total,action)
        for rel,row in paths.items():
            kind,identity=inv[rel]
            _need(kind==row["type"] and stat.S_IMODE(identity[2])==row["mode"] and identity[6]==row["mtime_ns"],
                  "backup file type or preserved metadata differs")
            if kind=="directory":continue
            _need(identity[5]==row["size"],"backup file size differs")
            child=_open_file(fd,rel)
            try:
                _need(_identity(os.fstat(child))==identity,"backup file changed")
                _need(_hash_fd(child,row["size"],progress)==row["sha256"],"backup checksum mismatch")
                _need(_identity(os.fstat(child))==identity,"backup file changed")
            finally:os.close(child)
        final,final_total,_=_scan(fd)
        _need(final==inv and final_total==actual,"backup tree changed while verifying")
        return inv
    finally:os.close(fd)

def _rename_new(src,dst):
    """Atomic non-overwriting publication. Linux renameat2, no unsafe fallback."""
    libc=ctypes.CDLL(None,use_errno=True)
    method=getattr(libc,"renameat2",None)
    _need(method is not None,"atomic no-overwrite publication is unavailable")
    method.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
    method.restype=ctypes.c_int
    if method(-100,os.fsencode(src),-100,os.fsencode(dst),1)!=0:
        code=ctypes.get_errno()
        raise OSError(code,os.strerror(code),str(dst))
    # Parent directory sync: publication is local durable metadata.
    fd=os.open(dst.parent,_DIR_FLAGS)
    try:os.fsync(fd)
    finally:os.close(fd)

def _sync_dirs(root):
    # All files are fsynced individually. Persist directory entries
    # before the single atomic rename.
    for folder,dirs,files in os.walk(root,topdown=False,followlinks=False):
        fd=os.open(folder,_DIR_FLAGS)
        try:os.fsync(fd)
        finally:os.close(fd)

@contextlib.contextmanager
def _lock(folder):
    path=folder/".station-backup.lock"
    fd=os.open(path,os.O_CREAT|os.O_RDWR|os.O_NONBLOCK|getattr(os,"O_NOFOLLOW",0),0o600)
    try:
        st=os.fstat(fd)
        _need(stat.S_ISREG(st.st_mode) and st.st_uid==_UID and st.st_nlink==1 and not st.st_mode&0o077,"unsafe backup lock")
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def _clean_temp(path):
    # Delete only our uniquely created staging directory, never a source,
    # backup or published restore. If recovery path changes, leave it.
    try:
        if path.exists() and not path.is_symlink() and _dir(path)==path and shutil.rmtree.avoids_symlink_attacks:
            # Saved directories can be read-only; only our incomplete
            # staging private tree can be made traversable for cleanup.
            for folder,dirs,files in os.walk(path,topdown=True,followlinks=False):
                q=Path(folder)
                if _within(q,path) and not q.is_symlink() and q.stat().st_uid==_UID:q.chmod(0o700)
            shutil.rmtree(path)
    except (OSError,ValueError):pass

def _summary(obj,digest,path):
    return {"id":obj["backup_id"],"backup_id":obj["backup_id"],"label":obj["label"],
            "created":obj["created_at_utc"],"created_at_utc":obj["created_at_utc"],
            "size_bytes":obj["size_bytes"],"size":obj["size_bytes"],"file_count":obj["file_count"],
            "directory_count":obj["directory_count"],"source_data":obj["source_data"],
            "profile_name":obj["profile_name"],"manifest_sha256":digest,"path":str(path),"status":"complete"}

def backup(profile,root,label,emit=None):
    _need(_UID!=0,"run as desktop owner, not root")
    data,token,name=_profile(profile);label=_label(label)
    root=_abs(root)
    _need(not _within(root,data) and not _within(data,root),"backup root and live data must be separate")
    root=_create_dir(root);folder=_create_dir(root/token)
    with _lock(folder):
        rootfd=os.open(data,_DIR_FLAGS)
        temp=None
        try:
            inv,total,identity=_scan(rootfd)
            _space(folder,total)
            bid=uuid.uuid4().hex
            final=folder/bid
            _need(not os.path.lexists(final),"backup ID collision")
            temp=Path(tempfile.mkdtemp(prefix=".staging-",dir=folder))
            _safe_emit(emit,f"Backing up {len(inv):,} entries, {total:,} bytes")
            entries=_copy_snapshot(rootfd,inv,temp/"data",total,emit)
            again,actual,same=_scan(rootfd)
            _need(again==inv and total==actual and same==identity and _identity(data.lstat())==identity,
                  "live data changed during backup; stop the server and retry")
            obj={"schema":_SCHEMA,"status":"complete","backup_id":bid,"profile_token":token,"profile_name":name,
                 "source_data":str(data),"label":label,"created_at_utc":_now(),"file_count":sum(x["type"]=="file" for x in entries),
                 "directory_count":sum(x["type"]=="directory" for x in entries),"size_bytes":total,
                 "root_mode":stat.S_IMODE(identity[2]),"root_mtime_ns":identity[6],
                 "entries":entries,"entries_sha256":hashlib.sha256(_canonical(entries)).hexdigest()}
            paths,_=_validate_manifest(obj,token,bid)
            _verify_data(temp/"data",paths,total,emit)
            # Preserve source root metadata in manifest; backup data root
            # itself stays private. Recheck source inventory after readback.
            last,actual,same=_scan(rootfd)
            _need(last==inv and total==actual and same==identity and _identity(data.lstat())==identity,
                  "live data changed before backup publication")
            digest=_write_manifest(temp/"manifest.json",obj)
            _sync_dirs(temp)
            _rename_new(temp,final);temp=None
            _safe_emit(emit,f"Backup verified: {total:,} bytes, {obj['file_count']:,} files")
            return _summary(obj,digest,final)
        finally:
            os.close(rootfd)
            if temp is not None:_clean_temp(temp)

def list_backups(root,profile):
    data,token,name=_profile(profile,require_data=False)
    root=_abs(root);folder=root/token
    if not os.path.lexists(folder):return []
    _dir(root);_dir(folder)
    try:pins=_read_pins(folder,token)
    except (OSError,ValueError,KeyError,TypeError):pins=None
    out=[]
    for p in folder.iterdir():
        if not _ID.fullmatch(p.name):continue
        try:
            _dir(p);_dir(p/"data")
            obj,digest=_read_manifest(p/"manifest.json")
            _validate_manifest(obj,token,p.name)
            row=_summary(obj,digest,p);row["pinned"]=None if pins is None else p.name in pins
            out.append(row)
        except (OSError,ValueError,KeyError,TypeError,OverflowError,UnicodeError):
            # Never expose malformed/unfinished backup as restorable.
            continue
    return sorted(out,key=lambda row:(row["created_at_utc"],row["id"]),reverse=True)

def restore(profile,root,backup_id,destination,emit=None):
    _need(_UID!=0,"run as desktop owner, not root")
    data,token,name=_profile(profile,require_data=False)
    _need(isinstance(backup_id,str) and _ID.fullmatch(backup_id),"invalid backup ID")
    root=_dir(root);folder=_dir(root/token);chosen=_dir(folder/backup_id)
    destination=_abs(destination)
    _need(not os.path.lexists(destination),"restore destination already exists")
    parent=_dir(destination.parent)
    _need(not _within(destination,data) and not _within(data,destination) and not _within(destination,root) and
          not _within(root,destination),"restore destination overlaps original save or backup archive")
    if profile.get("runtime"):
        runtime=_abs(profile["runtime"])
        # An immediate new data-* sibling is allowed; never restore into
        # source, maps, SDK, build, configs or any existing runtime subtree.
        if _within(destination,runtime):
            _need(destination.parent==runtime and destination.name.lower().startswith("data"),"restore destination would modify runtime source/output")
    with _lock(folder):
        obj,digest=_read_manifest(chosen/"manifest.json")
        paths,total=_validate_manifest(obj,token,backup_id)
        source=_dir(chosen/"data")
        _space(parent,total)
        _safe_emit(emit,"Verifying source backup before recovery")
        inv=_verify_data(source,paths,total,emit)
        fd=os.open(source,_DIR_FLAGS);temp=None
        try:
            again,actual,identity=_scan(fd)
            _need(again==inv and actual==total,"backup changed after verification")
            temp=Path(tempfile.mkdtemp(prefix=".station-restore-",dir=parent))
            # Use the same exact fd-relative copying path, then restore the
            # manifest metadata (rather than trusting altered backup perms).
            records=_copy_snapshot(fd,inv,temp/"data",total,emit)
            for row in records:
                expected=paths[row["path"]]
                _need(row["type"]==expected["type"] and (row["type"]=="directory" or
                    row["size"]==expected["size"] and row["sha256"]==expected["sha256"]),"backup changed during recovery")
            restored=temp/"data"
            for rel,row in sorted(paths.items(),key=lambda pair:len(PurePosixPath(pair[0]).parts),reverse=True):
                p=restored.joinpath(*_parts(rel))
                p.chmod(row["mode"]);os.utime(p,ns=(row["mtime_ns"],row["mtime_ns"]),follow_symlinks=False)
            _verify_data(restored,paths,total,emit,"Verifying restored copy")
            last,actual,same=_scan(fd)
            _need(last==inv and actual==total and same==identity and _identity(source.lstat())==identity,
                  "backup changed before recovery publication")
            latest,latest_digest=_read_manifest(chosen/"manifest.json")
            _need(latest_digest==digest and latest==obj,"backup manifest changed")
            restored.chmod(obj["root_mode"]);os.utime(restored,ns=(obj["root_mtime_ns"],obj["root_mtime_ns"]),follow_symlinks=False)
            _sync_dirs(restored)
            _need(_dir(parent)==parent and not os.path.lexists(destination),"restore destination appeared")
            _rename_new(restored,destination)
            _safe_emit(emit,f"Restored verified copy to {destination}; original save unchanged")
            return {"status":"restored","id":backup_id,"backup_id":backup_id,"destination":str(destination),
                    "data_dir":str(destination),"size_bytes":total,"file_count":obj["file_count"],"manifest_sha256":digest}
        finally:
            os.close(fd)
            if temp is not None:_clean_temp(temp)

# ----- Owner-selected backup inventory, pinning and retention -----
_PINS_SCHEMA="station-console-backup-pins.v1"
_PLAN_SCHEMA="station-console-backup-retention-plan.v1"

def _profile_folder(root,profile,required=True):
    data,token,name=_profile(profile,require_data=False)
    root=_abs(root)
    _need(not _within(root,data) and not _within(data,root),"backup root and live data must be separate")
    folder=root/token
    if required or os.path.lexists(folder):
        _dir(root);_dir(folder)
    return data,token,name,root,folder

def _read_pins(folder,token):
    p=folder/".retention-pins.json"
    if not os.path.lexists(p):return set()
    obj,_=_read_manifest(p)
    _need(set(obj)=={"schema","profile_token","pins"} and obj["schema"]==_PINS_SCHEMA and obj["profile_token"]==token,
          "backup pin ledger scope invalid")
    pins=obj["pins"]
    _need(isinstance(pins,list) and len(pins)<=_MAX_ENTRIES and all(isinstance(x,str) and _ID.fullmatch(x) for x in pins) and
          len(set(pins))==len(pins),"backup pin ledger invalid")
    return set(pins)

def _write_pins(folder,token,pins):
    obj={"schema":_PINS_SCHEMA,"profile_token":token,"pins":sorted(pins)}
    # This index is the only intentionally replaced metadata. Backup
    # manifests and data are never edited by pin/unpin.
    temp=folder/(".retention-pins-"+uuid.uuid4().hex+".tmp")
    final=folder/".retention-pins.json"
    try:
        _write_manifest(temp,obj)
        if os.path.lexists(final):_read_pins(folder,token)
        os.replace(temp,final)
        fd=os.open(folder,_DIR_FLAGS)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        try:
            if temp.is_file() and not temp.is_symlink() and temp.stat().st_uid==_UID:temp.unlink()
        except OSError:pass

def _read_named(folder,token,bid):
    _need(isinstance(bid,str) and _ID.fullmatch(bid),"invalid backup ID")
    chosen=_dir(folder/bid)
    # An unrelated file beside the expected data+manifest is not
    # acknowledged backup custody; verify/retire only this exact layout.
    _need({p.name for p in chosen.iterdir()}=={"data","manifest.json"},"backup directory has unacknowledged content")
    obj,digest=_read_manifest(chosen/"manifest.json")
    paths,total=_validate_manifest(obj,token,bid)
    source=_dir(chosen/"data")
    return chosen,source,obj,digest,paths,total

@contextlib.contextmanager
def _verification_lock(folder):
    # Read-only verification: do not create even a lock file.
    try:fd=os.open(folder/".station-backup.lock",os.O_RDONLY|getattr(os,"O_NOFOLLOW",0)|os.O_NONBLOCK)
    except FileNotFoundError:
        yield;return
    try:
        st=os.fstat(fd)
        _need(stat.S_ISREG(st.st_mode) and st.st_uid==_UID and st.st_nlink==1 and not st.st_mode&0o077,"unsafe backup lock")
        fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def verify_backup(profile,root,backup_id,emit=None):
    """Read-only full content verification for one exact profile backup."""
    data,token,name,root,folder=_profile_folder(root,profile)
    # Internal owner lock serializes source readback with retention/apply.
    # No backup data or manifest is changed.
    with _verification_lock(folder):
        chosen,source,obj,digest,paths,total=_read_named(folder,token,backup_id)
        before=_identity(chosen.lstat())
        _safe_emit(emit,f"Verifying {obj['file_count']:,} files ({total:,} bytes)")
        _verify_data(source,paths,total,emit,"Verifying selected backup")
        final,final_digest=_read_manifest(chosen/"manifest.json")
        _need(final==obj and final_digest==digest and _identity(chosen.lstat())==before and
              {p.name for p in chosen.iterdir()}=={"data","manifest.json"},"selected backup changed while verifying")
        out=_summary(obj,digest,chosen)
        out["status"]="verified";out["verified_at_utc"]=_now();out["verified"]=True
        _safe_emit(emit,"Selected backup fully verified")
        return out

def _capacity(root):
    base=root
    while not os.path.lexists(base):base=base.parent
    _dir(base)
    disk=shutil.disk_usage(base)
    return {"filesystem_total_bytes":disk.total,"filesystem_used_bytes":disk.used,
            "filesystem_free_bytes":disk.free,"filesystem_path":str(base)}

def _inventory(root,profile):
    data,token,name,root,folder=_profile_folder(root,profile,required=False)
    rows=[];unknown=[];pins=set()
    if folder.is_dir():
        pins=_read_pins(folder,token)
        for chosen in folder.iterdir():
            if not _ID.fullmatch(chosen.name):continue
            try:
                path,source,obj,digest,entries,total=_read_named(folder,token,chosen.name)
                row=_summary(obj,digest,path);row["pinned"]=chosen.name in pins
                rows.append(row)
            except (OSError,ValueError,TypeError,KeyError,OverflowError,UnicodeError):
                unknown.append({"id":chosen.name,"path":str(chosen),"reason":"Unacknowledged or invalid backup; retained"})
    rows.sort(key=lambda row:(row["created_at_utc"],row["id"]),reverse=True)
    unknown.sort(key=lambda row:row["id"])
    live_ids={r["id"] for r in rows}
    return {"profile_token":token,"profile_name":name,"backups":rows,"backup_count":len(rows),
            "logical_backup_bytes":sum(x["size_bytes"] for x in rows),"pinned_count":sum(x["pinned"] for x in rows),
            "stale_pins":sorted(pins-live_ids),"unknown":unknown,**_capacity(root)}

def backup_inventory(root,profile):
    """Read-only acknowledged backup metadata and actual disk capacity."""
    return _inventory(root,profile)

def pin_backup(root,profile,backup_id,pinned=True):
    """One explicit manual pin/unpin. Does not mutate backup bytes."""
    _need(_UID!=0 and type(pinned) is bool,"owner operation and explicit pin value required")
    data,token,name,root,folder=_profile_folder(root,profile)
    with _lock(folder):
        chosen,source,obj,digest,paths,total=_read_named(folder,token,backup_id)
        pins=_read_pins(folder,token)
        if pinned:pins.add(backup_id)
        else:pins.discard(backup_id)
        _write_pins(folder,token,pins)
        _need((backup_id in _read_pins(folder,token))==pinned,"backup pin publication unconfirmed")
        return {"status":"pinned" if pinned else "unpinned","id":backup_id,"backup_id":backup_id,"pinned":pinned}

def _retention_plan(root,profile,keep_newest):
    _need(type(keep_newest) is int and 1<=keep_newest<=1000,"retain at least one newest backup")
    inventory=_inventory(root,profile)
    protected=[];candidates=[]
    # Bind exact ordered list, manifest hashes and pin state into plan.
    # Size/free-space changes outside backups do not invalidate a plan.
    lineage=[]
    for i,row in enumerate(inventory["backups"]):
        witness={"id":row["id"],"manifest_sha256":row["manifest_sha256"],"size_bytes":row["size_bytes"],
                 "created_at_utc":row["created_at_utc"],"pinned":row["pinned"]}
        lineage.append(witness)
        item={**witness,"label":row["label"]}
        reasons=[]
        if i<keep_newest:reasons.append("newest retained checkpoint")
        if row["pinned"]:reasons.append("manually pinned")
        if reasons:protected.append({**item,"reasons":reasons})
        else:candidates.append(item)
    binding={"schema":_PLAN_SCHEMA,"profile_token":inventory["profile_token"],"keep_newest":keep_newest,
             "lineage":lineage,"unknown_ids":[x["id"] for x in inventory["unknown"]],"stale_pins":inventory["stale_pins"]}
    plan_id=hashlib.sha256(_canonical(binding)).hexdigest()
    return {"schema":_PLAN_SCHEMA,"profile_token":inventory["profile_token"],"keep_newest":keep_newest,"plan_id":plan_id,
            "protected":protected,"candidates":candidates,"unknown":inventory["unknown"],
            "candidate_bytes":sum(x["size_bytes"] for x in candidates),
            "filesystem_total_bytes":inventory["filesystem_total_bytes"],"filesystem_free_bytes":inventory["filesystem_free_bytes"]}

def retention_preview(root,profile,keep_newest=3):
    """Read-only plan. Merely previewing never selects or deletes anything."""
    return _retention_plan(root,profile,keep_newest)

def _delete_exact_backup(chosen,source,obj,digest,folder,plan_id,emit):
    """Delete only a fully acknowledged backup directory after atomic
    staging. Failure is retained as partial/held, never reported complete.
    The original profile save and unselected backup directories stay intact.
    """
    before=_identity(chosen.lstat())
    _need(_dir(chosen)==chosen and chosen.parent==folder and chosen.name==obj["backup_id"] and
          {p.name for p in chosen.iterdir()}=={"data","manifest.json"},"backup custody changed before retention")
    receipt_dir=_create_dir(folder/".retention-receipts")
    request=uuid.uuid4().hex
    staged=folder/(".retention-delete-"+request)
    receipt=receipt_dir/(request+".intent.json")
    intent={"schema":"station-console-backup-retention-receipt.v1","status":"intent","request_id":request,
            "plan_id":plan_id,"backup_id":obj["backup_id"],"manifest_sha256":digest,"source":str(chosen),
            "staging":str(staged),"size_bytes":obj["size_bytes"],"created_at_utc":_now()}
    _write_manifest(receipt,intent)
    _need(shutil.rmtree.avoids_symlink_attacks,"safe fd-based backup deletion unavailable")
    # Exact backup path becomes an owner-local private staging path; no
    # fallback copy+delete. A later failure leaves the staging path for review.
    _rename_new(chosen,staged)
    try:
        st=staged.lstat()
        _need((st.st_dev,st.st_ino)==(before[0],before[1]) and _dir(staged)==staged and
              {p.name for p in staged.iterdir()}=={"data","manifest.json"},"retention staging identity differs")
        again,again_digest=_read_manifest(staged/"manifest.json")
        _need(again==obj and again_digest==digest,"retention staging manifest differs")
        paths,total=_validate_manifest(again,obj["profile_token"],obj["backup_id"])
        _verify_data(staged/"data",paths,total,emit,"Checking exact staged backup")
        _need({p.name for p in staged.iterdir()}=={"data","manifest.json"},"retention staging acquired unacknowledged files")
        # Backup files may retain read-only original mode. Only the exact
        # staged backup directory (not a live source or another backup)
        # is made traversable/writable for removal.
        for path,dirs,files in os.walk(staged,topdown=True,followlinks=False,onerror=lambda e: (_ for _ in ()).throw(e)):
            p=Path(path)
            _need(_within(p,staged) and not p.is_symlink() and _owner(p.lstat()),"unsafe staged directory")
            p.chmod(0o700)
        shutil.rmtree(staged)
        _need(not os.path.lexists(staged),"backup staged deletion not complete")
        terminal={**intent,"status":"removed","completed_at_utc":_now()}
        _write_manifest(receipt_dir/(request+".removed.json"),terminal)
        _safe_emit(emit,"Removed acknowledged backup "+obj["backup_id"])
        return {"id":obj["backup_id"],"backup_id":obj["backup_id"],"size_bytes":obj["size_bytes"],
                "manifest_sha256":digest,"receipt":str(receipt_dir/(request+".removed.json"))}
    except Exception:
        # Partial deletion is never reversed as though this were a complete
        # verified backup. Keep remaining staging evidence/intent.
        _safe_emit(emit,"Retention held for "+obj["backup_id"]+"; inspect "+str(receipt))
        raise

def retention_apply(root,profile,plan_id,backup_ids,keep_newest=3,emit=None):
    """Explicitly acknowledged selected backup IDs only.

    A changed inventory/pin/manifest invalidates the preview; never silently
    broaden an acknowledged list, delete current/newest/pinned data, or run
    periodic cleanup automatically.
    """
    _need(_UID!=0 and isinstance(plan_id,str) and _HEX64.fullmatch(plan_id),"explicit owner retention plan required")
    _need(isinstance(backup_ids,(tuple,list)) and 0<len(backup_ids)<=_MAX_ENTRIES and
          all(isinstance(x,str) and _ID.fullmatch(x) for x in backup_ids) and
          len(set(backup_ids))==len(backup_ids),"explicit unique backup IDs required")
    data,token,name,root,folder=_profile_folder(root,profile)
    result={"removed":[],"held":[],"bytes_freed":0,"observed_free_delta":0,"removed_logical_bytes":0,"plan_id":plan_id}
    before_free=shutil.disk_usage(root).free
    with _lock(folder):
        plan=_retention_plan(root,profile,keep_newest)
        _need(plan["plan_id"]==plan_id,"backup inventory or pins changed; refresh retention preview")
        eligible={x["id"]:x for x in plan["candidates"]}
        _need(all(x in eligible for x in backup_ids),"selection includes protected or unacknowledged backup")
        # Verify all explicitly selected backups before the first deletion.
        # An invalid extra file, changed checksum, symlink or stale plan
        # leaves every selected backup untouched.
        reviewed=[]
        for bid in backup_ids:
            chosen,source,obj,digest,paths,total=_read_named(folder,token,bid)
            _need(digest==eligible[bid]["manifest_sha256"] and not _within(chosen,data) and not _within(data,chosen),
                  "selected backup no longer matches acknowledged lineage")
            _safe_emit(emit,f"Verifying selected backup {bid} before retention")
            _verify_data(source,paths,total,emit,"Checking deletion candidate")
            reviewed.append((chosen,source,obj,digest,paths,total))
        _need(_retention_plan(root,profile,keep_newest)["plan_id"]==plan_id,"backup inventory changed during retention review")
        # Retire selected candidates oldest first; protect newest+pins on
        # every step, even if another process changes external metadata.
        reviewed.sort(key=lambda row:(row[2]["created_at_utc"],row[2]["backup_id"]))
        for chosen,source,obj,digest,paths,total in reviewed:
            bid=obj["backup_id"]
            try:
                current=_retention_plan(root,profile,keep_newest)
                exact=next((x for x in current["candidates"] if x["id"]==bid),None)
                _need(exact is not None and exact["manifest_sha256"]==digest,"backup became protected or changed")
                ck,cs,co,ch,cp,ct=_read_named(folder,token,bid)
                _need((ck,cs,ch,ct)==(chosen,source,digest,total),"backup path or manifest changed")
                # Native data readback again immediately before deletion.
                _verify_data(cs,cp,ct,emit,"Rechecking selected backup")
                current=_retention_plan(root,profile,keep_newest)
                _need(any(x["id"]==bid and x["manifest_sha256"]==digest for x in current["candidates"]),
                      "backup became protected during retention")
                removed=_delete_exact_backup(ck,cs,co,ch,folder,plan_id,emit)
                result["removed"].append(removed);result["removed_logical_bytes"]+=total
            except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
                result["held"].append({"id":bid,"reason":str(e)})
                # Stop the acknowledged batch on ambiguity, preserving
                # all remaining planned backups.
                break
    result["observed_free_delta"]=shutil.disk_usage(root).free-before_free
    result["bytes_freed"]=max(0,result["observed_free_delta"])
    result["status"]="complete" if len(result["removed"])==len(backup_ids) else "held"
    return result

# Alias usable by integrations that prefer verb-first naming.
apply_retention=retention_apply
