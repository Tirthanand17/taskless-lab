"""Measured RC13 animation and report provenance."""
import unittest
from production_review_rc6 import read,sha,D
from animate_results_rc13 import geometry,model,panel,KEYS
from select_topics_rc12 import steps,BANK,load
class AnimationTests(unittest.TestCase):
 def test_layouts(self):
  for t in load(D/BANK):
   if t["id"] not in KEYS:continue
   v=[s["result"] for s in steps(t)];w,h=(704,510) if t["format"]=="long" else (824,390)
   for i in range(7):
    for age in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,age,.5).size,(w,h))
 def test_actual_results(self):
  self.assertEqual(model("strip_chars",5,["","abcab",["a","b","c"],"ab",["","ab"],True])[0][1][1],["a","b"])
  self.assertEqual(model("bounded_deque",5,[[2,3,4],[1,2,3,4],3,[1,2,3],[2,3,4],False])[0][0][1],[1,2,3])
  self.assertEqual(model("count_missing",5,[2,[10,None,20,None],2,4,[4,2,2],False])[0][1][1],[2,2])
 def test_exact_exports(self):
  for pre,fmt,frames in (("STRIP","SHORT",415),("COUNT","LONG",1416),("DEQUE","SHORT",396)):
   r=read(f"RC13_{pre}_ANIMATION_QA.json");old=read(f"RC12_{pre}_{fmt}_QA.json");c=read(f"RC12_{pre}_CAPTURE_QA.json")
   self.assertEqual(r["source_sha256"],sha(D/"animate_results_rc13.py"))
   self.assertEqual(r["prior_report_sha256"],sha(D/f"RC12_{pre}_{fmt}_QA.json"))
   self.assertEqual(r["prior_sha256"],old["mp4_sha256"]);self.assertNotEqual(r["prior_sha256"],r["video_sha256"])
   self.assertEqual(r["capture_sha256"],c["capture_sha256"]);self.assertEqual(r["source_rect"],geometry(old))
   self.assertEqual(r["prior_reported_rect"],old["display_rect"])
   self.assertEqual(r["event_starts_frames"],old["event_starts_frames"])
   self.assertTrue(all(f/30>=t for f,t in zip(r["event_starts_frames"][1:],r["actual_event_times_seconds"])))
   self.assertEqual(r["frames"],frames);self.assertEqual(r["audio"],old["audio"])
   self.assertTrue(r["pcm_identical"] and r["full_decode_pass"])
   self.assertEqual(len(r["motion_checks"]),6);self.assertTrue(all(x["delta"]>.3 for x in r["motion_checks"]))
   self.assertEqual(len(r["source_checks"]),7);self.assertTrue(all(x["source_error"]<4 and x["caption_error"]<4 for x in r["source_checks"]))
   self.assertFalse(r["release_authorized"]);self.assertFalse(r["human_playback_approved"])
 def test_batch(self):
  r=read("RC13_ANIMATED_BATCH_QA.json")
  self.assertEqual(r["audit_source_sha256"],sha(D/"audit_animation_rc13.py"))
  self.assertEqual(r["prior_batch_sha256"],sha(D/"RC12_GENERIC_BATCH_QA.json"))
  self.assertEqual(r["verified_frames"],2227);self.assertEqual(r["release_ready_count"],0)
  for x,pre in zip(r["slots"],("STRIP","COUNT","DEQUE")):
   self.assertEqual(x["animation_report_sha256"],sha(D/f"RC13_{pre}_ANIMATION_QA.json"));self.assertFalse(x["release_authorized"])
if __name__=="__main__":unittest.main()
