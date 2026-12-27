import unittest
import json
from pathlib import Path
from replay import Track, evaluate, occupation, run
from extract_scene import extract

C={"x_min":-2,"x_max":2,"y_min":-7,"y_max":7}

class ReplayTests(unittest.TestCase):
    def test_incoming_both_directions(self):
        pos=occupation(Track("a",-24,-5.25,4,8),C)[0]
        neg=occupation(Track("b",24,5.25,4,-8),C)[0]
        self.assertEqual(pos,neg)
        self.assertEqual(pos,(2.5,3.5))
    def test_occupied_stationary(self):
        self.assertEqual(evaluate([Track("a",0,0,4,0)],C,6)["label"],"MODEL CONFLICT")
    def test_away(self):
        self.assertEqual(evaluate([Track("a",12,0,4,8)],C,6)["label"],"NO CONFLICT IN MODEL")
    def test_outside_road(self):
        self.assertEqual(evaluate([Track("a",0,10,4,0,width=1)],C,6)["label"],"NO CONFLICT IN MODEL")
    def test_exact_boundary(self):
        self.assertEqual(evaluate([Track("a",-52,0,4,8)],C,6)["label"],"MODEL CONFLICT")
    def test_missing_stale_or_nonfinite(self):
        for t in (Track("u",0,0,4,0,age=.51),Track("u",0,0,4,float("nan")),Track("u",0,0,4,0,observed=False)):
            self.assertEqual(evaluate([t],C,6)["label"],"DATA UNAVAILABLE")
        self.assertEqual(evaluate([],C,6,complete=False)["label"],"DATA UNAVAILABLE")
    def test_uncertain_expands_occupancy(self):
        self.assertEqual(evaluate([Track("u",-10,0,4,0,uncertainty=7)],C,6)["label"],"MODEL CONFLICT")
    def test_stop_signal(self):
        self.assertEqual(evaluate([],C,6,"stop")["label"],"SIGNAL STOP")
        self.assertEqual(evaluate([],C,6,"unknown")["label"],"DATA UNAVAILABLE")
    def test_conflict_takes_precedence_but_preserves_uncertainty(self):
        r=evaluate([Track("a",0,0,4,0),Track("u",0,0,4,0,observed=False)],C,6)
        self.assertEqual(r["label"],"MODEL CONFLICT");self.assertTrue(r["uncertain"])
    def test_bad_window(self):
        with self.assertRaises(ValueError): evaluate([],C,0)
    def test_fixture_and_labels(self):
        data=json.loads(Path("scene_geometry.json").read_text())
        self.assertEqual(data["crossing"],C)
        self.assertEqual(data["source_counts"]["procedural_links"],118)
        self.assertEqual(data["source_counts"]["declared_actuators"],0)
        self.assertEqual([r["label"] for r in run()],["MODEL CONFLICT","MODEL CONFLICT","MODEL CONFLICT","NO CONFLICT IN MODEL","DATA UNAVAILABLE","DATA UNAVAILABLE","SIGNAL STOP","MODEL CONFLICT"])
if __name__=="__main__": unittest.main()
