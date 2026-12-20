import unittest
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/manim-video/templates"))
from camera_scene import CameraLesson, ease, visibility
from manim import Rectangle, LEFT, RIGHT


class CameraTests(unittest.TestCase):
    def setUp(self):
        class Frame:
            pass
        self.scene = object.__new__(CameraLesson)
        self.scene.camera_frame = Rectangle(width=12, height=6)
        self.scene.full_width = 12
        self.scene.home = self.scene.camera_frame.get_center()
        self.scene.renderer = Frame()
        self.scene.renderer.time = 0
        self.scene.shots = []

    def test_ease(self):
        values = [ease(i/100) for i in range(101)]
        self.assertEqual((values[0], values[-1]), (0, 1))
        self.assertTrue(np.all(np.diff(values) >= 0))
        self.assertLess(values[1], .00002)

    def test_tracking_and_reset(self):
        scene = self.scene
        target = LEFT
        anim = scene.shot(lambda: target, 6, 2, "跟拍")
        anim.begin()
        anim.interpolate(.5)
        np.testing.assert_allclose(scene.camera_frame.get_center(), LEFT/2)
        self.assertAlmostEqual(scene.camera_frame.width, 9)
        target = RIGHT
        anim.finish()
        np.testing.assert_allclose(scene.camera_frame.get_center(), RIGHT)
        anim = scene.wide(2, "全景")
        anim.begin()
        anim.finish()
        np.testing.assert_allclose(scene.camera_frame.get_center(), scene.home)
        self.assertAlmostEqual(scene.camera_frame.width, 12)

    def test_caption_crosses_minus_one(self):
        tick = (-1.72,-1.89,-1.42,-1.59)
        frame = (-8,-2.46,4.7,4.68)
        caption = (-3.2,-2.15,.1,-1.68)
        self.assertEqual(list(visibility(tick,frame,caption)), ["字幕遮挡"])
        self.assertEqual(list(visibility(tick,(-8,-3.57,4.7,3.57),(-3.2,-3.26,.1,-2.79))), [])

    def test_edge_touch_and_partial_crop(self):
        frame = (-2,-1,2,1)
        self.assertEqual(list(visibility((0,0,2,1),frame,(-1,-1,1,0))), [])
        self.assertEqual(list(visibility((0,0,2.1,1),frame)), ["出画"])

    def test_hold_and_release(self):
        from unittest.mock import patch
        from continuous_scene import ContinuousScene
        scene = self.scene
        scene._updates = 0
        scene._protected = {}
        scene._text_limits = {}
        scene._active = {}
        scene.framing = {"samples":{}, "issues":[]}
        scene.caption_mobject = Rectangle(width=3, height=.4)
        scene.protect("tick", Rectangle(width=.2, height=.2))
        with patch.object(ContinuousScene, "wait", lambda s,t: setattr(s.renderer,"time",s.renderer.time+t)):
            scene.wait(.6)
            scene.wait(.9)
            scene.release("tick")
            scene.wait(2)
        self.assertEqual(scene.framing["samples"]["tick"],2)
        self.assertEqual(scene.framing["issues"],[dict(name="tick", kind="字幕遮挡", start=0, end=1.5)])

    def test_mobile_ink_height(self):
        scene = self.scene
        scene._protected = {}
        scene._text_limits = {}
        scene._active = {}
        scene.framing = {"samples":{}, "issues":[], "mobile":{}}
        scene.caption_mobject = None
        scene.protect_text("tick", Rectangle(width=.5,height=.3))
        scene._inspect_frame(0,.1)
        scene.pose(scene.home,6)
        scene._inspect_frame(.1,.1)
        self.assertAlmostEqual(scene.framing["mobile"]["tick"]["height_px"],9)
        self.assertEqual(scene.framing["issues"][0]["end"],.1)

    def test_invalid_pose(self):
        with self.assertRaises(ValueError):
            self.scene.pose(LEFT, -1)
        with self.assertRaises(ValueError):
            self.scene.pose([np.nan, 0, 0], 8)
