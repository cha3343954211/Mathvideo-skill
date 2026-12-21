"""Run from the checkout with python -m unittest discover -s tests -v."""
import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from manim import Axes, ValueTracker

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/manim-video"
sys.path[:0] = [str(ROOT / "demo_project"), str(SKILL / "templates"), str(SKILL / "scripts")]
from theme_config import dissection
from math_rigs import DynamicRiemannRig
from qa import check_timeline, freeze_spans
from render_manager import scene_arg, stitch_videos, mix_voiceover
from audio_engine import AudioEngine
from media_probe import duration, probe


class Mathematics(unittest.TestCase):
    def test_dissection(self):
        for a, b in [(1.8, 1.2), (1, 3), (2, 2), (2.4, 1.6)]:
            with self.subTest(a=a, b=b):
                before, after, holes = dissection(a, b)
                for initial, final in zip(before, after):
                    u, v = np.array(initial[1:]) - initial[0]
                    self.assertAlmostEqual(np.dot(u, v), 0)
                    np.testing.assert_allclose(sorted(map(np.linalg.norm, (u, v))), sorted((a, b)))
                    np.testing.assert_allclose(np.diff(initial, axis=0), np.diff(final, axis=0), atol=1e-10)
                for square, area in zip(holes, [a*a+b*b, a*a, b*b]):
                    edges = np.roll(square, -1, axis=0) - square
                    np.testing.assert_allclose((edges**2).sum(axis=1), area)
                    self.assertAlmostEqual(np.dot(edges[0], edges[1]), 0)
                # A tiling has each interior edge twice and each exterior edge once.
                for tiles in [before + holes[:1], after + holes[1:]]:
                    counts = {}
                    for tile in tiles:
                        for p, q in zip(tile, tile[1:] + tile[:1]):
                            edge = tuple(sorted((tuple(np.round(p, 8)), tuple(np.round(q, 8)))))
                            counts[edge] = counts.get(edge, 0) + 1
                    for (p, q), n in counts.items():
                        outer = any(p[i] == q[i] and p[i] in (0, a+b) for i in (0, 1))
                        self.assertEqual(n, 1 if outer else 2)

    def test_rectangle_heights_and_area(self):
        axes = Axes(x_range=[0, 2], y_range=[0, 5])
        for mode, expected in [("left", 1), ("center", 2.5), ("right", 5)]:
            with self.subTest(mode=mode):
                rig = DynamicRiemannRig(axes, lambda x: x*x, (0, 2), ValueTracker(2),
                                        show_area_label=False, input_sample_type=mode)
                edges, heights = rig.samples()
                self.assertAlmostEqual(np.dot(np.diff(edges), heights), expected)
                for rect, height in zip(rig.rectangles, heights):
                    self.assertAlmostEqual(axes.p2c(rect.get_vertices()[2])[1], height)

    def test_freeze_at_eof(self):
        self.assertEqual(list(freeze_spans("freeze_start: 1.5\n", 6)), [(1.5, 4.5)])

    def test_windows_path(self):
        self.assertEqual(scene_arg(r"E:\数学\intro.py:Intro"), (Path(r"E:\数学\intro.py"), "Intro"))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class Media(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.clip = self.root / "test's.mp4"

    def ffmpeg(self, *args):
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)

    def cli(self, script, *args):
        return subprocess.run([sys.executable, SKILL / "scripts" / script, *args],
                              cwd=self.root, capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONUTF8": "1"})

    def test_controls(self):
        for color in ("gray", "black"):
            self.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=320x180:r=15:d=2",
                        "-f", "lavfi", "-i", f"color={color}:s=320x180:r=15:d=4",
                        "-filter_complex", "[0:v]split[a][b];[a][1:v][b]concat=n=3:v=1:a=0[v]",
                        "-map", "[v]", self.clip)
            result = self.cli("qa.py", self.clip, "--preview")
            self.assertEqual(result.returncode, int(color == "black"), result.stdout + result.stderr)
            self.assertIn("2.00–6.00", result.stdout)
            self.assertIn("疑似冻结", result.stdout)
            self.assertEqual(self.cli("qa.py", self.clip, "--preview", "--strict").returncode, 1)
            self.assertEqual(self.cli("qa.py", self.clip).returncode, 1)

    def test_cadence_rejects_alternating_intervals_at_60_fps(self):
        source = ["-f", "lavfi", "-i", "testsrc2=s=320x180:r=60:d=1"]
        self.ffmpeg(*source,self.clip)
        regular = self.cli("qa.py", self.clip, "--preview", "--cadence", "60")
        self.assertEqual(regular.returncode,0,regular.stdout+regular.stderr)
        self.assertIn("核对 60 帧",regular.stdout)
        uneven = self.root / "uneven.mp4"
        self.ffmpeg(*source,
                    "-vf", "settb=1/60000,setpts=PTS+200*mod(N\\,2)",
                    "-fps_mode", "passthrough", "-enc_time_base", "1/60000", uneven)
        plain = self.cli("qa.py", uneven, "--preview")
        self.assertEqual(plain.returncode,0,plain.stdout+plain.stderr)
        result = self.cli("qa.py", uneven, "--preview", "--cadence", "60")
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertIn("帧间隔",result.stdout)

    def test_timeline(self):
        self.ffmpeg("-f", "lavfi", "-i", "sine=duration=1", self.root / "tone.wav")
        timeline = self.root / "voice.json"
        for offset in (1.2, 0.5, 3):
            timeline.write_text(json.dumps({"voiceovers": [["tone.wav", 0], ["tone.wav", offset]]}))
            if offset == 1.2:
                check_timeline(timeline, 3, 3)
            else:
                with self.assertRaises(ValueError):
                    check_timeline(timeline, 3, 3)

    def test_stitch_and_missing_scene(self):
        self.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=854x480:r=15:d=1", self.clip)
        output = self.root / "joined.mp4"
        self.assertTrue(stitch_videos([self.clip, self.clip], output, "l"))
        self.assertAlmostEqual(duration(probe(output)), 2, places=1)
        with self.assertRaises(ValueError):
            stitch_videos([self.clip], output, "h")
        scene = self.root / "media/videos/a/480p15/A.mp4"
        scene.parent.mkdir(parents=True)
        shutil.copyfile(self.clip, scene)
        result = self.cli("render_manager.py", "--action", "stitch", "--scenes", "a.py:A", "b.py:B",
                          "--output", output)
        self.assertEqual(result.returncode, 1)
        self.assertAlmostEqual(duration(probe(output)), 2, places=1)

    def test_bgm_on_silent_clip(self):
        self.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=320x180:r=15:d=2", self.clip)
        music = self.root / "music.wav"
        self.ffmpeg("-f", "lavfi", "-i", "sine=duration=0.5", music)
        out = self.root / "mix.mp4"
        self.assertTrue(AudioEngine.mix_scene_audio(self.clip, [], out, bgm_path=music))
        self.assertAlmostEqual(duration(probe(out), "audio"), 2, places=1)
        self.assertEqual(self.cli("qa.py", out, "--preview", "--require-audio").returncode, 0)

    def test_voiceover_mix(self):
        self.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=320x180:r=15:d=3", self.clip)
        self.ffmpeg("-f", "lavfi", "-i", "sine=duration=1", self.root / "tone.wav")
        timeline = self.root / "media/audio_sync/Test_timeline.json"
        timeline.parent.mkdir(parents=True)
        timeline.write_text(json.dumps({"voiceovers": [["tone.wav", 0], ["tone.wav", 1.5]]}))
        previous = Path.cwd()
        try:
            os.chdir(self.root)
            mixed = mix_voiceover(self.clip, "Test")
            self.assertAlmostEqual(duration(probe(mixed), "audio"), 2.5, places=1)
            self.assertEqual(self.cli("qa.py", mixed, "--preview", "--timeline", timeline).returncode, 0)
            timeline.write_text("{")
            self.assertEqual(self.cli("qa.py", mixed, "--preview", "--timeline", timeline).returncode, 1)
        finally:
            os.chdir(previous)

    def test_corrupt_input(self):
        self.clip.write_bytes(b"unreadable")
        self.assertEqual(self.cli("qa.py", self.clip, "--preview").returncode, 1)


if __name__ == "__main__":
    unittest.main()
