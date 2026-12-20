from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/manim-video/scripts"))
from director_review import events


class DirectorTests(unittest.TestCase):
    def setUp(self):
        self.plan = {"beats":[{"intent":"预测","caption":"猜一猜"}, {"intent":"观察","answer":"零"}]}
        self.report = {"beats":[{"start":0,"speech_end":1},{"start":2,"answer_time":2.4}],
                       "shots":[{"start":1.5,"duration":.75,"reason":"平移"}]}

    def test_prediction_and_settle(self):
        items = events(self.plan,self.report,3,60)
        notes = {item[2]:item[4] for item in items}
        self.assertIn("运镜",notes["预测"])
        self.assertIn("0.15",notes["揭晓"])
        self.assertEqual(len(items),3)
        for item in items:
            self.assertTrue(all(0 <= t < 3 for t in item[-1]))

    def test_review_frame_warning(self):
        self.report["framing"] = {"issues":[dict(name="刻度",kind="出画",start=1,end=1.1)]}
        item, = [row for row in events(self.plan,self.report,3,60) if row[2]=="构图"]
        self.assertIn("刻度",item[3])
        self.assertIn(1,item[-1])

    def test_no_shots(self):
        self.report.pop("shots")
        self.assertTrue(all(not row[4] for row in events(self.plan,self.report,3,60)))

    def test_bad_range(self):
        self.report["shots"][0]["duration"]=10
        with self.assertRaises(ValueError):
            events(self.plan,self.report,3,60)

    def test_during_motion(self):
        self.report["shots"][0]["duration"]=1
        items = events(self.plan,self.report,3,60)
        self.assertTrue(any("仍在运动" in item[4] for item in items))
