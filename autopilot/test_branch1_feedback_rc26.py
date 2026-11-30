import csv,datetime as dt,tempfile,unittest,json
from pathlib import Path
from autopilot.branch1_feedback_rc26 import *
from autopilot.test_branch1_age_matched_learning import sample
from autopilot.branch1_recovery import RecoveryRefused
NOW=dt.datetime(2026,11,30,tzinfo=UTC)
class Tests(unittest.TestCase):
    def write(self,path,head,rows):
        with path.open("w",newline="",encoding="utf8") as f:
            w=csv.DictWriter(f,fieldnames=head);w.writeheader();w.writerows(rows)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t)/"private";templates(q)
            r=feedback(q/"video_registry.csv",q/"studio_observations.csv",NOW)
            self.assertEqual(r["observations"],0);self.assertIsNone(r["analytics"]);self.assertFalse(r["audience_recovery_proven"])
    def test_actual_age_and_cohorts(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);reg=[];obs=[];start=NOW-dt.timedelta(hours=75)
            for fmt in ("short","long"):
                for cohort in ("baseline","pilot"):
                    for i in range(5):
                        for age in (24,72):
                            r=sample(fmt,cohort,i,age)
                            if age==24:reg.append({**{k:r[k] for k in REGISTRY_HEADER[:-1]},"actual_public_at_utc":iso(start)})
                            obs.append({**r,"observed_at_utc":iso(start+dt.timedelta(hours=age))})
            self.write(q/"reg.csv",REGISTRY_HEADER,reg);self.write(q/"obs.csv",OBS_HEADER,obs)
            r=feedback(q/"reg.csv",q/"obs.csv",NOW)
            self.assertEqual(r["coverage"],{"captured":40,"due":0,"missed":0,"upcoming":20})
            self.assertEqual(len(r["recommendations"]),2);self.assertFalse(r["audience_recovery_proven"])
            self.assertTrue(all(x["action"]=="RETAIN_AS_HYPOTHESIS_AND_REPLICATE" for x in r["recommendations"]))
            self.assertNotIn(reg[0]["video_id"],json.dumps(r))
            bad=[dict(x) for x in obs];bad[0]["age_hours"]="25";self.write(q/"obs.csv",OBS_HEADER,bad)
            with self.assertRaises(RecoveryRefused):feedback(q/"reg.csv",q/"obs.csv",NOW)
            bad=[dict(x) for x in obs];bad[0]["cohort"]="pilot";self.write(q/"obs.csv",OBS_HEADER,bad)
            with self.assertRaises(RecoveryRefused):feedback(q/"reg.csv",q/"obs.csv",NOW)
    def test_missed_window_not_backfilled(self):
        with tempfile.TemporaryDirectory() as t:
            q=Path(t);r=sample("short","baseline",0,24)
            self.write(q/"reg.csv",REGISTRY_HEADER,[{**{k:r[k] for k in REGISTRY_HEADER[:-1]},"actual_public_at_utc":iso(NOW-dt.timedelta(hours=80))}])
            self.write(q/"obs.csv",OBS_HEADER,[])
            self.assertEqual(feedback(q/"reg.csv",q/"obs.csv",NOW)["coverage"],{"captured":0,"due":1,"missed":1,"upcoming":1})
    def test_repo_path_rejected(self):
        with self.assertRaises(RecoveryRefused):templates(ROOT/"private")
if __name__=="__main__":unittest.main()
