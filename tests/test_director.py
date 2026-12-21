import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/manim-video/scripts"))
from director_review import compare_beat, events, load_report
from media_probe import file_sha256
from prepare_voice import digest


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

    def test_review_locates_visual_evidence_inside_the_beat(self):
        self.report["beats"][1].update(end=3,evidence=[{"time":2.25,"label":"两边都是 3"}])
        mark, = [item for item in events(self.plan,self.report,3,60) if item[2]=="关键画面"]
        self.assertTrue(2 <= mark[0] <= mark[1] <= 3)
        self.assertIn(2.25,mark[-1])
        self.assertIn("两边都是 3",mark[3])

    def test_no_shots(self):
        self.report.pop("shots")
        self.assertTrue(all(not row[4] for row in events(self.plan,self.report,3,60)))

    def report_for_clip(self, path, payload, start):
        plan = {"beats":[{"id":"sign","intent":"观察","caption":"余弦取负","action":"写负号"}]}
        path.write_bytes(payload)
        report = {"plan":digest(plan), "video_sha256":file_sha256(path),
                  "beats":[{"id":"sign","caption":"余弦取负","start":start,
                            "speech_end":3.8,"motion_end":3.8,"end":4}]}
        path.with_suffix(".beats.json").write_text(json.dumps(report),encoding="utf8")
        return plan

    def test_rejects_same_length_clip_with_a_different_fingerprint(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder) / "revised.mp4"
            plan = self.report_for_clip(video,b"copy-a",1)
            video.write_bytes(b"copy-b")
            with self.assertRaisesRegex(ValueError,"指纹不符"), patch("director_review.probe") as probe:
                load_report(video,plan,require_bound=True)
            probe.assert_not_called()

    def test_compare_anchors_each_clip_to_its_own_beat(self):
        with tempfile.TemporaryDirectory() as folder:
            old,new = Path(folder)/"原讲法.mp4",Path(folder)/"修订.mp4"
            plan = self.report_for_clip(old,b"old",.8)
            self.report_for_clip(new,b"new",1.25)
            info = {"streams":[{"codec_type":"video","duration":"4",
                                "avg_frame_rate":"60","width":1920,"height":1080}]}
            with patch("director_review.probe",return_value=info):
                out = compare_beat(new,plan,old,plan,"sign")
            page = out.read_text(encoding="utf8")
            metadata = page.split('id="data">',1)[1].split("</script>",1)[0]
            data = json.loads(metadata)
            self.assertEqual([f["start"] for f in data["films"]],[.8,1.25])
            self.assertEqual([f["sha256"] for f in data["films"]],
                             [file_sha256(old),file_sha256(new)])

    def test_bad_range(self):
        self.report["shots"][0]["duration"]=10
        with self.assertRaises(ValueError):
            events(self.plan,self.report,3,60)

    def test_during_motion(self):
        self.report["shots"][0]["duration"]=1
        items = events(self.plan,self.report,3,60)
        self.assertTrue(any("仍在运动" in item[4] for item in items))
