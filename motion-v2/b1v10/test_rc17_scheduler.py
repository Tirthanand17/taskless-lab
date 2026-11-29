"""RC17 registered topic/launcher checks; no remote writes."""
import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from production_review_rc6 import read,sha,D
from replenish_rc17 import BANK,steps
from visual_rc17 import panel
import scheduled_review_rc17 as task
import run_monotonic_rc17 as runner
class Tests(unittest.TestCase):
 def test_selection(self):
  r=read("RC17_SELECTION_QA.json");bank=read(BANK)
  self.assertEqual(r["source_sha256"],sha(D/"replenish_rc17.py"))
  self.assertEqual(r["bank_sha256"],sha(D/BANK));self.assertEqual(r["historical_duplicates"],0)
  self.assertEqual(r["history_rows"],194);self.assertFalse(r["release_authorized"])
  for t,x in zip(bank,r["selected"]):self.assertEqual(steps(t),x["experiment"])
  self.assertEqual(steps(bank[0])[4]["result"],[False,True])
  self.assertEqual(steps(bank[1])[4]["result"],[["A"],["A","B"]])
  self.assertEqual(steps(bank[2])[4]["result"],[[9],[0]])
 def test_layout(self):
  for t in read(BANK):
   v=[x["result"] for x in steps(t)];w,h=(704,510) if t["format"]=="long" else (824,390)
   for i in range(7):
    for a in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,a,.5).size,(w,h))
 def test_launcher_reject_nonreview(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"config.json";p.write_text(json.dumps({"source":tmp,"workspace":tmp,"assets":tmp,"ffmpeg":tmp,"anchor_sha256":"a"*64,"review_only":False}))
   with self.assertRaises(ValueError):task.run(p)
   self.assertFalse((p.parent/"TASK_STATUS.json").exists())
 def test_launcher_failure_reporting(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"config.json";p.write_text(json.dumps({"source":tmp,"workspace":tmp,"assets":tmp,"ffmpeg":tmp,"anchor_sha256":sha(D/"RC17_SELECTION_QA.json"),"review_only":True}))
   with patch.object(task,"selected",return_value=({"day":"2026-12-03"},[])),patch.object(task.subprocess,"run",side_effect=RuntimeError("synthetic failure")):
    with self.assertRaises(RuntimeError):task.run(p)
   r=json.loads((p.parent/"TASK_STATUS.json").read_text());self.assertEqual(r["status"],"FAILED");self.assertEqual(r["error_type"],"RuntimeError")
   self.assertEqual(r["youtube_uploads"],0);self.assertFalse((p.parent/"task.lock").exists())
 def test_resume_tampered_stage(self):
  with tempfile.TemporaryDirectory() as tmp:
   j={"stages":{}};p=Path(tmp)/"state.json"
   runner.checked_stage(j,p,"audio",lambda:None,lambda:"a"*64)
   with self.assertRaises(ValueError):runner.checked_stage(j,p,"audio",lambda:self.fail("reran"),lambda:"b"*64)
   self.assertEqual(j["stages"]["audio"]["status"],"INVALID")
 def test_completed_batch(self):
  a=read("RC17_BATCH_QA.json");f=read("RC17_TASK_FAILURE_QA.json");r=read("RC17_TASK_RECOVERY_QA.json")
  self.assertEqual(a["source_sha256"],sha(D/"batch_recovery_rc17.py"));self.assertEqual(a["selection_sha256"],sha(D/"RC17_SELECTION_QA.json"))
  self.assertEqual([x["frames"] for x in a["items"]],[313,2463,350])
  self.assertEqual(a["verified_frames"],3126);self.assertTrue(a["complete_daily_batch"]);self.assertTrue(a["adopt_only"]);self.assertEqual(a["failures"],[])
  self.assertEqual(f["status"],"FAILED");self.assertEqual(f["launcher_sha256"],sha(D/"scheduled_review_rc17.py"));self.assertEqual(f["runner_sha256"],sha(D/"run_monotonic_rc17.py"))
  self.assertEqual(r["status"],"COMPLETE");self.assertTrue(r["adopt_only"]);self.assertEqual(r["launcher_sha256"],sha(D/"scheduled_recovery_rc17.py"));self.assertEqual(r["batch_sha256"],sha(D/"RC17_BATCH_QA.json"))
  self.assertEqual(a["release_ready_count"],0);self.assertEqual(a["youtube_uploads"],0);self.assertEqual(a["youtube_schedules"],0)
  for row,pre in zip(a["items"],("ALL","JOIN","LIST")):
   c=read(f"RC17_{pre}_CAPTURE_QA.json");n=read(f"RC17_{pre}_NARRATION_QA.json");v=read(f"RC17_{pre}_RENDER_QA.json")
   self.assertEqual(row["capture_report_sha256"],sha(D/f"RC17_{pre}_CAPTURE_QA.json"));self.assertEqual(row["narration_report_sha256"],sha(D/f"RC17_{pre}_NARRATION_QA.json"));self.assertEqual(row["render_report_sha256"],sha(D/f"RC17_{pre}_RENDER_QA.json"))
   self.assertEqual(v["render_source_sha256"],sha(D/"render_monotonic_rc17.py"));self.assertEqual(v["capture_validator_sha256"],sha(D.parents[1]/"autopilot/branch1_monotonic_capture_rc17.py"))
   self.assertEqual(v["creative_brief_sha256"],sha(D/f"RC17_{pre}_CREATIVE_BRIEF.json"));self.assertEqual(v["receipt_sha256"],sha(D/f"RC17_{pre}_CAPTURE_RECEIPT.json"))
   self.assertTrue(v["full_decode_pass"]);self.assertTrue(n["all_exact_token_matches"]);self.assertFalse(v["release_authorized"])
   self.assertLess(c["max_sample_lag_seconds"],.35);self.assertEqual(c["transient_blank_frames"],[]);self.assertEqual(v["audio"]["clipped_samples"],0)
   for name,h in c["source_sha256"].items():self.assertEqual(sha(D/name),h)
   if pre!="ALL":
    a2=read(f"RC17_{pre}_REPAIR_QA.json");o=read(f"RC17_{pre}_REJECTED_NARRATION_QA.json");z=read(f"RC17_{pre}_REPLACEMENT_NARRATION_QA.json")
    self.assertEqual(a2["source_sha256"],sha(D/"repair_scene_rc17.py"));self.assertEqual(a2["original_report_sha256"],sha(D/f"RC17_{pre}_REJECTED_NARRATION_QA.json"));self.assertEqual(a2["derived_report_sha256"],sha(D/f"RC17_{pre}_NARRATION_QA.json"))
    self.assertEqual(a2["attempts"][0]["report_sha256"],sha(D/f"RC17_{pre}_REPLACEMENT_NARRATION_QA.json"));self.assertTrue(z["all_exact_token_matches"])
    self.assertEqual(a2["preserved_scene_hashes"],[x["wav_sha256"] for x in o["scene_timeline"] if x["id"]!=a2["role"]])
    self.assertEqual(len(a2["preserved_scene_hashes"]),5);self.assertFalse(a2["release_authorized"])
if __name__=="__main__":unittest.main()
