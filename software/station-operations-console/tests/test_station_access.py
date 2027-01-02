"""Offline access mailbox tests; synthetic same-owner responses only.
No actual game, ban, whitelist change, database access or network operation.
"""
from datetime import datetime, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest

import station_access as access


INSTANCE = "a" * 32
ACCOUNT = "00000000-0000-4000-8000-000000000001"
OTHER = "00000000-0000-4000-8000-000000000002"


def now():
    return datetime.now(timezone.utc).isoformat()


def snapshot():
    return {
        "whitelist_enabled": True,
        "whitelist": [{"id": ACCOUNT, "name": "Synthetic whitelist account"}],
        "blacklist": [{"id": OTHER, "name": "Synthetic blacklist account"}],
        "bans": [{"id": "17", "name": "Synthetic banned account",
                  "reason": "fixture only", "expires": None, "active": True}],
        "whitelist_complete": False, "blacklist_complete": False, "bans_complete": True,
        "next_whitelist_offset": 6, "next_blacklist_offset": 12, "next_ban_offset": None,
        "mutation": None,
    }


@unittest.skipUnless(os.name == "posix" and Path("/proc/self").exists(),
                     "native access adapter requires Linux process identity")
class NativeAccessTransportFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = Path(self.tmp.name).resolve()
        os.chmod(self.data, 0o700)
        self.admin = self.data / ".station-console-admin"
        self.admin.mkdir(mode=0o700)
        self.pid = os.getpid()
        self.profile = {"data": str(self.data), "engine": "ss14", "admin_control": True}
        self.ready = self.admin / access.READY
        self.request_path = self.admin / access.REQUEST
        self.response_path = self.admin / access.RESPONSE
        self.write(self.ready, {
            "schema": "station-console-access-ready.v1", "pid": self.pid,
            "instance_id": INSTANCE, "generated_at_utc": now(),
        })

    def write(self, path, data):
        access._write(path, data)
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def responder(self, callback, *, consume=True):
        """Synthetic mailbox worker; no native mutation or game claim."""
        failures = []
        seen = []

        def worker():
            try:
                end = time.monotonic() + 2
                while time.monotonic() < end:
                    try:
                        request = access._read(self.request_path)
                    except FileNotFoundError:
                        time.sleep(.005)
                        continue
                    seen.append(request)
                    if consume:
                        self.request_path.unlink()
                    result = callback(request)
                    if result is not None:
                        response = {
                            "schema": "station-console-access-response.v1",
                            "pid": request["pid"], "instance_id": request["instance_id"],
                            "request_id": request["request_id"], "generated_at_utc": now(),
                            "ok": True, "error": None, "result": snapshot(),
                        }
                        response.update(result)
                        self.write(self.response_path, response)
                    return
                failures.append(AssertionError("fixture mailbox did not receive request"))
            except BaseException as exc:
                failures.append(exc)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return thread, seen, failures

    def finish(self, job):
        thread, seen, failures = job
        thread.join(3)
        self.assertFalse(thread.is_alive())
        self.assertEqual(failures, [])
        self.assertEqual(len(seen), 1)
        return seen[0]

    def test_ready_generation_and_independent_pagination(self):
        job = self.responder(lambda request: {})
        result = access.request(self.profile, self.pid, "list", timeout=1,
                                whitelist_offset=5, blacklist_offset=11, ban_offset=0, limit=1)
        request = self.finish(job)
        self.assertTrue(result["available"], result)
        self.assertTrue(result["ok"])
        self.assertEqual(request["schema"], "station-console-access-request.v1")
        self.assertEqual(request["instance_id"], INSTANCE)
        self.assertEqual(request["pid"], self.pid)
        self.assertEqual(request["operation"], "list")
        self.assertEqual((request["whitelist_offset"], request["blacklist_offset"],
                          request["ban_offset"], request["limit"]), (5, 11, 0, 1))
        self.assertFalse(result["whitelist_complete"])
        self.assertFalse(result["blacklist_complete"])
        self.assertTrue(result["bans_complete"])
        self.assertEqual(result["next_whitelist_offset"], 6)
        self.assertEqual(result["next_blacklist_offset"], 12)
        self.assertIsNone(result["next_ban_offset"])
        self.assertEqual(result["whitelist"][0]["id"], ACCOUNT)
        self.assertEqual(result["blacklist"][0]["id"], OTHER)
        self.assertEqual(result["bans"][0]["id"], "17")
        self.assertTrue(result["bans"][0]["active"])

    def test_ready_for_wrong_pid_does_not_send(self):
        self.write(self.ready, {"schema": "station-console-access-ready.v1",
            "pid": self.pid+1, "instance_id": INSTANCE, "generated_at_utc": now()})
        result = access.request(self.profile, self.pid, timeout=.1)
        self.assertFalse(result["available"])
        self.assertFalse(self.request_path.exists())

    def test_readiness_before_process_birth_not_accepted(self):
        self.write(self.ready, {"schema": "station-console-access-ready.v1", "pid": self.pid,
            "instance_id": INSTANCE, "generated_at_utc": "1970-01-01T00:00:00+00:00"})
        result = access.request(self.profile, self.pid, timeout=.1)
        self.assertFalse(result["available"])
        self.assertFalse(self.request_path.exists())

    def test_readiness_symlink_is_not_followed(self):
        target = self.admin / "elsewhere.json"
        self.ready.rename(target)
        self.ready.symlink_to(target)
        result = access.request(self.profile, self.pid, timeout=.1)
        self.assertFalse(result["available"])
        self.assertFalse(self.request_path.exists())

    def test_current_pending_request_not_overwritten(self):
        prior = {"schema": "station-console-access-request.v1", "pid": self.pid,
            "instance_id": INSTANCE, "request_id": "b"*32, "generated_at_utc": now(),
            "operation": "list"}
        self.write(self.request_path, prior)
        with self.assertRaises(ValueError):
            access.request(self.profile, self.pid, timeout=.1)
        self.assertEqual(access._read(self.request_path), prior)

    def test_wrong_nonce_or_instance_cannot_answer_request(self):
        for field in ("request_id", "instance_id"):
            with self.subTest(field=field):
                job = self.responder(lambda request: {field: "b"*32})
                result = access.request(self.profile, self.pid, timeout=.25)
                self.finish(job)
                self.assertFalse(result["available"])
                self.assertIn("No matching native response", result["reason"])

    def test_unclaimed_timeout_removes_only_own_request(self):
        result = access.request(self.profile, self.pid, "list", timeout=.05)
        self.assertFalse(result["available"])
        self.assertFalse(self.request_path.exists())

    def test_consumed_mutation_timeout_is_unknown_and_not_retried(self):
        job = self.responder(lambda request: None)
        result = access.request(self.profile, self.pid, "ban", ACCOUNT,
                                "synthetic fixture reason", 30, timeout=.25)
        request = self.finish(job)
        self.assertEqual(request["operation"], "ban")
        self.assertEqual(request["target"], ACCOUNT)
        self.assertEqual(request["duration_minutes"], 30)
        self.assertFalse(result["available"])
        self.assertIn("do not assume a mutation succeeded", result["reason"])
        self.assertFalse(self.request_path.exists())

    def test_native_rejection_not_optimistic_success(self):
        job = self.responder(lambda request: {"ok": False, "error": "Native fixture rejected operation."})
        result = access.request(self.profile, self.pid, "whitelist_remove", ACCOUNT, timeout=1)
        self.finish(job)
        self.assertTrue(result["available"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "Native fixture rejected operation.")

    def test_private_response_permissions_required(self):
        def public(request):
            temp = self.admin / ".public-fixture"
            temp.write_text(json.dumps({"schema": "station-console-access-response.v1",
                "pid": self.pid, "instance_id": INSTANCE, "request_id": request["request_id"],
                "generated_at_utc": now(), "ok": True, "result": snapshot()}), encoding="utf-8")
            os.chmod(temp, 0o644)
            os.replace(temp, self.response_path)
            return None
        job = self.responder(public)
        result = access.request(self.profile, self.pid, timeout=.25)
        self.finish(job)
        self.assertFalse(result["available"])

    def test_nonblocking_transaction_lock_does_not_publish(self):
        lock = self.admin / ".station-console-access.lock"
        fd = os.open(lock, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = access.request(self.profile, self.pid, timeout=.1)
            self.assertFalse(result["available"])
            self.assertIn("Another native access request", result["reason"])
            self.assertFalse(self.request_path.exists())
        finally:
            os.close(fd)

    def test_duplicate_readiness_key_and_empty_blacklist_target_refused(self):
        self.ready.write_text(
            '{"schema":"station-console-access-ready.v1","pid":1,"pid":' + str(self.pid) +
            ',"instance_id":"' + INSTANCE + '","generated_at_utc":"' + now() + '"}',
            encoding="utf-8")
        os.chmod(self.ready, 0o600)
        result = access.request(self.profile, self.pid, timeout=.1)
        self.assertFalse(result["available"])
        self.assertFalse(self.request_path.exists())
        with self.assertRaises(ValueError):
            access.request(self.profile, self.pid, "blacklist_add", "", timeout=.1)

    def test_matching_but_stale_native_response_refused(self):
        stale=(datetime.now(timezone.utc)-timedelta(minutes=2)).isoformat()
        job=self.responder(lambda request: {"generated_at_utc": stale})
        with self.assertRaises(ValueError):
            access.request(self.profile,self.pid,timeout=1)
        self.finish(job)

    def test_terminal_later_page_is_not_falsely_complete(self):
        value=snapshot()
        value["next_whitelist_offset"]=None
        value["whitelist_complete"]=False
        job=self.responder(lambda request: {"result": value})
        result=access.request(self.profile,self.pid,timeout=1,whitelist_offset=6,blacklist_offset=11,limit=1)
        self.finish(job)
        self.assertTrue(result["ok"])
        self.assertFalse(result["whitelist_complete"])
        self.assertIsNone(result["next_whitelist_offset"])

    def test_duplicate_rows_and_contradictory_pagination_refused(self):
        for mutation in ("duplicate", "contradictory"):
            with self.subTest(mutation=mutation):
                value=snapshot()
                if mutation=="duplicate":
                    value["whitelist"].append(dict(value["whitelist"][0]))
                else:
                    value["whitelist_complete"]=True
                job=self.responder(lambda request: {"result":value})
                with self.assertRaises(ValueError):
                    access.request(self.profile,self.pid,timeout=1)
                self.finish(job)

    def test_mutation_missing_exact_readback_remains_unknown(self):
        job=self.responder(lambda request: {})
        result=access.request(self.profile,self.pid,"whitelist_add",ACCOUNT,timeout=1)
        self.finish(job)
        self.assertTrue(result["available"])
        self.assertFalse(result["ok"])
        self.assertIn("outcome is unknown",result["reason"])

    def test_mutation_returns_native_snapshot_not_local_db_edit(self):
        def applied(request):
            value=snapshot()
            value["mutation"]={"operation":request["operation"],"requested_target":request["target"],
                "verified":True,"changed":True,"native_id":ACCOUNT,"outcome":"applied"}
            return {"result":value}
        job = self.responder(applied)
        result = access.request(self.profile, self.pid, "whitelist_add", ACCOUNT, timeout=1)
        request = self.finish(job)
        self.assertEqual(request["operation"], "whitelist_add")
        self.assertEqual(request["target"], ACCOUNT)
        self.assertTrue(result["available"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["whitelist"][0]["id"], ACCOUNT)
        self.assertTrue(result["mutation"]["verified"])
        self.assertEqual(result["mutation"]["native_id"], ACCOUNT)
        self.assertEqual(result["mutation"]["outcome"], "applied")


if __name__ == "__main__":
    unittest.main()
