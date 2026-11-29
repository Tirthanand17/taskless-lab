"""Capture recovery evidence and regression checks."""
import unittest
from production_review_rc6 import read,sha,D
class CaptureRecoveryTests(unittest.TestCase):
 def test_recovery_evidence(self):
  a=read("RC13_CAPTURE_RECOVERY_QA.json");c=read("RC13_UNION_GDI_CAPTURE_QA.json")
  self.assertEqual(a["accepted_capture_report_sha256"],sha(D/"RC13_UNION_GDI_CAPTURE_QA.json"))
  self.assertEqual(a["rejected_original_report_sha256"],sha(D/"RC13_UNION_REJECTED_TIMING_QA.json"))
  self.assertEqual(a["rejected_geometry_report_sha256"],sha(D/"RC13_UNION_MINIMIZED_QA.json"))
  self.assertIn("(199, 34)",a["minimized_window_error"])
  self.assertGreater(a["rejected_original_lag_seconds"],.35)
  self.assertEqual(c["frames"],580);self.assertEqual(c["fps"],6);self.assertEqual(c["dimensions"],[888,542])
  self.assertLess(c["max_sample_lag_seconds"],.35)
  self.assertAlmostEqual(max(abs(t-i/6) for i,t in enumerate(c["capture_times_seconds"])),c["max_sample_lag_seconds"],places=4)
  self.assertEqual(c["transient_blank_frames"],[]);self.assertEqual(c["grab_retries"],[])
  self.assertEqual([e["result"] for e in c["events"]][4],[3,4])
  for name,digest in c["source_sha256"].items():self.assertEqual(sha(D/name),digest)
  self.assertFalse(c["release_authorized"])
 def test_final_long(self):
  r=read("RC13_UNION_GDI_LONG_QA.json");a=read("RC13_UNION_GDI_AUDIT_QA.json");c=read("RC13_UNION_GDI_CAPTURE_QA.json")
  for n,k in [("RC13_UNION_GDI_CAPTURE_QA.json","capture_report_sha256"),("RC13_UNION_NARRATION_QA.json","narration_report_sha256"),("RC13_UNION_GDI_CREATIVE_BRIEF.json","creative_brief_sha256"),("RC13_UNION_GDI_CAPTURE_RECEIPT.json","receipt_sha256"),("render_generic_rc13p3.py","render_source_sha256"),("visual_rc13p2.py","visual_source_sha256")]:self.assertEqual(sha(D/n),r[k])
  self.assertEqual(r["capture_sha256"],c["capture_sha256"]);self.assertEqual(r["frames"],2897)
  self.assertEqual(r["audio"]["decoded_samples"],4635200);self.assertEqual(r["audio"]["clipped_samples"],0)
  self.assertEqual(r["display_rect"],[124,350,944,420]);self.assertEqual(r["caption_font_px"],56)
  self.assertEqual(len(r["motion_checks"]),6);self.assertTrue(all(m["delta"]>.3 for m in r["motion_checks"]))
  self.assertEqual(len(r["observed"]),10);self.assertTrue(all(m["error"]<4 for m in r["observed"]))
  self.assertTrue(r["full_decode_pass"]);self.assertFalse(r["release_authorized"])
  self.assertEqual(a["render_report_sha256"],sha(D/"RC13_UNION_GDI_LONG_QA.json"));self.assertEqual(a["audit_source_sha256"],sha(D/"audit_gdi_union_rc13.py"))
  self.assertEqual(a["capture_report_sha256"],sha(D/"RC13_UNION_GDI_CAPTURE_QA.json"));self.assertEqual(a["video_sha256"],r["mp4_sha256"]);self.assertFalse(a["release_authorized"])
if __name__=="__main__":unittest.main()
