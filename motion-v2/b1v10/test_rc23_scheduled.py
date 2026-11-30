import unittest,copy,tempfile,json,subprocess,sys
from unittest.mock import patch
from pathlib import Path
from audit_scheduled_rc23 import audit,scope,load,D,trace_check
from autopilot.branch1_recovery import RecoveryRefused
class Tests(unittest.TestCase):
    def fixture(self):
        r=load(D/"RC20_DEC04_BATCH_QA.json");r["adopt_only"]=False
        return r
    def test_scope(self):
        r=self.fixture();scope(r,r["day"],r["selection_sha256"],r["items"])
        for field,value in (("adopt_only",True),("complete_daily_batch",False),("youtube_uploads",1),("verified_frames",0)):
            x=copy.deepcopy(r);x[field]=value
            with self.assertRaises(RecoveryRefused):scope(x,x["day"],x["selection_sha256"],x["items"])
    def test_duplicate(self):
        r=self.fixture();r["items"][1]["video_sha256"]=r["items"][0]["video_sha256"]
        with self.assertRaises(RecoveryRefused):scope(r,r["day"],r["selection_sha256"],r["items"])
    def test_task_result(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(RecoveryRefused):audit(Path(t),"2026-12-05","unused",2147946720)
            self.assertFalse((Path(t)/"queue.lock").exists())
    def test_trace(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);folder=q/"rc23-launch-logs";folder.mkdir()
            n="20261130T090950580757Z.log";(folder/n).write_text("verified")
            p=q/"RC23_LAUNCH_STATUS.json";r={"schema":"FLOWMINUTE_RC23_LAUNCH_V1","status":"COMPLETE","child_exit_code":0,"review_only":True,"release_authorized":False,"started_at_utc":"2026-11-30T09:09:50+00:00","finished_at_utc":"2026-11-30T09:12:50+00:00","log":n}
            p.write_text(json.dumps(r));status={"checked_at_utc":"2026-11-30T09:09:51+00:00"}
            self.assertIn("launcher_log_sha256",trace_check(q,status))
            r["status"]="RUNNING";p.write_text(json.dumps(r))
            with self.assertRaises(RecoveryRefused):trace_check(q,status)
    def test_launcher_exit_codes(self):
        import launch_review_rc23 as launcher
        for code in (0,1):
            with tempfile.TemporaryDirectory() as t:
                q=Path(t)
                with patch.object(launcher.subprocess,"run",return_value=subprocess.CompletedProcess([],code)) as mock:
                    self.assertEqual(launcher.run(q,q,"unused"),code)
                    self.assertEqual(mock.call_args.kwargs["timeout"],2400)
                r=load(q/"RC23_LAUNCH_STATUS.json")
                self.assertEqual(r["child_exit_code"],code);self.assertEqual(r["status"],"COMPLETE" if code==0 else "FAILED")
                self.assertFalse((q/"rc23-launch.lock").exists())
    def test_busy(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);(q/"queue.lock").mkdir()
            with self.assertRaises(FileExistsError):audit(q,"2026-12-05","unused",0)
            self.assertTrue((q/"queue.lock").is_dir())
if __name__=="__main__":unittest.main()
