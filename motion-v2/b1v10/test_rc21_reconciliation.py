import unittest,datetime as dt,json,tempfile,shutil
from pathlib import Path
from unittest.mock import patch
from reconcile_queue_rc21 import reconcile,update_status,D,POLICY
from production_review_rc6 import sha
from autopilot.branch1_recovery import RecoveryRefused
from review_queue_rc20 import plan
class Tests(unittest.TestCase):
    def test_plan_after_recovered(self):
        p=json.loads(POLICY.read_text("utf8"));a,b=p["jobs"]
        state={a["day"]:{"status":"COMPLETE","anchor_sha256":a["anchor_sha256"],"recovered":True}}
        self.assertEqual(plan(p,dt.date(2026,11,29),state),b)
    def test_missing_evidence_is_not_completion(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);p=json.loads(POLICY.read_text("utf8"));a=p["jobs"][0];date=a["day"]
            lp=q/"QUEUE_LEDGER.json";lp.write_text(json.dumps({date:{"status":"FAILED","anchor_sha256":a["anchor_sha256"]}}))
            h=sha(lp)
            with self.assertRaises(RecoveryRefused):
                reconcile(q,date,D/a["anchor"],D/"RC20_DEC04_BATCH_QA.json",q/date/"review-rc20",dt.date(2026,11,29))
            self.assertEqual(sha(lp),h);self.assertFalse((q/"queue.lock").exists())
    def test_status_repair_preserves_newer_job(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);p=q/"QUEUE_STATUS.json"
            p.write_text(json.dumps({"day":"2026-12-05","status":"RUNNING"}))
            h=sha(p);update_status(q,"2026-12-04","a"*64);self.assertEqual(sha(p),h)
            p.write_text(json.dumps({"day":"2026-12-04","status":"FAILED","error_type":"RecoveryRefused"}))
            update_status(q,"2026-12-04","a"*64);v=json.loads(p.read_text())
            self.assertEqual(v["status"],"COMPLETE");self.assertNotIn("error_type",v)
    def test_lock_is_not_removed(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);(q/"queue.lock").mkdir()
            with self.assertRaises(FileExistsError):
                reconcile(q,"2026-12-04",D/"RC19_SELECTION_20261204.json",D/"RC20_DEC04_BATCH_QA.json",q/"2026-12-04"/"review-rc20",dt.date(2026,11,29))
            self.assertTrue((q/"queue.lock").is_dir())
if __name__=="__main__":unittest.main()
