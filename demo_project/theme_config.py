"""勾股定理三幕共用的图形。两次摆放只改变三角形的位置。"""
import sys
from pathlib import Path

from manim import *
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/manim-video/templates"))
from base_scene import BaseMathScene

A, B = 2.4, 1.6
GOLDEN, MINT, SKY = "#FFD276", "#65E6C6", "#83BFFF"
PAPER, INK = "#EFF5FF", "#0C1524"
WEST, EAST = LEFT * 3.05 + UP * 0.23, RIGHT * 3.05 + UP * 0.23


def dissection(a, b):
    """左下角为原点，每个三角形的首点为直角顶点。"""
    if not (a > 0 and b > 0):
        raise ValueError("直角边必须为正")
    L = a + b
    p, q, r, s = (a, 0), (L, a), (b, L), (0, b)
    before = [[(0, 0), p, s], [(L, 0), q, p],
              [(L, L), r, q], [(0, L), s, r]]
    shifts = [(b, 0), (-a, b), (0, -a), (0, 0)]
    after = [[(x + dx, y + dy) for x, y in tri]
             for tri, (dx, dy) in zip(before, shifts)]
    holes = [[p, q, r, s], [(b, b), (L, b), (L, L), (b, L)],
             [(0, 0), (b, 0), (b, b), (0, b)]]
    return before, after, holes


class ProofScene(BaseMathScene):
    def construct(self):
        super().construct()
        self.camera.background_color = INK

    def heading(self, text):
        return self.make_text(text, font_size=32, color=PAPER).move_to(UP * 3.08)

    def note(self, text):
        return self.make_text(text, font_size=23, color="#CEDDF2").move_to(DOWN * 3.24)

    def board(self, center, rearranged=False):
        before, after, holes = dissection(A, B)

        def polygon(points, color, opacity):
            vertices = [center + np.array([x - (A+B)/2, y - (A+B)/2, 0]) for x, y in points]
            return Polygon(*vertices, fill_color=color, fill_opacity=opacity,
                           stroke_color=color, stroke_width=2.4)

        pieces = VGroup(*(polygon(t, "#82A7CE", 0.26)
                          for t in (after if rearranged else before)))
        frame = Square(side_length=A+B, color="#B5CFE8", stroke_width=2).move_to(center)
        areas = VGroup()
        for i in ([1, 2] if rearranged else [0]):
            color = (GOLDEN, MINT, SKY)[i]
            square = polygon(holes[i], color, 0.20)
            label = MathTex(("c^2", "a^2", "b^2")[i], font_size=49,
                            color=color).move_to(square)
            areas.add(VGroup(square, label))
        return VGroup(frame, pieces, areas)
