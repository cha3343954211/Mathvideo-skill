"""无声预览。从技能目录执行 python scripts/produce.py examples/geometry/scene.py:Slide --plan examples/geometry/plan.json --engine silent --quality l --output preview.mp4 --strict"""
from pathlib import Path
import numpy as np
from manim import *
from continuous_scene import ContinuousScene

BG, PAPER, DIM, GRID = "#0E2032", "#F6F6F1", "#A6BDCE", "#284459"
FOIL, EDGE, BASE, HEIGHT = "#2CB7B1", "#73F5E0", "#FFD070", "#FFA49A"

def pt(x,y):
    return .98 * (x * RIGHT + y * UP)
A, B, C, H = pt(-5,-1.5), pt(-1,-1.5), pt(-3.5,1.5), pt(-3.5,-1.5)
DELTA = pt(6,1)
for k in [0, .5, 1, -1]:
    a,b,c = np.array([A,B,C]) + k * DELTA
    assert np.isclose(np.linalg.det(np.array([b-a, c-a])[:,:2])/(2*.98**2), 6)

class Slide(ContinuousScene):
    PLAN = Path(__file__).with_name("plan.json")
    CAPTION_SIZE = 30
    CAPTION_COLOR = PAPER

    def construct(self):
        super().construct()
        self.camera.background_color = BG
        def label(s,size=29,color=PAPER):
            return self.make_text(s, font_size=size, color=color)
        grid = VGroup(*(Line(pt(i,-2.5),pt(i,2.5)) for i in range(-6,7)),
                      *(Line(pt(-6,i-.5),pt(6,i-.5)) for i in range(-2,4)))
        grid.set_stroke(GRID,width=1.6)
        unit = label("每格边长 1 厘米", 26, DIM).move_to(UP*3.12)
        triangle = Polygon(A,B,C,stroke_width=4,stroke_color=EDGE,fill_color=FOIL,fill_opacity=.46)
        outline = Polygon(A,B,C,stroke_width=3,stroke_color=DIM)
        self.add(grid, unit, outline, triangle)
        with self.beat("slide") as cue:
            self.wait(.8)
            self.play(triangle.animate.shift(DELTA),run_time=cue.duration*.69)
        def marker(txt,at,color):
            text = label(txt,24,color).move_to(at)
            bg = RoundedRectangle(width=text.width+.22,height=text.height+.16,corner_radius=.08,
                stroke_width=0,fill_color=BG,fill_opacity=1).move_to(at)
            return VGroup(bg,text)
        bases, altitudes, base_tags, height_tags = (VGroup() for _ in range(4))
        for d in [ORIGIN, DELTA]:
            bases.add(Line(A+d,B+d,color=BASE,stroke_width=6))
            base_tags.add(marker("底 4 厘米",(A+B)/2+d+DOWN*.47,BASE))
            corner = VMobject().set_points_as_corners([H+d+.2*UP,H+d+.2*(UP+RIGHT),H+d+.2*RIGHT])
            altitudes.add(VGroup(DashedLine(H+d,C+d,dash_length=.104,dashed_ratio=.68,stroke_width=4,color=HEIGHT),
                          corner.set_stroke(HEIGHT,width=3)))
            height_tags.add(marker("高 3 厘米",(H+C)/2+d+LEFT*2.03+UP*.22,HEIGHT))
        with self.beat("measure") as cue:
            self.play(*[Create(line) for line in bases],FadeIn(base_tags),run_time=cue.duration*.22)
            self.wait(.4)
            self.play(*[Create(line) for line in altitudes],run_time=cue.duration*.24)
            self.play(FadeIn(height_tags),run_time=.4)
        formula = VGroup(label("面积 ="),label("4",32,BASE),label("×"),label("3",32,HEIGHT),
                         label("÷ 2"),label("= 6 平方厘米",30,EDGE))
        formula.arrange(RIGHT, buff=.16).move_to(UP*3.12)
        with self.beat("area") as cue:
            self.play(FadeOut(unit),run_time=.26)
            self.play(FadeIn(formula[:5]),run_time=cue.duration*.13)
            self.wait(1.63)
            self.reveal_answer()
            self.play(FadeIn(formula[5]),run_time=.45)
