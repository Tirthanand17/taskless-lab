"""RC16 journal/retry and strict XCB receipt checks."""
import json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from production_review_rc6 import read,sha,D
import run_monotonic_rc16 as q
from autopilot.branch1_monotonic_capture_rc16 import verify
class RecoveryTests(unittest.TestCase):
 def test_postprocess_validation_failure(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"journal.json";j={"stages":{}}
   with self.assertRaises(ValueError):q.checked_stage(j,p,"audio",lambda:None,lambda:(_ for _ in ()).throw(ValueError("bad ASR")))
   self.assertEqual(q.load(p)["stages"]["audio"],{"status":"FAILED"})
 def test_resume_unchanged_and_tamper(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"journal.json";j={"stages":{}}
   with patch.object(q,"need",side_effect=lambda ok,msg:None if ok else (_ for _ in ()).throw(ValueError(msg))):
    q.checked_stage(j,p,"capture",lambda:None,lambda:"a"*64)
    q.checked_stage(j,p,"capture",lambda:self.fail("completed stage regenerated"),lambda:"a"*64)
    with self.assertRaises(ValueError):q.checked_stage(j,p,"capture",lambda:self.fail("regenerated"),lambda:"b"*64)
    self.assertEqual(q.load(p)["stages"]["capture"]["status"],"INVALID")
 def test_bounded_retry(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   def fail(cmd,**kw):
    out=Path(cmd[-1]);out.mkdir()
    q.save(out/"FAILURE_QA.json",{"error":"capture timing drift","release_authorized":False})
    raise subprocess.CalledProcessError(1,cmd)
   with patch.object(q,"linux_path",side_effect=str),patch.object(q.subprocess,"run",side_effect=fail) as call:
    with self.assertRaises(ValueError):q.capture_with_retry(p,"zip_mismatch")
    self.assertEqual(call.call_count,3);self.assertFalse((p/"capture").exists())
    self.assertTrue(all((p/f"capture.attempt-{i}/FAILURE_QA.json").exists() for i in range(1,4)))
 def test_unknown_and_timeout_no_retry(self):
  for error in ("fixture mismatch","timeout"):
   with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)
    def fail(cmd,**kw):
     if error=="timeout":raise subprocess.TimeoutExpired(cmd,600)
     out=Path(cmd[-1]);out.mkdir();q.save(out/"FAILURE_QA.json",{"error":error,"release_authorized":False});raise subprocess.CalledProcessError(1,cmd)
    with patch.object(q,"linux_path",side_effect=str),patch.object(q.subprocess,"run",side_effect=fail) as call:
     with self.assertRaises((ValueError,subprocess.TimeoutExpired)):q.capture_with_retry(p,"zip_mismatch")
     self.assertEqual(call.call_count,1);self.assertFalse((p/"capture").exists())
 def test_actual_long_evidence(self):
  c=read("RC16_SUM_CAPTURE_QA.json");r=read("RC16_SUM_LONG_QA.json");a=read("RC16_BATCH_QA.json")
  self.assertEqual(c["frames"],546);self.assertEqual(c["transient_blank_frames"],[]);self.assertEqual(c["grab_retries"],[])
  self.assertLess(c["max_sample_lag_seconds"],.35);self.assertAlmostEqual(max(abs(t-i/6) for i,t in enumerate(c["capture_times_seconds"])),c["max_sample_lag_seconds"],places=4)
  for n,h in c["source_sha256"].items():self.assertEqual(sha(D/n),h)
  self.assertEqual(r["capture_validator_sha256"],sha(D.parents[1]/"autopilot/branch1_monotonic_capture_rc16.py"))
  for n,k in [("RC16_SUM_CAPTURE_QA.json","capture_report_sha256"),("RC15_SUM_DERIVED_NARRATION_QA.json","narration_report_sha256"),("RC16_SUM_CREATIVE_BRIEF.json","creative_brief_sha256"),("RC16_SUM_CAPTURE_RECEIPT.json","receipt_sha256"),("render_monotonic_rc16.py","render_source_sha256")]:self.assertEqual(sha(D/n),r[k])
  self.assertEqual(r["frames"],2727);self.assertEqual(r["audio"]["decoded_samples"],4363200);self.assertEqual(r["audio"]["clipped_samples"],0)
  self.assertTrue(r["full_decode_pass"]);self.assertEqual(len(r["motion_checks"]),6)
  self.assertEqual(a["verified_frames"],3506);self.assertEqual(a["headless_capture_frames"],703);self.assertTrue(a["complete_daily_batch"]);self.assertFalse(a["automatic_full_batch_verified"]);self.assertEqual(a["release_ready_count"],0)
  self.assertEqual(a["source_sha256"],sha(D/"audit_monotonic_rc16.py"));self.assertEqual(a["items"][1]["render_report_sha256"],sha(D/"RC16_SUM_LONG_QA.json"))
 def test_receipt_tamper_and_smoke(self):
  t=read("RC16_RECEIPT_TAMPER_QA.json");c=read("RC16_SMOKE_CAPTURE_QA.json");r=read("RC16_SMOKE_SHORT_QA.json");j=read("RC16_SMOKE_STATE_QA.json");a=read("RC16_SMOKE_RETRY_QA.json")
  self.assertEqual(t["source_sha256"],sha(D/"test_receipt_live_rc16.py"));self.assertEqual(t["capture_report_sha256"],sha(D/"RC16_SUM_CAPTURE_QA.json"))
  self.assertEqual(t["receipt_sha256"],sha(D/"RC16_SUM_CAPTURE_RECEIPT.json"));self.assertTrue(t["actual_media_positive_check"]);self.assertEqual(len(t["rejections"]),9)
  self.assertFalse(t["release_authorized"]);self.assertEqual(a["attempts"],1);self.assertEqual(a["failures"],[])
  self.assertEqual(a["capture_report_sha256"],sha(D/"RC16_SMOKE_CAPTURE_QA.json"));self.assertEqual(c["frames"],76);self.assertLess(c["max_sample_lag_seconds"],.35)
  self.assertEqual(c["transient_blank_frames"],[]);self.assertEqual(r["frames"],378);self.assertTrue(r["full_decode_pass"])
  self.assertEqual(j["identity"]["runner_sha256"],sha(D/"run_monotonic_rc16.py"))
  self.assertEqual(j["stages"]["zip_mismatch/capture"]["sha256"],sha(D/"RC16_SMOKE_CAPTURE_QA.json"))
  self.assertEqual(j["stages"]["zip_mismatch/render"]["sha256"],sha(D/"RC16_SMOKE_SHORT_QA.json"))
  self.assertFalse(r["release_authorized"])
if __name__=="__main__":unittest.main()
