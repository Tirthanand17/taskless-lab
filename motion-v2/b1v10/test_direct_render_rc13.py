"""RC13 direct native animation and extended lesson evidence."""
import unittest
from production_review_rc6 import read,sha,D
from select_topics_rc12 import load,BANK,steps
from visual_rc13p2 import panel,groups_for
from extend_union_rc13 import SCRIPT
class DirectRenderTests(unittest.TestCase):
 def test_all_layouts(self):
  for t in load(D/BANK):
   v=[s["result"] for s in steps(t)];w,h=(704,510) if t["format"]=="long" else (824,390)
   for i in range(7):
    for age in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,age,.5).size,(w,h))
 def test_union_results(self):
  t=next(x for x in load(D/BANK) if x["id"]=="union_duplicates");v=[s["result"] for s in steps(t)]
  self.assertEqual(v[0],["A","B","C"]);self.assertEqual(v[3],["A","A","B","C"])
  self.assertEqual(groups_for(t["id"],5,v)[0][0][1],[3]);self.assertEqual(groups_for(t["id"],5,v)[0][1][1],[4])
  self.assertGreater(sum(len(s.split()) for s in SCRIPT),250)
 def test_exact_extension(self):
  e=read("RC13_UNION_EXTENSION_QA.json");n=read("RC13_UNION_NARRATION_QA.json")
  self.assertEqual(e["selection_sha256"],sha(D/"RC12_1201_SELECTION_QA.json"));self.assertEqual(e["script_source_sha256"],sha(D/"extend_union_rc13.py"))
  self.assertEqual(e["spec_sha256"],n["spec_sha256"]);self.assertEqual(n["recognized_words"],268)
  self.assertEqual(n["frames_at_30fps"],2897);self.assertTrue(n["all_exact_token_matches"])
  self.assertFalse(e["release_authorized"])
 def test_direct_portrait(self):
  r=read("RC13_DIRECT_STRIP_SHORT_QA.json");old=read("RC12_STRIP_SHORT_QA.json")
  for n,k in [("RC12_STRIP_CAPTURE_QA.json","capture_report_sha256"),("RC12_STRIP_NARRATION_QA.json","narration_report_sha256"),("RC13_DIRECT_STRIP_CREATIVE_BRIEF.json","creative_brief_sha256"),("RC13_DIRECT_STRIP_CAPTURE_RECEIPT.json","receipt_sha256"),("render_generic_rc13p2.py","render_source_sha256"),("visual_rc13p2.py","visual_source_sha256")]:self.assertEqual(sha(D/n),r[k])
  self.assertEqual(r["frames"],415);self.assertEqual(r["audio"]["decoded_samples"],664000)
  self.assertEqual(r["audio"]["clipped_samples"],0);self.assertTrue(r["full_decode_pass"])
  self.assertEqual(r["display_rect"],[118,902,730,414]);self.assertEqual(r["capture_sha256"],old["capture_sha256"])
  self.assertEqual(r["caption_font_px"],58);self.assertEqual(len(r["motion_checks"]),6)
  self.assertTrue(all(m["delta"]>.3 for m in r["motion_checks"]))
  self.assertTrue(all(m["error"]<4 for m in r["observed"]))
  self.assertFalse(r["release_authorized"])
 def test_rejected_capture(self):
  c=read("RC13_UNION_REJECTED_TIMING_QA.json")
  self.assertGreater(c["max_sample_lag_seconds"],.35)
if __name__=="__main__":unittest.main()
