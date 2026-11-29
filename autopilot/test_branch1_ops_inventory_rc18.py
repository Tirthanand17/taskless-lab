"""RC18 nine-candidate live guard; fake-only API, never mutates YouTube."""
import unittest
from datetime import datetime,timezone
from autopilot.branch1_ops_inventory_rc18 import TOPICS,scan,require_clear
from autopilot.test_branch1_owner_schedule_readonly_v6 import FakeOwnerYoutube
NOW=datetime(2026,11,29,tzinfo=timezone.utc)
class InventoryTests(unittest.TestCase):
 def test_all_nine_ids(self):
  self.assertEqual(len(TOPICS),9)
  for k in TOPICS:
   c={"episode_id":k,"title":"Synthetic unique review title","publish_at_utc":"2026-12-03T05:30:00Z"}
   yt=FakeOwnerYoutube();r=scan(yt,[c],now=NOW)
   self.assertTrue(r["rows"][0]["clear"]);self.assertFalse(r["release_authorized"])
   self.assertEqual(set(yt.called),{"channels.list","playlistItems.list","videos.list"})
 def test_new_aliases_block(self):
  for k,aliases in TOPICS.items():
   yt=FakeOwnerYoutube();next(iter(yt.records.values()))["snippet"]["title"]="Tutorial "+aliases[0]
   with self.assertRaises(ValueError):require_clear(yt,{"id":k,"title":"Unique title"},"2026-12-03T05:30:00Z",NOW)
 def test_new_slot_blocks_and_incomplete_blocks(self):
  k="fm_20261203_left_join_filter_long"
  for mode in ("slot","incomplete","wrong"):
   yt=FakeOwnerYoutube()
   if mode=="slot":next(iter(yt.records.values()))["status"]["publishAt"]="2026-12-03T10:30:00Z"
   if mode=="incomplete":yt.omit_video=next(iter(yt.records))
   if mode=="wrong":yt.channel="UC"+"X"*22
   with self.assertRaises(ValueError):require_clear(yt,{"id":k,"title":"Unique title"},"2026-12-03T10:30:00Z",NOW)
if __name__=="__main__":unittest.main()
