"""Narration, timing, reading order and physics tests for the continuous workflow."""
from copy import deepcopy
import io
import json
from contextlib import redirect_stdout
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/manim-video"
APEX = SKILL / "examples/apex"
sys.path.insert(0, str(SKILL / "scripts"))
from narration_check import read_plan, suggestions, validate
from pacing_check import review, timestamp
from prepare_voice import prepare, digest


class Lesson(unittest.TestCase):
    def setUp(self):
        self.plan = read_plan(SKILL / "templates/narration_plan.json")
        rows = []
        for i, b in enumerate(self.plan["beats"]):
            rows.append(dict(id=b["id"], caption=b["caption"], start=i*7,
                             motion_end=i*7+5, speech_end=i*7+5.25, end=i*7+7,
                             answer_time=i*7+3 if "answer" in b else None))
        self.report = dict(plan=digest(self.plan), beats=rows)

    def audit(self):
        with redirect_stdout(io.StringIO()):
            return review(self.plan, self.report)

    def test_reveal_on_own_subtitle(self):
        warnings, srt = self.audit()
        self.assertFalse(warnings)
        parts = srt.split("\n\n")
        self.assertEqual(len(parts), 4)
        self.assertNotIn(self.plan["beats"][-1]["answer"], parts[2])
        self.assertIn("00:00:17,000 --> 00:00:21,000", parts[3])
        self.assertEqual(timestamp(59.9999), "00:01:00,000")

    def test_stale_take_and_missing_reveal(self):
        self.report["beats"][-1]["answer_time"] = None
        with self.assertRaises(ValueError):
            self.audit()
        self.plan["beats"][0]["text"] = "换一段讲解。"
        with self.assertRaisesRegex(ValueError, "不一致"):
            self.audit()

    def test_removes_impossible_plans(self):
        for field, bad in (("speed", 0), ("id", "move"), ("id", "../outside"),
                           ("pause_after", float("nan")), ("text", ""), ("answer", None)):
            plan = deepcopy(self.plan)
            plan["beats"][1][field] = bad
            with self.assertRaises(ValueError):
                validate(plan)

    def test_review_is_not_a_style_score(self):
        self.plan["beats"][1].update(text="让我们一起走进这个世界，答案是什么？", pause_after=0)
        self.plan["beats"][2]["pause_before"] = 0
        notes = list(suggestions(self.plan))
        self.assertTrue(any("让我们一起走进" in s for s in notes))
        self.assertTrue(any("提问后" in s for s in notes))
        self.assertEqual(list(suggestions(read_plan(APEX / "plan.json"))), [])

    def test_evidence_mark_must_be_inside_the_animated_step(self):
        row = self.report["beats"][0]
        row["evidence"] = [{"time":2,"label":"显示两边均为 3"},
                           {"time":3,"label":"补上面积 9"}]
        self.assertFalse(self.audit()[0])
        for invalid in (1, 5.5, float("nan"), "3"):
            row["evidence"][-1]["time"] = invalid
            with self.assertRaisesRegex(ValueError,"证据时间"):
                self.audit()

    def test_overrun_and_prediction_gap(self):
        row = self.report["beats"][1]
        row["motion_end"] = row["end"] - .1
        self.assertEqual(len(self.audit()[0]), 2)
        self.report["beats"][2]["start"] = row["end"] - .3
        with self.assertRaisesRegex(ValueError, "重叠"):
            self.audit()

    def test_prediction_can_pause_before_next_beat(self):
        row = self.report["beats"][1]
        row["speech_end"] = row["end"]
        self.report["beats"][2]["start"] += 1
        self.assertFalse(self.audit()[0])

    def test_failed_qa_keeps_previous_outputs(self):
        import produce
        from unittest.mock import patch
        from contextlib import contextmanager
        import os
        @contextmanager
        def chdir(folder):
            old = Path.cwd()
            os.chdir(folder)
            try:
                yield
            finally:
                os.chdir(old)
        def simulate(script, *args, env=None):
            if script == "render_manager.py":
                self.assertEqual(env["MATHVIDEO_CAPTIONS"], "burned")
                self.assertEqual(env["MATHVIDEO_TIMED"], "1")
                Path(args[args.index("--output")+1]).write_bytes(b"preview")
                Path("media/audio_sync").mkdir(parents=True)
                Path("media/audio_sync/Slide_beats.json").write_text("{}")
            if script == "qa.py":
                raise RuntimeError("failed QA")
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            outputs = [Path("result"+s) for s in (".mp4", ".srt", ".png", ".beats.json")]
            for artifact in outputs:
                artifact.write_bytes(b"old")
            Path("plan.json").write_text("{}", encoding="utf-8")
            cli = ["produce.py", str(SKILL/"examples/geometry/scene.py")+":Slide",
                   "--plan", "plan.json", "--engine", "silent", "--output", "result.mp4"]
            with patch.object(produce, "run", simulate), patch.object(sys, "argv", cli), patch.dict("os.environ"):
                with self.assertRaisesRegex(RuntimeError, "failed QA"):
                    produce.main()
            for artifact in outputs:
                self.assertEqual(artifact.read_bytes(), b"old")

    def test_phrase_editor(self):
        from phrase_edit import edit
        import numpy as np
        sound = np.full((200,2), 500, dtype=np.int16)
        quiet = np.zeros((600,2), dtype=np.int16)
        take = np.vstack([quiet, sound, quiet, sound, quiet])
        np.testing.assert_array_equal(edit(take,1000)[0], take)
        cut, windows, _ = edit(take,1000,.12,.3)
        self.assertEqual((len(cut),len(windows)), (1420,3))
        self.assertEqual(len(edit(take,1000,.12,.3,[1])[0]),1720)
        np.testing.assert_array_equal(cut[cut != 0],take[take != 0])

    def test_answer_alignment(self):
        self.report["voiced"] = True
        self.plan["beats"][-1]["answer_at"] = 3
        self.report["plan"] = digest(self.plan)
        self.audit()
        self.report["beats"][-1]["answer_time"] += .5
        with self.assertRaisesRegex(ValueError, "标记"):
            self.audit()

    def test_invalid_trim(self):
        for spec in ({"lead":0}, {"gap":.01}, {"keep":[-1]}, {"unknown":1}):
            self.plan["beats"][0]["trim"] = spec
            with self.assertRaises(ValueError):
                validate(self.plan)

    def test_protection_diagnostics(self):
        self.report["framing"] = {"samples":{"高度":100,"起点":0},
             "issues":[dict(name="高度",kind="字幕遮挡",start=2,end=3)]}
        notes, _ = self.audit()
        self.assertEqual(len(notes),2)
        self.assertTrue(any("2.00" in note and "高度" in note for note in notes))

    def test_direction_mismatch(self):
        self.plan["beats"][0]["direction"]=dict(camera="move",focus="圆",evidence="同步")
        self.report["plan"]=digest(self.plan)
        self.assertTrue(any("镜头记录" in note for note in self.audit()[0]))
        self.report["shots"]=[dict(start=0,duration=1)]
        self.assertEqual(self.audit()[0],[])

    def test_physics(self):
        import runpy
        scene = runpy.run_path(str(APEX / "scene.py"))
        h, xy = scene["height"], scene["point"]
        self.assertEqual((h(0), h(1), h(2), h(4)), (0, 15, 20, 0))
        for interval in [1, .2, .02]:
            for u in (interval, -interval):
                self.assertAlmostEqual((h(2+u)-h(2))/u, -5*u)
        for i in range(8):
            # The 48 m span from first to last photo is the reference length.
            dx = xy((i+1)/2)[0]-xy(i/2)[0]
            self.assertAlmostEqual(dx*48/(xy(4)[0]-xy(0)[0]), 6)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_tempo_and_recorded_assets(self):
        plan = read_plan(APEX / "plan.json")
        for b in plan["beats"]:
            self.assertTrue((APEX / "voice" / (b["id"] + ".wav")).stat().st_size > 48000)
        plan["beats"] = plan["beats"][:1]
        with tempfile.TemporaryDirectory() as directory:
            f = Path(directory) / "plan.json"
            times = []
            for speed in (1, 1.2):
                plan["beats"][0]["speed"] = speed
                f.write_text(json.dumps(plan), encoding="utf-8")
                with redirect_stdout(io.StringIO()):
                    track = prepare(f, f.with_name("track.json"), recordings=APEX / "voice")
                times.append(track["clips"]["throw"]["seconds"])
            self.assertAlmostEqual(times[0] / times[1], 1.2, delta=.03)

    def test_narration_duplicate_caption_and_unscheduled_answer(self):
        from narration_check import suggestions, validate
        plan = validate({
            "audience": "初中生",
            "question": "面积会变吗？",
            "misconception": "误把块数当面积",
            "checks": ["面积相等"],
            "beats": [
                {"id": "a", "intent": "观察", "text": "先看左边。", "caption": "同样字幕。", "action": "画图"},
                {"id": "b", "intent": "预测", "text": "右边呢？", "caption": "同样字幕。", "answer": "一样大。", "action": "对比", "pause_after": 1.0},
            ],
        })
        notes = list(suggestions(plan))
        self.assertTrue(any("字幕与上一段完全相同" in n for n in notes))
        self.assertTrue(any("未指定 answer_at" in n for n in notes))

    def test_sfx_cues_dedup_answer_overlap(self):
        from sfx_engine import collect_cues
        report = {
            "beats": [
                {"id": "a", "answer_time": None, "evidence": [{"time": 1.0, "label": "e1"}]},
                {"id": "b", "answer_time": 5.0, "evidence": [{"time": 5.05, "label": "e2"}, {"time": 3.5, "label": "e3"}]},
            ]
        }
        cues = collect_cues(report)
        self.assertEqual(cues, [("pop", 1.0), ("pop", 3.5), ("chime", 5.0)])


if __name__ == "__main__":
    unittest.main()
