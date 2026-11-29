"""No-network RC14 inventory collision and completeness tests."""
from datetime import datetime,timezone
import unittest,json
from autopilot.branch1_ops_inventory_rc14 import scan,require_clear,TOPICS
from autopilot.test_branch1_owner_schedule_readonly_v6 import FakeOwnerYoutube
NOW=datetime(2026,11,29,tzinfo=timezone.utc)
KEY=next(iter(TOPICS));C={"episode_id":KEY,"title":"Where did the negative count go? #Shorts","publish_at_utc":"2026-12-01T05:30:00Z"}
class InventoryTests(unittest.TestCase):
    def test_clear_and_readonly(self):
        y=FakeOwnerYoutube();r=scan(y,[C],now=NOW)
        self.assertTrue(r["rows"][0]["clear"]);self.assertFalse(r["release_authorized"])
        self.assertEqual(r["uploads_scanned"],len(y.records))
        self.assertEqual(set(y.called),{"channels.list","playlistItems.list","videos.list"})
        self.assertNotIn("SECRET UNRELEASED TEST TITLE",json.dumps(r))
        for k in y.records:self.assertNotIn(k,json.dumps(r))
    def test_duplicate_and_occupied(self):
        y=FakeOwnerYoutube();r=next(iter(y.records.values()));r["snippet"]["title"]="Python Counter subtraction example";r["status"]["publishAt"]=C["publish_at_utc"]
        a=scan(y,[C],now=NOW)["rows"][0]
        self.assertEqual(a["title_matches"],1);self.assertEqual(a["occupied_slot_count"],1);self.assertFalse(a["clear"])
        with self.assertRaises(ValueError):require_clear(y,{"id":KEY,"title":C["title"]},C["publish_at_utc"],NOW)
    def test_incomplete_and_wrong_channel(self):
        for failure in ("wrong","missing","loop"):
            y=FakeOwnerYoutube()
            if failure=="wrong":y.channel="UC"+"X"*22
            if failure=="missing":y.omit_video=next(iter(y.records))
            if failure=="loop":y.repeat_token=True
            with self.assertRaises(ValueError):scan(y,[C],now=NOW)
    def test_past_slot(self):
        with self.assertRaises(ValueError):scan(FakeOwnerYoutube(),[{**C,"publish_at_utc":"2026-11-01T05:30:00Z"}],now=NOW)
    def test_legacy_scope_unchanged(self):
        y=FakeOwnerYoutube();require_clear(y,{"id":"legacy"},C["publish_at_utc"],NOW);self.assertEqual(y.called,[])
if __name__=="__main__":unittest.main()
