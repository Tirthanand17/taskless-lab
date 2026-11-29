"""Offline tests of the new date-bound candidate registry."""
import unittest
from datetime import datetime,timezone
from autopilot.branch1_ops_inventory_rc19 import registry,scan,require_clear
from autopilot.test_branch1_owner_schedule_readonly_v6 import FakeOwnerYoutube
NOW=datetime(2026,11,29,tzinfo=timezone.utc)
class Tests(unittest.TestCase):
 def test_registry(self):
  r=registry();self.assertEqual(len(r),15)
  for k,aliases in r.items():
   self.assertTrue(aliases)
   yt=FakeOwnerYoutube()
   result=scan(yt,[{"episode_id":k,"title":"Synthetic unique review title","publish_at_utc":"2026-12-04T05:30:00Z"}],now=NOW)
   self.assertTrue(result["rows"][0]["clear"]);self.assertFalse(result["release_authorized"])
 def test_rc19_aliases(self):
  for k,aliases in registry().items():
   if not k.startswith(("fm_20261204_","fm_20261205_")):continue
   yt=FakeOwnerYoutube();next(iter(yt.records.values()))["snippet"]["title"]="Tutorial "+aliases[0]
   with self.assertRaises(ValueError):require_clear(yt,{"id":k,"title":"Unique title"},"2026-12-04T05:30:00Z",NOW)
if __name__=="__main__":unittest.main()
