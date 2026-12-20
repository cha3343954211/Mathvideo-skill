import unittest
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parents[1]/"skills/manim-video"
sys.path[:0]=[str(ROOT/"templates"),str(ROOT/"scripts")]
from paper_rig import PaperRig
from narration_check import read_plan, validate


def area(vertices):
    x,y = np.asarray(vertices)[:,:2].T
    return abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))/2


class PaperTest(unittest.TestCase):
    def test_same_area_and_seam(self):
        for dx in (.1,1,4,5.9):
            r=PaperRig([-5,-1,0],6,3,dx)
            body,flap=r.pieces("#001122","#446677","#992222")
            self.assertAlmostEqual(area(r.vertices(dx)),18)
            self.assertAlmostEqual(area(body.get_vertices())+area(flap.get_vertices()),18)
            self.assertAlmostEqual(area(r.rectangle()),18)
            flap.shift(r.delta)
            np.testing.assert_allclose(flap.get_vertices()[[0,2]],[r.b,r.c],atol=1e-8)

    def test_cut_domain(self):
        for dx in (-1,0,6,7,float("nan")):
            with self.assertRaises(ValueError):
                PaperRig([0,0,0],6,3,dx)

    def test_directorial_plan(self):
        p=read_plan(ROOT/"examples/paper/plan.json")
        self.assertEqual([b["id"] for b in p["beats"] if b["direction"]["camera"]=="move"],["seam","test"])
        p["beats"][0]["direction"]["focus"]=""
        with self.assertRaises(ValueError):
            validate(p)
