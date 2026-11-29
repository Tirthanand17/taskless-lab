"""RC18 local queue and exact-media handoff regression tests."""
import copy,datetime as dt,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from production_review_rc6 import read,sha,D
import review_queue_rc18 as q
from release_handoff_rc18 import BATCHES
from scripts.publish_youtube import approval_allows_exact_video
class QueueTests(unittest.TestCase):
 def setUp(self):
  self.p=read("RC18_REVIEW_QUEUE_POLICY.json")
  self.j={"day":"2026-12-04","adapter":"rc17","anchor":"RC99_SELECTION_QA.json","anchor_sha256":"a"*64,"topics":[{"id":"new_alpha","title":"Alpha numerical matrix property","aliases":["alpha matrix property"]},{"id":"new_beta","title":"Beta graph traversal property","aliases":["beta graph traversal"]},{"id":"new_gamma","title":"Gamma string parsing property","aliases":["gamma string parsing"]}]}
  self.clock=dt.date(2026,11,29)
 def test_empty_policy(self):
  self.assertIsNone(q.plan(self.p,self.clock,{}))
  self.assertGreaterEqual(len(self.p["reserved"]),9)
 def test_new_job_and_completed_noop(self):
  self.p["jobs"]=[self.j]
  self.assertEqual(q.plan(self.p,self.clock,{}),self.j)
  for s in ("RUNNING","COMPLETE","FAILED"):
   self.assertIsNone(q.plan(self.p,self.clock,{self.j["day"]:{"anchor_sha256":"a"*64,"status":s}}))
  self.assertIsNone(q.plan(self.p,dt.date(2026,12,5),{}))
 def test_reserved_id_and_alias_rejected(self):
  for t in (self.p["reserved"][0],{**self.p["reserved"][0],"id":"new_alias"}):
   p=copy.deepcopy(self.p);j=copy.deepcopy(self.j);j["topics"][0]=t;p["jobs"]=[j]
   with self.assertRaises(ValueError):q.plan(p,self.clock,{})
 def test_queue_reject_bad_authority(self):
  for key,value in (("adapter","powershell"),("anchor","../bad.json"),("day","2026-12-32"),("anchor_sha256","abc")):
   p=copy.deepcopy(self.p);p["jobs"]=[{**self.j,key:value}]
   with self.assertRaises(ValueError):q.plan(p,self.clock,{})
 def test_queue_tick_noop_no_execution(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)
   with patch.object(q,"ADAPTERS",{"rc17":(lambda *a:self.fail("selection executed"),lambda *a:self.fail("production executed"))}):
    r=q.tick(p,p,"ffmpeg",self.clock)
   self.assertEqual(r["status"],"NO_FRESH_REGISTERED_SELECTION")
   self.assertFalse((p/"QUEUE_LEDGER.json").exists());self.assertFalse((p/"queue.lock").exists())
   self.assertEqual(r["youtube_uploads"],0)
 def test_actual_handoffs(self):
  for date,prefix in (("2026-12-02","DEC02"),("2026-12-03","DEC03")):
   r=read(f"RC18_{prefix}_HANDOFF_QA.json");b=read(BATCHES[date][0])
   self.assertEqual(r["source_batch_sha256"],sha(D/BATCHES[date][0]));self.assertEqual(r["source_sha256"],sha(D/"release_handoff_rc18.py"))
   self.assertEqual(r["day"],date);self.assertEqual(r["release_ready_count"],0)
   self.assertEqual(r["youtube_uploads"],0);self.assertEqual(r["youtube_schedules"],0)
   for x,y in zip(r["items"],b["items"]):
    self.assertEqual(x["episode_id"],y["episode_id"]);self.assertEqual(x["files"]["video.mp4"],y["video_sha256"]);self.assertEqual(x["files"]["captions.srt"],y["captions_sha256"])
    self.assertEqual(set(x["files"]),{"video.mp4","captions.srt","thumbnail.jpg","episode.json"})
    self.assertFalse(x["release_authorized"]);self.assertFalse(approval_allows_exact_video({"approved_video_sha256":x["files"]["video.mp4"]},x["files"]["video.mp4"]))
 def test_actual_empty_queue(self):
  r=read("RC18_QUEUE_NOOP_QA.json")
  self.assertEqual(r["policy_sha256"],sha(D/"RC18_REVIEW_QUEUE_POLICY.json"));self.assertEqual(r["status"],"NO_FRESH_REGISTERED_SELECTION");self.assertEqual(r["queued_jobs"],0)
if __name__=="__main__":unittest.main()
