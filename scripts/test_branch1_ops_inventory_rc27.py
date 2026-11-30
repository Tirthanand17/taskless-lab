import unittest
from datetime import datetime,timezone
from scripts.branch1_ops_inventory_rc27 import candidates,check
from autopilot.test_branch1_owner_schedule_readonly_v6 import FakeOwnerYoutube,_Api,_Call
class FakeProbeYoutube(FakeOwnerYoutube):
    def channels(self):
        owner=self
        class ProbeApi(_Api):
            def list(self,**kwargs):
                if kwargs=={"part":"id","mine":True,"maxResults":2}:
                    owner.called.append("channels.list")
                    return _Call(lambda:{"items":[{"id":owner.channel}]})
                return super().list(**kwargs)
        return ProbeApi(self,"channels")
class Tests(unittest.TestCase):
    def test_registered_dates(self):
        for day in ("2026-12-04","2026-12-05","2026-12-06","2026-12-07"):
            self.assertEqual(len(candidates(day)),3)
        with self.assertRaises(ValueError):candidates("2026-12-08")
    def test_exact_owner(self):
        y=FakeProbeYoutube();r=check(y,"2026-12-07",datetime(2026,11,29,tzinfo=timezone.utc))
        self.assertTrue(r["no_youtube_mutations"]);self.assertFalse(r["release_authorized"])
        self.assertEqual(set(y.called),{"channels.list","playlistItems.list","videos.list"})
        y=FakeProbeYoutube();y.channel="UC"+"X"*22
        with self.assertRaises(ValueError):check(y,"2026-12-07",datetime(2026,11,29,tzinfo=timezone.utc))
if __name__=="__main__":unittest.main()
