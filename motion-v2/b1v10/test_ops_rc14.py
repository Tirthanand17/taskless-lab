"""Review package, synthetic retry and age-matched feedback tests."""
import csv,json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import capture_retry_rc14 as retry
from release_handoff_rc14 import cues,feedback
from production_review_rc6 import read,sha,D
from autopilot.test_branch1_age_matched_learning import sample,HEADER
class OpsTests(unittest.TestCase):
 def test_caption_timing(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"c.srt";p.write_text("1\n00:00:00,000 --> 00:00:01,000\nhello\n",encoding="utf8")
   self.assertEqual(cues(p,1),[{"start":0.0,"end":1.0,"text":"hello"}])
   with self.assertRaises(ValueError):cues(p,.5)
 def test_real_handoff(self):
  r=read("RC14_HANDOFF_QA.json");b=read("RC13_DEC01_BATCH_QA.json")
  self.assertEqual(r["source_sha256"],sha(D/"release_handoff_rc14.py"));self.assertEqual(r["source_batch_sha256"],sha(D/"RC13_DEC01_BATCH_QA.json"))
  self.assertEqual([x["caption_cues"] for x in r["items"]],[9,57,11])
  for row,base in zip(r["items"],b["slots"]):
   self.assertEqual(row["files"]["video.mp4"],base["video_sha256"]);self.assertFalse(row["release_authorized"])
   self.assertEqual(set(row["files"]),{"video.mp4","captions.srt","thumbnail.jpg","episode.json"})
  self.assertEqual(r["release_ready_count"],0)
 def test_feedback(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);feedback(None,p/"empty.json")
   self.assertEqual(json.loads((p/"empty.json").read_text())["recommendations"],[])
   c=p/"synthetic.csv"
   rows=[sample("short",cohort,i,72) for cohort in ("baseline","pilot") for i in range(5)]
   for r in rows:
    if r["cohort"]=="pilot":r["stayed_to_watch_pct"]="10"
   with c.open("w",newline="",encoding="utf8") as f:
    w=csv.DictWriter(f,fieldnames=HEADER);w.writeheader();w.writerows(rows)
   feedback(c,p/"test.json");r=json.loads((p/"test.json").read_text())
   self.assertFalse(r["audience_recovery_proven"]);self.assertFalse(r["change_cadence"])
   self.assertEqual(r["recommendations"][0]["delta_pp"],-10)
 def test_retry_unknown_failure_preserved(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);out=p/"capture"
   def fail(cmd,**kw):
    dst=Path(cmd[cmd.index("--out")+1]);dst.mkdir()
    (dst/"FAILURE_QA.json").write_text(json.dumps({"error":"actual fixture results differ","release_authorized":False}))
    raise subprocess.CalledProcessError(1,cmd)
   with patch.object(retry.tempfile,"gettempdir",return_value=tmp),patch.object(retry.subprocess,"run",side_effect=fail) as call:
    with self.assertRaises(ValueError):retry.run(p/"topic",p/"audio",out,"ffmpeg")
    self.assertEqual(call.call_count,1);self.assertFalse(out.exists());self.assertTrue((p/"capture.attempt-1/FAILURE_QA.json").exists())
 def test_retry_known_failure_bounded(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);out=p/"capture"
   def fail(cmd,**kw):
    dst=Path(cmd[cmd.index("--out")+1]);dst.mkdir()
    (dst/"FAILURE_QA.json").write_text(json.dumps({"error":"dedicated console minimized during capture","release_authorized":False}))
    raise subprocess.CalledProcessError(1,cmd)
   with patch.object(retry.tempfile,"gettempdir",return_value=tmp),patch.object(retry.subprocess,"run",side_effect=fail) as call,patch.object(retry.time,"sleep"):
    with self.assertRaises(ValueError):retry.run(p/"topic",p/"audio",out,"ffmpeg")
    self.assertEqual(call.call_count,3);self.assertFalse(out.exists());self.assertTrue(all((p/f"capture.attempt-{i}/FAILURE_QA.json").exists() for i in range(1,4)))
 def test_retry_timeout_not_retried(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   with patch.object(retry.tempfile,"gettempdir",return_value=tmp),patch.object(retry.subprocess,"run",side_effect=subprocess.TimeoutExpired("capture",600)) as call:
    with self.assertRaises(subprocess.TimeoutExpired):retry.run(p/"topic",p/"audio",p/"capture","ffmpeg")
    self.assertEqual(call.call_count,1)
 def test_replenishment(self):
  from replenish_rc14 import steps,BANK
  bank=read(BANK);r=read("RC14_REPLENISHMENT_QA.json")
  self.assertEqual(r["source_sha256"],sha(D/"replenish_rc14.py"));self.assertEqual(r["bank_sha256"],sha(D/BANK))
  self.assertEqual(r["history_rows"],191);self.assertEqual(r["historical_duplicates"],0)
  for t,x in zip(bank,r["selected"]):self.assertEqual(steps(t),x["experiment"])
  self.assertEqual(steps(bank[0])[3]["result"],"ValueError")
  self.assertEqual(steps(bank[1])[4]["result"],[None,0,0.0])
  self.assertEqual(steps(bank[2])[4]["result"],[True,False])
  self.assertFalse(r["capture_and_render_adapter_integrated"]);self.assertFalse(r["release_authorized"])
 def test_actual_retry_receipt(self):
  r=read("RC14_RETRY_SMOKE_QA.json");c=read("RC14_RETRY_SMOKE_CAPTURE_QA.json")
  self.assertEqual(r["source_sha256"],sha(D/"capture_retry_rc14.py"))
  self.assertEqual(r["capture_report_sha256"],sha(D/"RC14_RETRY_SMOKE_CAPTURE_QA.json"))
  self.assertTrue(r["adopted_after_copy_failure"])
  self.assertEqual(c["frames"],81);self.assertLess(c["max_sample_lag_seconds"],.35)
  self.assertEqual(c["transient_blank_frames"],[]);self.assertFalse(r["release_authorized"])
if __name__=="__main__":unittest.main()
