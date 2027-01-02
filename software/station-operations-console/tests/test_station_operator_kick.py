"""Offline fixture for typed station operator native mailbox protocol.

Native source contract: Dens-Mortis blob 994f1d301fdf1ff727bcbd370a5fdaf0353152c6,
StationConsoleOperatorSystem ParseRequest/ProcessOne/KickExactSession.
No server, network, real PID, process signal, or native action is executed.
The fixture emulates only the native JSON receipt format and claim custody.
"""
import datetime
import itertools
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import station_operator as operator

PID=41234
ACCOUNT="12345678-1234-4321-8123-123456789abc"
WRONG_ACCOUNT="22345678-1234-4321-8123-123456789abc"
NONCE="f"*32
NOW=datetime.datetime(2027,1,1,12,0,0,tzinfo=datetime.timezone.utc)

class NativeOperatorKickProtocolTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.profile={"engine":"ss14","data":str(self.root),"operator_control":True}
        self.mailbox=self.root/".station-console-operator"
        self.mailbox.mkdir(mode=0o700)
        self.real_write=operator._write
        self.real_read=operator._read
        self.status_row={"schema":operator.SCHEMA,"pid":PID,"boot_nonce":NONCE,
                         "generated_at_utc":NOW.isoformat(),"run_level":"InRound","round_id":42,
                         "founder_admission_held":False,"request_held":False,
                         "capabilities":["status","announce","pause-lobby","resume-lobby","kick"],
                         "observed_ticks_per_second":30.0}
        self.real_write(self.mailbox/"status.json",self.status_row)
        self.start=patch.object(operator,"_start",return_value="100")
        self.birth=patch.object(operator,"_birth",return_value=NOW-datetime.timedelta(seconds=120))
        self.now=patch.object(operator,"_now",return_value=NOW)
        self.sleep=patch.object(operator.time,"sleep",return_value=None)
        self.monotonic=patch.object(operator.time,"monotonic",side_effect=lambda:next(self.clock))
        self.clock=itertools.count(0.0,0.2)
        self.guards=[]
        for g in (self.start,self.birth,self.now,self.sleep,self.monotonic):
            self.guards.append(g.start())
            self.addCleanup(g.stop)
        # Prevent accidental host actions independently of mailbox stubs.
        for target in ("subprocess.run","subprocess.Popen","os.kill","socket.socket"):
            g=patch(target,side_effect=AssertionError("unexpected host action "+target))
            g.start()
            self.addCleanup(g.stop)
        self.request_path=self.mailbox/"request.json"
        self.processing=self.mailbox/"processing.json"
        self.response=self.mailbox/"response.json"

    def write_status(self,**changes):
        self.real_write(self.mailbox/"status.json",{**self.status_row,**changes})

    def emulate(self,records,changes=None,claimed=True,terminal="dispatched"):
        """Record one manager publication and mimic native response, not effect."""
        def write(path,obj):
            self.real_write(path,obj)
            if path!=self.request_path:
                return
            records.append(dict(obj))
            if claimed:
                path.rename(self.processing)
            r={"schema":operator.SCHEMA,"pid":PID,"boot_nonce":NONCE,
               "request_id":obj["request_id"],"generated_at_utc":NOW.isoformat(),
               "operation":obj["operation"],"account_id":obj.get("account_id") if obj["operation"]=="kick" else None,
               "status":terminal,"detail":"Synthetic native receipt, no actual effect.",
               "round_id":42,"run_level":"InRound","lobby_paused":None}
            r.update(changes or {})
            self.real_write(self.response,r)
            if claimed and self.processing.exists() and not changes:
                self.processing.unlink()
        return write

    def kick(self,**params):
        defaults={"message":"Explicit owner-selected reason","confirm":True,
                  "timeout":0.8,"account_id":ACCOUNT}
        defaults.update(params)
        return operator.request(self.profile,PID,"kick",**defaults)

    def assert_refused_without_publish(self,call):
        with patch.object(operator,"_write",side_effect=AssertionError("invalid request published")):
            try:
                result=call()
            except ValueError:
                result=None
        if result is not None:
            self.assertFalse(result.get("available",False) and result.get("ok",False))
        self.assertFalse(self.request_path.exists())

    def test_native_status_exposes_kick_only_from_fresh_same_pid(self):
        self.assertIn("kick",operator.status(self.profile,PID)["capabilities"])
        self.write_status(pid=PID+1)
        self.assertFalse(operator.status(self.profile,PID)["available"])
        self.write_status(generated_at_utc=(NOW-datetime.timedelta(seconds=6)).isoformat())
        self.assertFalse(operator.status(self.profile,PID)["available"])
        self.assertFalse(operator.status({**self.profile,"operator_control":False},PID)["available"])
        self.assertFalse(operator.status({**self.profile,"engine":"byond"},PID)["available"])

    def test_native_kick_request_is_exact_and_does_not_overclaim_departure(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records)):
            result=self.kick()
        self.assertEqual(len(records),1)
        r=records[0]
        self.assertEqual(r["schema"],operator.SCHEMA)
        self.assertEqual(r["pid"],PID)
        self.assertEqual(r["boot_nonce"],NONCE)
        self.assertEqual(r["operation"],"kick")
        self.assertEqual(r["account_id"],ACCOUNT)
        self.assertIs(r["confirm"],True)
        self.assertEqual(r["message"],"Explicit owner-selected reason")
        self.assertTrue(result["available"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"],"dispatched")
        self.assertEqual(result.get("account_id"),ACCOUNT)
        # Dispatched means only native channel request; no delivery/exit claim.
        self.assertNotEqual(result["status"],"applied")

    def test_kick_invalid_or_unconfirmed_selector_cannot_publish(self):
        invalid=(None,"","ByondUsername","12345678123443218123123456789abc",
                 "00000000-0000-0000-0000-000000000000",
                 "12345678-1234-4321-8123-123456789abz",123)
        for account in invalid:
            with self.subTest(account=account):
                self.assert_refused_without_publish(lambda:self.kick(account_id=account))
        self.assert_refused_without_publish(lambda:self.kick(confirm=False))
        self.assert_refused_without_publish(lambda:self.kick(confirm=1))
        for reason in ("","   ","line\nbreak","x"*513):
            self.assert_refused_without_publish(lambda:self.kick(message=reason))

    def test_unsupported_native_kick_and_held_mailbox_do_not_publish(self):
        self.write_status(capabilities=["status","announce"])
        self.assert_refused_without_publish(self.kick)
        self.write_status(request_held=True)
        self.assert_refused_without_publish(self.kick)
        self.write_status()
        self.real_write(self.processing,{"retained":"prior claimed request"})
        self.assert_refused_without_publish(self.kick)
        self.assertTrue(self.processing.is_file())
        self.assertEqual(self.real_read(self.processing),{"retained":"prior claimed request"})

    def test_non_kick_request_omits_account_id_but_accepts_native_null_receipt(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records)):
            result=operator.request(self.profile,PID,"announce",message="Shift report",timeout=.8)
        self.assertEqual(len(records),1)
        # Native ParseRequest rejects any present non-string account_id,
        # including JSON null. On response, account_id:null is expected.
        self.assertNotIn("account_id",records[0])
        self.assertTrue(result["ok"])
        self.assert_refused_without_publish(lambda:operator.request(
            self.profile,PID,"announce",message="Shift report",account_id=ACCOUNT))

    def test_status_revalidated_under_lock_holds_changed_native_boot_nonce(self):
        first=operator.status(self.profile,PID)
        second={**first,"boot_nonce":"a"*32}
        with patch.object(operator,"status",side_effect=[first,second]):
            self.assert_refused_without_publish(self.kick)

    def test_non_kick_receipt_with_unexpected_account_is_not_credit(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records,{"account_id":ACCOUNT})):
            result=operator.request(self.profile,PID,"announce",message="Shift report",timeout=.8)
        self.assertFalse(result["available"])
        self.assertEqual(len(records),1)
        self.assertNotIn("account_id",records[0])

    def test_wrong_account_receipt_never_satisfies_kick_and_no_replay(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records,{"account_id":WRONG_ACCOUNT})):
            result=self.kick()
        self.assertFalse(result["available"])
        self.assertEqual(len(records),1)
        self.assertTrue(self.processing.is_file())
        self.assertEqual(self.real_read(self.processing)["account_id"],ACCOUNT)
        self.assertEqual(self.real_read(self.response)["account_id"],WRONG_ACCOUNT)
        # A still-claimed request requires reconciliation; a second call
        # cannot silently replay it or create another request.
        self.assert_refused_without_publish(self.kick)
        self.assertEqual(len(records),1)

    def test_absent_or_null_receipt_account_never_credits_kick(self):
        for account in (None,""):
            with self.subTest(account=account):
                records=[]
                with patch.object(operator,"_write",side_effect=self.emulate(records,{"account_id":account})):
                    result=self.kick()
                self.assertFalse(result["available"])
                self.assertEqual(len(records),1)
                self.processing.unlink(missing_ok=True)
                self.response.unlink(missing_ok=True)

    def test_wrong_request_nonce_operation_pid_or_stale_receipt_is_uncredited(self):
        cases=({"request_id":"00000000-0000-0000-0000-000000000001"},
               {"boot_nonce":"0"*32},{"operation":"announce"},{"pid":PID+1},
               {"generated_at_utc":(NOW-datetime.timedelta(seconds=31)).isoformat()})
        for changes in cases:
            with self.subTest(changes=changes):
                records=[]
                with patch.object(operator,"_write",side_effect=self.emulate(records,changes)):
                    result=self.kick()
                self.assertFalse(result["available"])
                self.assertEqual(len(records),1)
                self.assertTrue(self.processing.is_file())
                self.processing.unlink()
                self.response.unlink(missing_ok=True)

    def test_changed_process_after_publication_does_not_award_receipt(self):
        records=[]
        # status() verifies process before/after its status read; request()
        # snapshots process once more, then checks again on receipt polling.
        self.guards[0].side_effect=lambda *args: "101" if records else "100"
        with patch.object(operator,"_write",side_effect=self.emulate(records)):
            result=self.kick()
        self.assertFalse(result["available"])
        self.assertEqual(len(records),1)

    def test_response_uuid_case_is_canonicalized_to_native_account(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records,{"account_id":ACCOUNT.upper()})):
            result=self.kick()
        self.assertTrue(result["available"])
        self.assertTrue(result["ok"])
        self.assertEqual(result.get("account_id"),ACCOUNT)
        self.assertEqual(len(records),1)

    def test_native_rejection_receipt_is_terminal_not_success(self):
        records=[]
        with patch.object(operator,"_write",side_effect=self.emulate(records,terminal="rejected")):
            result=self.kick()
        self.assertEqual(len(records),1)
        self.assertTrue(result["available"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"],"rejected")
        self.assertEqual(result.get("account_id"),ACCOUNT)

if __name__=="__main__":
    unittest.main()
