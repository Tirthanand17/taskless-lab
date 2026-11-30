import datetime as dt,json,unittest
from replenish_rc27 import D,BANK,steps,load
from production_review_rc6 import sha
from visual_rc27 import panel
from review_queue_rc27 import plan,POLICY,ADAPTERS
from repair_multi_rc27 import check_capture_duration
from autopilot.branch1_ops_inventory_rc27 import registry
from autopilot.branch1_ops_inventory_rc22 import registry as old_registry
from autopilot.branch1_recovery import RecoveryRefused
class Tests(unittest.TestCase):
    def test_anchor(self):
        r=load(D/"RC27_SELECTION_20261207.json")
        self.assertEqual(r["bank_sha256"],sha(D/BANK));self.assertEqual(r["source_sha256"],sha(D/"replenish_rc27.py"))
        self.assertEqual(r["historical_duplicates"],0);self.assertFalse(r["release_authorized"])
        for t,row in zip(load(D/BANK),r["selected"]):self.assertEqual(steps(t),row["experiment"])
    def test_visual(self):
        for t in load(D/BANK):
            w,h=(704,510) if t["format"]=="long" else (824,390)
            v=[x["result"] for x in steps(t)]
            for i in range(7):
                for age in (0,6,12):self.assertEqual(panel(t["id"],i,v,w,h,age,.5).size,(w,h))
    def test_queue(self):
        p=load(POLICY);a,b,c,d=p["jobs"];clock=dt.date(2026,11,29)
        ledger={j["day"]:{"status":"COMPLETE","anchor_sha256":j["anchor_sha256"]} for j in (a,b)}
        self.assertEqual(plan(p,clock,ledger),c)
        self.assertEqual(c["anchor_sha256"],sha(D/c["anchor"]))
        ledger[c["day"]]={"status":"COMPLETE","anchor_sha256":c["anchor_sha256"]}
        self.assertEqual(plan(p,clock,ledger),d)
        self.assertEqual(d["anchor_sha256"],sha(D/d["anchor"]))
        self.assertEqual(set(ADAPTERS),{"rc17","rc19","rc22","rc27"})
    def test_inventory(self):
        old=old_registry();new=registry()
        self.assertEqual(len(new),len(old)+3)
        for k,v in old.items():self.assertEqual(new[k],v)
    def test_duration(self):
        with self.assertRaises(RecoveryRefused):check_capture_duration(291)
        check_capture_duration(342)
if __name__=="__main__":unittest.main()
