"""Regression for the rejected 291-frame repair and non-mutating RC20 policy."""
import unittest
from repair_multi_rc20 import check_capture_duration,ALTERNATIVES
from repair_scene_rc19 import ALTERNATIVES as OLD
from autopilot.branch1_recovery import RecoveryRefused
class Tests(unittest.TestCase):
    def test_duration(self):
        for n in (291,295,4501,False):
            with self.assertRaises(RecoveryRefused):check_capture_duration(n)
        for n in (296,300,4500):check_capture_duration(n)
    def test_policy_isolated(self):
        self.assertNotEqual(OLD["sort_numeric_text"]["cause"],ALTERNATIVES["sort_numeric_text"]["cause"])
        self.assertNotEqual(OLD["sort_numeric_text"]["takeaway"],ALTERNATIVES["sort_numeric_text"]["takeaway"])
        self.assertEqual({k:v for k,v in OLD.items() if k!="sort_numeric_text"},{k:v for k,v in ALTERNATIVES.items() if k!="sort_numeric_text"})
    def test_registered_adapter(self):
        from review_queue_rc20 import ADAPTERS
        from batch_recovery_rc20 import batch
        self.assertIs(ADAPTERS["rc19"][1],batch)
if __name__=="__main__":unittest.main()
