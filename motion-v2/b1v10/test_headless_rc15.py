"""RC15 headless capture and rendering regression evidence."""
import unittest
from production_review_rc6 import read,sha,D
from replenish_rc14 import steps,BANK
from visual_rc15 import panel
from narration_daily_rc9 import normalized
from revise_sum_rc15 import SCRIPT
class HeadlessTests(unittest.TestCase):
 def test_all_layouts(self):
  for t in read(BANK):
   v=[s["result"] for s in steps(t)];w,h=(704,510) if t["format"]=="long" else (824,390)
   for i in range(7):
    for age in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,age,.5).size,(w,h))
 def test_real_shorts(self):
  a=read("RC15_SHORTS_REVIEW_QA.json")
  self.assertEqual(a["audit_source_sha256"],sha(D/"audit_headless_rc15.py"));self.assertEqual(a["runner_source_sha256"],sha(D/"run_headless_rc15.py"))
  self.assertEqual(a["verified_frames"],779);self.assertEqual(a["headless_capture_frames"],157);self.assertFalse(a["complete_daily_batch"])
  self.assertEqual(a["selection_sha256"],sha(D/"RC14_REPLENISHMENT_QA.json"))
  for row,pre,frames in zip(a["items"],("ZIP","DICT"),(378,401)):
   r=read(f"RC15_{pre}_SHORT_QA.json");c=read(f"RC15_{pre}_CAPTURE_QA.json");n=read(f"RC15_{pre}_NARRATION_QA.json")
   self.assertEqual(c["method"],"xvfb_xterm_ffmpeg_live");self.assertEqual(c["dimensions"],[900,540]);self.assertEqual(c["transient_blank_frames"],[])
   self.assertLess(c["max_sample_lag_seconds"],.35);self.assertEqual(len(c["capture_times_seconds"]),c["frames"])
   self.assertAlmostEqual(max(abs(t-i/6) for i,t in enumerate(c["capture_times_seconds"])),c["max_sample_lag_seconds"],places=4)
   for name,h in c["source_sha256"].items():self.assertEqual(sha(D/name),h)
   self.assertEqual(row["render_report_sha256"],sha(D/f"RC15_{pre}_SHORT_QA.json"))
   for name,k in [(f"RC15_{pre}_CAPTURE_QA.json","capture_report_sha256"),(f"RC15_{pre}_NARRATION_QA.json","narration_report_sha256"),(f"RC15_{pre}_CREATIVE_BRIEF.json","creative_brief_sha256"),(f"RC15_{pre}_CAPTURE_RECEIPT.json","receipt_sha256"),("render_headless_rc15.py","render_source_sha256"),("visual_rc15.py","visual_source_sha256")]:self.assertEqual(sha(D/name),r[k])
   self.assertEqual(r["frames"],frames);self.assertEqual(r["audio"]["decoded_samples"],frames*1600);self.assertEqual(r["audio"]["clipped_samples"],0)
   self.assertTrue(n["all_exact_token_matches"] and r["full_decode_pass"]);self.assertEqual(len(r["motion_checks"]),6)
   self.assertTrue(all(x["delta"]>.3 for x in r["motion_checks"]));self.assertTrue(all(x["error"]<4 for x in r["observed"]))
   self.assertFalse(row["release_authorized"])
 def test_numeric_review(self):
  a=read("RC15_SUM_NUMERIC_QA.json");v=read("RC15_SUM_REVISION_QA.json");n=read("RC15_SUM_OBSERVED_NARRATION_QA.json");r=read("RC15_SUM_DERIVED_NARRATION_QA.json")
  self.assertEqual(a["source_sha256"],sha(D/"numeric_caption_revision_rc15.py"));self.assertEqual(v["source_sha256"],sha(D/"revise_sum_rc15.py"))
  self.assertEqual(a["source_revision_sha256"],sha(D/"RC15_SUM_REVISION_QA.json"));self.assertEqual(a["source_report_sha256"],sha(D/"RC15_SUM_OBSERVED_NARRATION_QA.json"));self.assertEqual(a["derived_report_sha256"],sha(D/"RC15_SUM_DERIVED_NARRATION_QA.json"))
  self.assertEqual(v["rejected_narration_sha256"],sha(D/"RC15_SUM_REJECTED_NARRATION_QA.json"))
  self.assertEqual([x["id"] for x in n["scene_timeline"] if not x["exact_token_match"]],["demonstration"])
  for x,y in zip(n["scene_timeline"],r["scene_timeline"]):
   self.assertEqual(x["recognized"],y["recognized"]);self.assertEqual(x["wav_sha256"],y["wav_sha256"])
   self.assertEqual(normalized(y["expected"]),normalized(y["recognized"]))
  for k in ("narration_sha256","captions_sha256","word_captions_sha256"):self.assertEqual(n[k],r[k])
  self.assertTrue(r["all_exact_token_matches"]);self.assertFalse(r["release_authorized"])
  self.assertEqual(r["frames_at_30fps"],2727)
 def test_failed_clock_preserved(self):
  for pre in ("STARTUP","BURST","LONG"):
   x=read(f"RC15_{pre}_REJECTED_CLOCK_QA.json")
   self.assertEqual(x["error"],"capture timing drift")
   self.assertGreaterEqual(max(abs(t-i/6) for i,t in enumerate(x["times"])),.35)
   self.assertFalse(x["release_authorized"])
if __name__=="__main__":unittest.main()
