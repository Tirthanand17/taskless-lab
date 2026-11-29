"""Offline coverage of the expanded owner inventory guard."""
import unittest
from datetime import datetime,timezone
from autopilot.branch1_ops_inventory_rc22 import registry,scan,require_clear
from autopilot.test_branch1_owner_schedule_readonly_v6 import FakeOwnerYoutube
NOW=datetime(2026,11,29,tzinfo=timezone.utc)
class Tests(unittest.TestCase):
    def test_all_18(self):
        self.assertEqual(len(registry()),18)
        for key in registry():
            y=FakeOwnerYoutube()
            r=scan(y,[{"episode_id":key,"title":"Synthetic unique review title","publish_at_utc":"2026-12-06T05:30:00Z"}],now=NOW)
            self.assertTrue(r["rows"][0]["clear"]);self.assertFalse(r["release_authorized"])
            self.assertEqual(set(y.called),{"channels.list","playlistItems.list","videos.list"})
    def test_new_aliases_block(self):
        for key,aliases in registry().items():
            if not key.startswith("fm_20261206_"):continue
            y=FakeOwnerYoutube();next(iter(y.records.values()))["snippet"]["title"]="Tutorial "+aliases[0]
            with self.assertRaises(ValueError):require_clear(y,{"id":key,"title":"Unique title"},"2026-12-06T05:30:00Z",NOW)
if __name__=="__main__":unittest.main()
