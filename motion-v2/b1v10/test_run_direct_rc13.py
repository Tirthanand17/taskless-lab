"""RC13 December 1 runner tests."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import run_direct_rc13 as q
class DirectRunnerTests(unittest.TestCase):
 def test_lock(self):
  with tempfile.TemporaryDirectory() as tmp:
   w=Path(tmp)/"work";w.with_name("work.lock").mkdir()
   with self.assertRaises(FileExistsError):q.run(w,w,w,w,"ffmpeg")
   self.assertTrue(w.with_name("work.lock").exists())
 def test_scripts(self):
  from select_topics_rc12 import load,BANK,steps
  from visual_rc13p2 import groups_for
  for t in load(q.D/BANK):
   if t["id"] not in q.SCRIPTS:continue
   self.assertEqual(len(q.SCRIPTS[t["id"]]),6)
   v=[s["result"] for s in steps(t)]
   for i in range(7):self.assertTrue(groups_for(t["id"],i,v)[0])
 def test_partial_preserved(self):
  with tempfile.TemporaryDirectory() as tmp:
   w=Path(tmp)/"work";w.mkdir();(w/"counter_difference").mkdir();(w/"counter_difference/audio").mkdir()
   rows=q.load(q.D/"RC12_1201_SELECTION_QA.json")["selected"]
   with patch.object(q,"exact"),patch.object(q,"selection",return_value=rows),patch.object(q,"sha",return_value="a"*64),patch.object(q,"check_topic"):
    with self.assertRaises(ValueError):q.run(w,w,w,w,"ffmpeg")
   self.assertTrue((w/"counter_difference/audio").exists());self.assertFalse((w/"RC13_BATCH_QA.json").exists());self.assertFalse(w.with_name("work.lock").exists())
 def test_actual_batch(self):
  r=q.load(q.D/"RC13_DEC01_BATCH_QA.json")
  self.assertEqual(r["runner_sha256"],q.sha(q.D/"run_direct_rc13.py"))
  self.assertEqual(r["selection_sha256"],q.sha(q.D/"RC12_1201_SELECTION_QA.json"))
  self.assertEqual([x["frames"] for x in r["slots"]],[396,2897,404])
  self.assertEqual(r["generated_stages"],3);self.assertEqual(r["recovered_stages"],3)
  self.assertEqual(r["adopted_verified_videos"],1);self.assertEqual(r["release_ready_count"],0)
  self.assertEqual(r["slots"][1]["report_sha256"],q.sha(q.D/"RC13_UNION_GDI_LONG_QA.json"))
  rr=q.load(q.D/"RC13_DEC01_RECOVERY_QA.json")
  self.assertEqual(rr["failed_capture_sha256"],q.sha(q.D/"RC13_COUNTER_REJECTED_QA.json"))
  self.assertEqual(rr["audio_report_sha256"],q.sha(q.D/"RC13_COUNTER_NARRATION_QA.json"))
  self.assertEqual(rr["capture_report_sha256"],q.sha(q.D/"RC13_COUNTER_CAPTURE_QA.json"))
  self.assertEqual(rr["render_report_sha256"],q.sha(q.D/"RC13_COUNTER_SHORT_QA.json"))
  for row,pre in [(r["slots"][0],"COUNTER"),(r["slots"][2],"PARTITION")]:
   v=q.load(q.D/f"RC13_{pre}_SHORT_QA.json");c=q.load(q.D/f"RC13_{pre}_CAPTURE_QA.json");n=q.load(q.D/f"RC13_{pre}_NARRATION_QA.json")
   self.assertEqual(row["report_sha256"],q.sha(q.D/f"RC13_{pre}_SHORT_QA.json"))
   self.assertEqual(row["video_sha256"],v["mp4_sha256"])
   self.assertEqual(row["capture_sha256"],c["capture_sha256"]);self.assertEqual(row["narration_sha256"],n["narration_sha256"])
   self.assertTrue(n["all_exact_token_matches"] and v["full_decode_pass"])
   self.assertEqual(c["transient_blank_frames"],[]);self.assertEqual(c["grab_retries"],[])
   self.assertLess(c["max_sample_lag_seconds"],.35)
   for name,h in c["source_sha256"].items():self.assertEqual(q.sha(q.D/name),h)
   for name,key in [(f"RC13_{pre}_CAPTURE_QA.json","capture_report_sha256"),(f"RC13_{pre}_NARRATION_QA.json","narration_report_sha256"),(f"RC13_{pre}_CREATIVE_BRIEF.json","creative_brief_sha256"),(f"RC13_{pre}_CAPTURE_RECEIPT.json","receipt_sha256"),("render_generic_rc13p3.py","render_source_sha256")]:self.assertEqual(q.sha(q.D/name),v[key])
   self.assertEqual(v["audio"]["decoded_samples"],v["frames"]*1600);self.assertEqual(v["audio"]["clipped_samples"],0)
   self.assertEqual(len(v["motion_checks"]),6);self.assertTrue(all(x["delta"]>.3 for x in v["motion_checks"]))
   self.assertFalse(row["release_authorized"])
  self.assertFalse(r["scheduler_verified"]);self.assertFalse(r["live_inventory_complete"])
if __name__=="__main__":unittest.main()
