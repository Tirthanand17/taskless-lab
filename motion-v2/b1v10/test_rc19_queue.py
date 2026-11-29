"""RC19 multi-date queue and actual multi-scene audio evidence."""
import datetime as dt,unittest,copy
from production_review_rc6 import read,sha,D
from replenish_rc19 import BANK,steps
from visual_rc19 import panel
from review_queue_rc19p2 import plan
from repair_scene_rc19 import ALTERNATIVES
class Tests(unittest.TestCase):
 def test_two_selections(self):
  bank=read(BANK);self.assertEqual(len(bank),6);self.assertEqual(len({t["id"] for t in bank}),6)
  for day,pre in (("2026-12-04","20261204"),("2026-12-05","20261205")):
   r=read("RC19_SELECTION_"+pre+".json");self.assertEqual(r["day"],day);self.assertEqual(r["source_sha256"],sha(D/"replenish_rc19.py"));self.assertEqual(r["bank_sha256"],sha(D/BANK))
   self.assertEqual(r["historical_duplicates"],0);self.assertFalse(r["release_authorized"])
   for t,x in zip([t for t in bank if t["day"]==day],r["selected"]):self.assertEqual(steps(t),x["experiment"])
 def test_layouts(self):
  for t in read(BANK):
   w,h=(704,510) if t["format"]=="long" else (824,390)
   v=[x["result"] for x in steps(t)]
   for i in range(7):
    for a in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,a,.5).size,(w,h))
 def test_queue_two_days(self):
  p=read("RC19_REVIEW_QUEUE_POLICY.json");a,b=p["jobs"];clock=dt.date(2026,11,29)
  self.assertEqual(plan(p,clock,{}),a)
  ledger={a["day"]:{"anchor_sha256":a["anchor_sha256"],"status":"FAILED"}}
  self.assertEqual(plan(p,clock,ledger),b)
  ledger[b["day"]]={"anchor_sha256":b["anchor_sha256"],"status":"COMPLETE"}
  self.assertIsNone(plan(p,clock,ledger))
  p2=copy.deepcopy(p);p2["jobs"][1]["topics"][0]=p2["jobs"][0]["topics"][0]
  with self.assertRaises(ValueError):plan(p2,clock,{})
 def test_actual_multi_scene_repair(self):
  a=read("RC19_SORT_MULTI_REPAIR_QA.json");n=read("RC19_SORT_ORIGINAL_NARRATION_QA.json");r=read("RC19_SORT_REPAIRED_NARRATION_QA.json")
  self.assertEqual(a["source_sha256"],sha(D/"repair_multi_rc19.py"))
  self.assertEqual(a["selection_sha256"],sha(D/"RC19_SELECTION_20261204.json"))
  self.assertEqual(a["original_report_sha256"],sha(D/"RC19_SORT_ORIGINAL_NARRATION_QA.json"));self.assertEqual(a["derived_report_sha256"],sha(D/"RC19_SORT_REPAIRED_NARRATION_QA.json"))
  self.assertEqual([x["role"] for x in a["repairs"]],["cause","takeaway"])
  self.assertEqual(len(a["preserved_scene_hashes"]),4);self.assertTrue(r["all_exact_token_matches"]);self.assertFalse(r["release_authorized"])
  for x in a["repairs"]:
   q=read("RC19_SORT_"+x["role"].upper()+"_REPLACEMENT_QA.json")
   self.assertEqual(x["report_sha256"],sha(D/("RC19_SORT_"+x["role"].upper()+"_REPLACEMENT_QA.json")));self.assertTrue(q["all_exact_token_matches"])
  for i in (0,1,3,4):self.assertEqual(n["scene_timeline"][i]["wav_sha256"],r["scene_timeline"][i]["wav_sha256"])
 def test_credential_block(self):
  r=read("RC19_OAUTH_QA.json");self.assertEqual(r["status"],"OWNER_INVENTORY_UNVERIFIED");self.assertEqual(r["error_type"],"OAuthRefreshError");self.assertFalse(r["release_authorized"])
if __name__=="__main__":unittest.main()
