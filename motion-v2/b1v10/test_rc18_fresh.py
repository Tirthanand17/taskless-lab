"""Actual fresh non-adopt Task Scheduler regression receipt."""
import unittest,datetime
from production_review_rc6 import read,sha,D
class FreshRun(unittest.TestCase):
 def test_fresh_task(self):
  a=read("RC18_FRESH_BATCH_QA.json");s=read("RC18_FRESH_TASK_QA.json");j=read("RC18_FRESH_STATE_QA.json");osr=read("RC18_FRESH_OS_QA.json")
  self.assertEqual(s["status"],"COMPLETE");self.assertFalse(s["adopt_only"]);self.assertFalse(a["adopt_only"]);self.assertTrue(a["complete_daily_batch"]);self.assertEqual(a["failures"],[])
  self.assertEqual(s["batch_sha256"],sha(D/"RC18_FRESH_BATCH_QA.json"));self.assertEqual(s["launcher_sha256"],sha(D/"scheduled_recovery_rc17.py"));self.assertEqual(a["source_sha256"],sha(D/"batch_recovery_rc17.py"))
  self.assertEqual(osr["last_task_result"],0);self.assertEqual(osr["task_report_sha256"],sha(D/"RC18_FRESH_TASK_QA.json"))
  self.assertEqual([x["mode"] for x in a["items"]],["normal","explicit_scene_repair","explicit_scene_repair"])
  self.assertEqual([x["frames"] for x in a["items"]],[313,2463,350]);self.assertEqual(a["verified_frames"],3126);self.assertEqual(a["capture_frames"],626)
  self.assertEqual(j["stages"]["left_join_filter/audio"]["status"],"FAILED");self.assertEqual(j["stages"]["list_shared_rows/audio"]["status"],"FAILED")
  self.assertEqual(a["release_ready_count"],0);self.assertEqual(a["youtube_uploads"],0);self.assertEqual(a["youtube_schedules"],0)
  old=read("RC17_BATCH_QA.json")
  for x,y,pre in zip(a["items"],old["items"],("ALL","JOIN","LIST")):
   self.assertNotEqual(x["video_sha256"],y["video_sha256"]);self.assertNotEqual(x["capture_sha256"],y["capture_sha256"])
   c=read(f"RC18_FRESH_{pre}_CAPTURE_QA.json");n=read(f"RC18_FRESH_{pre}_NARRATION_QA.json");v=read(f"RC18_FRESH_{pre}_RENDER_QA.json")
   for suffix,k in [("CAPTURE_QA","capture_report_sha256"),("NARRATION_QA","narration_report_sha256"),("RENDER_QA","render_report_sha256")]:self.assertEqual(sha(D/f"RC18_FRESH_{pre}_{suffix}.json"),x[k])
   self.assertEqual(v["mp4_sha256"],x["video_sha256"]);self.assertTrue(v["full_decode_pass"]);self.assertTrue(n["all_exact_token_matches"]);self.assertEqual(v["audio"]["clipped_samples"],0);self.assertEqual(c["transient_blank_frames"],[]);self.assertLess(c["max_sample_lag_seconds"],.35)
   if pre!="ALL":
    p=read(f"RC18_FRESH_{pre}_REPAIR_QA.json");self.assertEqual(sha(D/f"RC18_FRESH_{pre}_REPAIR_QA.json"),x["repair_report_sha256"]);self.assertEqual(p["original_report_sha256"],sha(D/f"RC18_FRESH_{pre}_REJECTED_QA.json"));self.assertEqual(p["attempts"][0]["report_sha256"],sha(D/f"RC18_FRESH_{pre}_REPLACEMENT_QA.json"));self.assertEqual(p["derived_report_sha256"],x["narration_report_sha256"]);self.assertEqual(len(p["preserved_scene_hashes"]),5);self.assertTrue(p["attempts"][0]["accepted"])
if __name__=="__main__":unittest.main()
