#!/usr/bin/env python3
"""Offline disposable-directory qualification of station_backups.

Nothing here uses existing station paths, starts servers, or installs code.
The small reserve override applies only to this isolated fixture, not to the
production 2 GiB free-space policy.
"""
import hashlib
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import station_backups as backups


def census(root):
    """Independent content+mode+mtime readback, ignoring atime."""
    rows={}
    for p in [root,*sorted(root.rglob("*"))]:
        st=p.lstat()
        rel="." if p==root else p.relative_to(root).as_posix()
        if p.is_dir() and not p.is_symlink():
            rows[rel]=("dir",stat.S_IMODE(st.st_mode),st.st_mtime_ns)
        elif p.is_file() and not p.is_symlink():
            rows[rel]=("file",stat.S_IMODE(st.st_mode),st.st_mtime_ns,
                       st.st_size,hashlib.sha256(p.read_bytes()).hexdigest())
        else:
            rows[rel]=("link",os.readlink(p))
    return rows


@unittest.skipIf(os.getuid()==0,"owner-only operation cannot be tested as root")
class NativeBackupFilesystemTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix="station-backup-offline-")
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name).resolve()
        self.runtime=self.base/"runtime";self.runtime.mkdir(mode=0o700)
        self.data=self.runtime/"data";self.data.mkdir(mode=0o700)
        self.source=self.runtime/"source";self.source.mkdir(mode=0o700)
        self.code=self.source/"World.cs";self.code.write_text("authored source is not a save")
        self.code.chmod(0o600)
        self.map=self.source/"founder-map.yml";self.map.write_text("authored map is not a save")
        self.map.chmod(0o600)
        (self.data/"campaign").mkdir(mode=0o750)
        (self.data/"empty").mkdir(mode=0o700)
        self.db=self.data/"campaign"/"state.db"
        self.db.write_bytes(b"native fixture save\x00\x01");self.db.chmod(0o640)
        (self.data/"campaign"/"state.db-wal").write_bytes(b"retained stopped journal")
        (self.data/"campaign"/"state.db-wal").chmod(0o600)
        (self.data/".identity").write_bytes(b"stable body and account fixture")
        (self.data/".identity").chmod(0o600)
        # Actual retained filesystem timestamps, independent of readback.
        base=1700000000123456789
        for i,p in enumerate([self.db,self.data/"campaign"/"state.db-wal",self.data/".identity",
                              self.data/"empty",self.data/"campaign",self.data]):
            ns=base+i*1000000;os.utime(p,ns=(ns,ns),follow_symlinks=False)
        self.root=self.base/"backups"
        self.profile={"key":"fixture-station","name":"Offline station fixture",
                      "runtime":str(self.runtime),"data":str(self.data)}
        self.before=census(self.data);self.code_before=census(self.source)
        self.progress=[]
        self.reserve=patch.object(backups,"_RESERVE",64*1024)
        self.reserve.start();self.addCleanup(self.reserve.stop)

    def make_backup(self):
        return backups.backup(self.profile,self.root,"Small save checkpoint",self.progress.append)

    def assert_original(self):
        self.assertEqual(census(self.data),self.before)
        self.assertEqual(census(self.source),self.code_before)

    def test_backup_hashes_inventory_and_atomic_new_restore(self):
        row=self.make_backup()
        self.assertEqual(row["status"],"complete")
        self.assertRegex(row["id"],r"^[a-f0-9]{32}$")
        self.assertEqual(row["id"],row["backup_id"])
        self.assertEqual(row["file_count"],3)
        self.assertEqual(row["directory_count"],2)
        self.assertEqual(row["size_bytes"],sum(v[3] for v in self.before.values() if v[0]=="file"))
        archive=Path(row["path"])
        self.assertTrue(archive.is_relative_to(self.root))
        raw=(archive/"manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),row["manifest_sha256"])
        obj=json.loads(raw)
        self.assertEqual(obj["schema"],"station-console-backup.v1")
        self.assertEqual(obj["source_data"],str(self.data))
        self.assertEqual(obj["entries_sha256"],hashlib.sha256(json.dumps(obj["entries"],sort_keys=True,
            separators=(",",":"),ensure_ascii=True).encode()).hexdigest())
        self.assertEqual({e["path"] for e in obj["entries"]},set(self.before)-{"."})
        for e in obj["entries"]:
            p=archive/"data"/e["path"]
            if e["type"]=="file":
                self.assertEqual(e["sha256"],hashlib.sha256(p.read_bytes()).hexdigest())
                self.assertEqual(e["size"],p.stat().st_size)
            else:self.assertTrue(p.is_dir())
        listed=backups.list_backups(self.root,self.profile)
        self.assertEqual([x["id"] for x in listed],[row["id"]])
        self.assertEqual(listed[0]["manifest_sha256"],row["manifest_sha256"])
        destination=self.runtime/"data-restored"
        result=backups.restore(self.profile,self.root,row["id"],destination,self.progress.append)
        self.assertEqual(result["status"],"restored")
        self.assertEqual(result["destination"],str(destination))
        self.assertEqual(result["manifest_sha256"],row["manifest_sha256"])
        self.assertEqual(census(destination),self.before)
        self.assert_original()
        # Stable profile key retains history even after selecting restored save.
        switched={**self.profile,"data":str(destination)}
        self.assertEqual([x["id"] for x in backups.list_backups(self.root,switched)],[row["id"]])
        self.assertTrue(any("Backup verified" in line for line in self.progress))
        self.assertTrue(any("Restored verified copy" in line for line in self.progress))

    def test_existing_target_and_original_are_never_overwritten(self):
        row=self.make_backup()
        destination=self.runtime/"data-existing";destination.mkdir(mode=0o700)
        sentinel=destination/"untouched";sentinel.write_bytes(b"owner existing content")
        before=census(destination)
        with self.assertRaisesRegex(ValueError,"already exists"):
            backups.restore(self.profile,self.root,row["id"],destination)
        with self.assertRaisesRegex(ValueError,"already exists"):
            backups.restore(self.profile,self.root,row["id"],self.data)
        self.assertEqual(census(destination),before)
        self.assert_original()
        # Also prove the actual Linux atomic publication refuses a race
        # where the destination was created before final rename.
        staged=self.base/"private-staged";staged.mkdir(mode=0o700)
        (staged/"new").write_text("new")
        with self.assertRaises(FileExistsError):
            backups._rename_new(staged,destination)
        self.assertTrue(staged.is_dir())
        self.assertEqual(census(destination),before)

    def test_modified_backup_same_size_and_mtime_fails_checksum(self):
        row=self.make_backup()
        p=Path(row["path"])/"data"/"campaign"/"state.db"
        st=p.stat();raw=p.read_bytes()
        p.write_bytes(bytes([raw[0]^1])+raw[1:]);os.utime(p,ns=(st.st_atime_ns,st.st_mtime_ns))
        self.assertEqual(p.stat().st_size,len(raw))
        self.assertEqual(p.stat().st_mtime_ns,st.st_mtime_ns)
        destination=self.runtime/"data-rejected"
        with self.assertRaisesRegex(ValueError,"checksum mismatch"):
            backups.restore(self.profile,self.root,row["id"],destination)
        self.assertFalse(destination.exists())
        self.assert_original()

    def test_symlink_source_refused_without_touching_target(self):
        outside=self.base/"external";outside.write_bytes(b"not station data")
        original=outside.read_bytes()
        link=self.data/"escape";link.symlink_to(outside)
        before=census(self.data)
        with self.assertRaisesRegex(ValueError,"symlink|redirect|special|unsafe permissions"):
            self.make_backup()
        self.assertEqual(census(self.data),before)
        self.assertEqual(outside.read_bytes(),original)
        self.assertTrue(link.is_symlink())
        self.assertFalse(list(self.root.rglob("manifest.json")))
        self.assertEqual(census(self.source),self.code_before)

    def test_hardlink_source_refused_without_touching_target(self):
        outside=self.base/"external";outside.write_bytes(b"not station data")
        link=self.data/"hardlink";os.link(outside,link)
        before=census(self.data)
        with self.assertRaisesRegex(ValueError,"hardlink"):
            self.make_backup()
        self.assertEqual(census(self.data),before)
        self.assertEqual(outside.read_bytes(),b"not station data")
        self.assertEqual(outside.stat().st_nlink,2)
        self.assertFalse(list(self.root.rglob("manifest.json")))
        self.assertEqual(census(self.source),self.code_before)

    def test_missing_original_recoverable_without_recreating_original_path(self):
        row=self.make_backup()
        retained=self.runtime/"retained-original-save"
        self.data.rename(retained)
        self.assertFalse(self.data.exists())
        self.assertEqual([x["id"] for x in backups.list_backups(self.root,self.profile)],[row["id"]])
        destination=self.runtime/"data-recovery"
        backups.restore(self.profile,self.root,row["id"],destination)
        self.assertFalse(self.data.exists())
        self.assertEqual(census(retained),self.before)
        self.assertEqual(census(destination),self.before)
        self.assertEqual(census(self.source),self.code_before)

    def test_other_profile_and_source_destination_are_refused(self):
        row=self.make_backup()
        other={**self.profile,"key":"different-station"}
        self.assertEqual(backups.list_backups(self.root,other),[])
        destination=self.runtime/"data-other"
        with self.assertRaises((OSError,ValueError)):
            backups.restore(other,self.root,row["id"],destination)
        self.assertFalse(destination.exists())
        with self.assertRaisesRegex(ValueError,"runtime source/output"):
            backups.restore(self.profile,self.root,row["id"],self.source/"new-save")
        self.assertFalse((self.source/"new-save").exists())
        self.assert_original()

    def make_checkpoints(self,count):
        return [backups.backup(self.profile,self.root,f"Checkpoint {i+1}",self.progress.append) for i in range(count)]

    def test_retention_preserves_newest_pin_and_unselected_backup(self):
        rows=self.make_checkpoints(4)
        inv=backups.backup_inventory(self.root,self.profile)
        self.assertEqual(inv["backup_count"],4)
        self.assertEqual(inv["logical_backup_bytes"],sum(row["size_bytes"] for row in rows))
        self.assertGreater(inv["filesystem_total_bytes"],0)
        self.assertGreaterEqual(inv["filesystem_free_bytes"],0)
        ordered=inv["backups"]
        newest,pinned,candidate,unselected=(row["id"] for row in ordered)
        self.assertEqual(backups.pin_backup(self.root,self.profile,pinned,True)["status"],"pinned")
        listed=backups.list_backups(self.root,self.profile)
        self.assertTrue(next(row for row in listed if row["id"]==pinned)["pinned"])
        verified=backups.verify_backup(self.profile,self.root,candidate,self.progress.append)
        self.assertEqual(verified["status"],"verified")
        self.assertTrue(verified["verified"])
        self.assertEqual(verified["manifest_sha256"],ordered[2]["manifest_sha256"])
        plan=backups.retention_preview(self.root,self.profile,keep_newest=1)
        self.assertEqual({r["id"] for r in plan["protected"]},{newest,pinned})
        self.assertEqual({r["id"] for r in plan["candidates"]},{candidate,unselected})
        self.assertEqual(plan["candidate_bytes"],sum(r["size_bytes"] for r in ordered[2:]))
        with self.assertRaisesRegex(ValueError,"protected|unacknowledged"):
            backups.retention_apply(self.root,self.profile,plan["plan_id"],[newest],keep_newest=1)
        self.assertEqual(backups.backup_inventory(self.root,self.profile)["backup_count"],4)
        result=backups.retention_apply(self.root,self.profile,plan["plan_id"],[candidate],keep_newest=1,emit=self.progress.append)
        self.assertEqual(result["status"],"complete")
        self.assertEqual([r["id"] for r in result["removed"]],[candidate])
        self.assertEqual(result["removed_logical_bytes"],ordered[2]["size_bytes"])
        self.assertGreaterEqual(result["bytes_freed"],0)
        receipt=json.loads(Path(result["removed"][0]["receipt"]).read_bytes())
        self.assertEqual(receipt["status"],"removed")
        self.assertEqual(receipt["backup_id"],candidate)
        self.assertFalse(Path(ordered[2]["path"]).exists())
        after=backups.backup_inventory(self.root,self.profile)
        self.assertEqual({r["id"] for r in after["backups"]},{newest,pinned,unselected})
        self.assertEqual(after["pinned_count"],1)
        self.assert_original()

    def test_retention_stale_plan_and_manual_pinning_hold(self):
        rows=self.make_checkpoints(3)
        plan=backups.retention_preview(self.root,self.profile,keep_newest=1)
        chosen=plan["candidates"][0]["id"]
        backups.pin_backup(self.root,self.profile,chosen,True)
        with self.assertRaisesRegex(ValueError,"inventory or pins changed"):
            backups.retention_apply(self.root,self.profile,plan["plan_id"],[chosen],keep_newest=1)
        fresh=backups.retention_preview(self.root,self.profile,keep_newest=1)
        self.assertNotEqual(fresh["plan_id"],plan["plan_id"])
        self.assertIn(chosen,[r["id"] for r in fresh["protected"]])
        with self.assertRaisesRegex(ValueError,"protected|unacknowledged"):
            backups.retention_apply(self.root,self.profile,fresh["plan_id"],[chosen],keep_newest=1)
        backups.pin_backup(self.root,self.profile,chosen,False)
        self.assertEqual(backups.backup_inventory(self.root,self.profile)["backup_count"],3)
        with self.assertRaisesRegex(ValueError,"at least one"):
            backups.retention_preview(self.root,self.profile,keep_newest=0)
        self.assert_original()

    def test_retention_preverifies_all_selected_before_deletion(self):
        rows=self.make_checkpoints(3)
        plan=backups.retention_preview(self.root,self.profile,keep_newest=1)
        candidates=plan["candidates"]
        lookup={r["id"]:r for r in rows}
        bad=Path(lookup[candidates[1]["id"]]["path"])/"data"/"campaign"/"state.db"
        old=bad.stat();payload=bad.read_bytes()
        bad.write_bytes(bytes([payload[0]^1])+payload[1:])
        os.utime(bad,ns=(old.st_atime_ns,old.st_mtime_ns))
        # Manifest/lineage unchanged, but actual full SHA recheck must hold.
        with self.assertRaisesRegex(ValueError,"checksum mismatch"):
            backups.verify_backup(self.profile,self.root,candidates[1]["id"])
        with self.assertRaisesRegex(ValueError,"checksum mismatch"):
            backups.retention_apply(self.root,self.profile,plan["plan_id"],
                                    [r["id"] for r in candidates],keep_newest=1)
        self.assertTrue(all(Path(r["path"]).is_dir() for r in rows))
        self.assert_original()

    def test_unknown_backup_directory_and_extra_content_stay_untouched(self):
        rows=self.make_checkpoints(3)
        plan=backups.retention_preview(self.root,self.profile,keep_newest=1)
        candidate=plan["candidates"][0]["id"]
        lookup={r["id"]:r for r in rows}
        folder=Path(rows[0]["path"]).parent
        unknown=folder/("d"*32);unknown.mkdir(mode=0o700)
        (unknown/"unclassified").write_bytes(b"not an acknowledged backup")
        extra=Path(lookup[candidate]["path"])/"extra-owner-file"
        extra.write_bytes(b"unacknowledged content")
        inv=backups.backup_inventory(self.root,self.profile)
        self.assertEqual({r["id"] for r in inv["unknown"]},{unknown.name,candidate})
        self.assertEqual(inv["backup_count"],2)
        fresh=backups.retention_preview(self.root,self.profile,keep_newest=1)
        self.assertNotEqual(fresh["plan_id"],plan["plan_id"])
        with self.assertRaisesRegex(ValueError,"protected|unacknowledged"):
            backups.retention_apply(self.root,self.profile,fresh["plan_id"],[candidate],keep_newest=1)
        self.assertEqual(extra.read_bytes(),b"unacknowledged content")
        self.assertEqual((unknown/"unclassified").read_bytes(),b"not an acknowledged backup")
        self.assert_original()


if __name__=="__main__":
    unittest.main()
