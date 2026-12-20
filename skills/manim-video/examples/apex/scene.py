"""一颗球从抛出到落地。用同一条抛物线追踪空间位置和高度随时间的变化。"""
from pathlib import Path
import sys

import numpy as np
from manim import *

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "templates"))
from continuous_scene import ContinuousScene

NIGHT, WHITE, PALE = "#101D30", "#F9F5E9", "#ACC5D9"
GRID, AQUA, SUN, ROSE = "#476079", "#64E0CF", "#FFB464", "#FF9182"
TOP = 2.05 * UP
BASE = 2.05 * DOWN
X = 2.61


def height(t):
    return 20 - 5 * (t - 2) ** 2


def point(t):
    return BASE + RIGHT * X * (t - 2) + UP * height(t) * .205


def shot_ball(radius=.19):
    """A marked sphere for tracking position. The radius is symbolic."""
    body = Circle(radius=1, color="#FFBB75", fill_color="#FB873D", fill_opacity=1, stroke_width=1.4)
    c = "#7B391E"
    seam = VGroup(Line(UP, DOWN), Line(LEFT, RIGHT))
    for sign in (-1, 1):
        seam.add(CubicBezier([-.8, .6*sign, 0], [-.2, .21*sign, 0],
                             [.2, .21*sign, 0], [.8, .6*sign, 0]))
    seam.set_stroke(c, width=1.55)
    rim = Arc(start_angle=PI*.52, angle=PI*.36, radius=.87, color="#FFD997", stroke_width=2.2)
    return VGroup(body, seam, rim).scale(radius).rotate(-.3).set_z_index(12)


def tex(s, pos, size=34, color=WHITE):
    return MathTex(s, font_size=size, color=color).move_to(pos)


def guide(p, q, color=GRID):
    return DashedLine(p, q, dash_length=0.06, dashed_ratio=.58, color=color, stroke_width=1.65)


def arrow(p, q, color):
    return Arrow(p, q, buff=0, color=color, stroke_width=4, max_tip_length_to_length_ratio=.14,
                 max_stroke_width_to_length_ratio=7, tip_length=.19)


def parabola(half_width, drop, color=AQUA):
    return ParametricFunction(lambda u: TOP + RIGHT * half_width * u + DOWN * drop * u*u,
                              t_range=(-1, 1, .02), color=color, stroke_width=3.2)


class Apex(ContinuousScene):
    PLAN = Path(__file__).with_name("plan.json")
    CAPTION_COLOR = WHITE
    CAPTION_SIZE = 26

    def construct(self):
        super().construct()
        self.camera.background_color = NIGHT
        ground = Line(BASE + 5.85*LEFT, BASE + 5.85*RIGHT, color=GRID, stroke_width=2.2)
        ticks = VGroup(*(Line(BASE + RIGHT * k*X/8, BASE + RIGHT*k*X/8 + DOWN*(.11 if k%4==0 else .047),
                               color=GRID, stroke_width=1.5) for k in range(-16,17)))
        arc = parabola(2*X, 4.1)
        ball = shot_ball().move_to(point(0))
        self.add(ground, ticks, ball)

        def fly(start, stop, seconds, *animations):
            original = ball.copy()
            def step(mob, p):
                t = interpolate(start, stop, p)
                mob.become(original.copy().rotate(-2.65 * (t-start)).move_to(point(t)))
            self.play(UpdateFromAlphaFunc(ball, step, rate_func=linear), *animations, run_time=seconds)

        # 先保留整条抛物线，观众自己判断球在顶端是否停下。
        with self.beat("throw") as cue:
            fly(0, 4, cue.duration * .96, Create(arc, rate_func=linear))
        dots = VGroup(*(Dot(point(t), radius=.073, color=SUN).set_z_index(3)
                        for t in np.arange(0, 4.01, .5)))
        with self.beat("trace") as cue:
            self.play(FadeOut(ball), arc.animate.set_stroke(PALE, opacity=.5), run_time=cue.duration*.12)
            ball.move_to(point(0))
            self.add(ball, dots[0])
            for i in range(8):
                fly(i*.5, (i+1)*.5, cue.duration*.105)
                self.add(dots[i+1])
            self.remove(ball)

        projections, marks, steps = VGroup(), VGroup(), VGroup()
        for i in range(1, 8):
            p = point(i/2)
            foot = np.array([p[0], BASE[1], 0])
            projections.add(guide(p, foot))
            marks.add(Dot(foot, radius=.055, color=AQUA))
        for i in range(8):
            p = BASE + RIGHT*(i-4)*X/2
            steps.add(tex(r"6\,\mathrm{m}", p + RIGHT*X/4 + DOWN*.33, 23, AQUA))
        distance = tex(r"\frac{6\,\mathrm{m}}{0.5\,\mathrm{s}}=12\,\mathrm{m/s}", DOWN*.44, 39)
        with self.beat("run") as cue:
            self.play(LaggedStart(*(AnimationGroup(Create(g), FadeIn(d))
                                    for g, d in zip(projections, marks)), lag_ratio=.14),
                      run_time=cue.duration*.33)
            self.play(LaggedStart(*(FadeIn(s, shift=DOWN*.08) for s in steps), lag_ratio=.11),
                      run_time=cue.duration*.25)
            self.play(projections.animate.set_opacity(.16), Write(distance), run_time=cue.duration*.31)

        forward = arrow(TOP + RIGHT*.23, TOP + RIGHT*2.45, AQUA)
        vx = tex(r"v_x=12\,\mathrm{m/s}", TOP + RIGHT*1.48 + UP*.46, 32, AQUA)
        with self.beat("flat") as cue:
            ball.move_to(TOP)
            self.play(FadeOut(projections), FadeOut(distance), FadeIn(ball), FadeOut(steps),
                      run_time=cue.duration*.26)
            self.play(GrowArrow(forward), FadeIn(vx), run_time=cue.duration*.44)
        axis = guide(BASE, TOP, PALE)
        question = tex(r"v_y\;=?", LEFT*1.5 + UP*2.52, 42, SUN)
        with self.beat("ask") as cue:
            self.play(FadeOut(marks), FadeOut(dots), Create(axis), run_time=cue.duration*.4)
            self.play(Write(question), run_time=cue.duration*.38)

        # 水平速度恒定，因此相同的横向间隔恰好对应相同时间。
        clock = VGroup(*(tex(rf"{i}\,\mathrm{{s}}", point(0) + RIGHT*X*i + DOWN*.35, 25, PALE)
                         for i in range(5)))
        eq = tex(r"h(t)=20-5(t-2)^2", UP*.1, 42)
        gravity = tex(r"v_{y,0}=20\,\mathrm{m/s}\qquad g=10\,\mathrm{m/s^2}", DOWN*.68, 28, PALE)
        high = tex(r"20\,\mathrm{m}", TOP + UP*.64, 33, SUN)
        time_label = self.make_text("时间", font_size=21, color=PALE).move_to(BASE+RIGHT*6.04+DOWN*.36)
        with self.beat("model") as cue:
            self.play(FadeOut(forward), FadeOut(vx), FadeOut(question), FadeIn(clock), FadeIn(time_label),
                      arc.animate.set_stroke(AQUA, opacity=1), run_time=cue.duration*.22)
            self.play(axis.animate.set_opacity(.16), Write(eq), FadeIn(gravity),
                      run_time=cue.duration*.36)
            self.play(FadeIn(high, shift=UP*.1), Indicate(clock[2], color=SUN), run_time=cue.duration*.28)

        # 依次展示两级局部坐标。刻度和单位跟随尺度一起变化。
        width, drop = 4.34, 2.72
        left, right = TOP+LEFT*width+DOWN*drop, TOP+RIGHT*width+DOWN*drop
        local_curve = parabola(width, drop)
        t2 = tex(r"2\,\mathrm{s}", BASE + DOWN*.38, 26, PALE)
        center_line = guide(BASE, TOP)
        lower = guide(left, right)
        upper = guide(left+UP*drop, right+UP*drop)
        top_time = tex(r"20\,\mathrm{m}", LEFT*5.38 + UP*TOP[1], 29, PALE)
        low_time = tex(r"15\,\mathrm{m}", LEFT*5.38 + UP*left[1], 29, PALE)
        t1 = tex(r"1\,\mathrm{s}", LEFT*width + BASE + DOWN*.38, 27, PALE)
        t3 = tex(r"3\,\mathrm{s}", RIGHT*width + BASE + DOWN*.38, 27, PALE)
        foot_l = guide(left, left + DOWN*(left[1]-BASE[1]))
        foot_r = guide(right, right + DOWN*(right[1]-BASE[1]))
        a = Dot(left, color=SUN, radius=.082)
        b = Dot(right, color=ROSE, radius=.082)
        chord_l = Line(left, TOP, color=SUN, stroke_width=3.4)
        rise = arrow(LEFT*width + UP*(left[1]+.1), TOP + LEFT*width, SUN)
        five = tex(r"+5\,\mathrm{m}", LEFT*3.45+UP*1.25, 32, SUN)
        scale = self.make_text("到顶前后各 1 秒", font_size=23, color=PALE).move_to(UP*3.08)
        detail = self.make_text("到顶前后各 0.2 秒", font_size=23, color=PALE).move_to(UP*3.08)
        with self.beat("before") as cue:
            self.play(FadeOut(eq), FadeOut(gravity), FadeOut(axis), FadeOut(ticks),
                      FadeOut(clock), ReplacementTransform(high, top_time),
                      ReplacementTransform(arc, local_curve), FadeIn(upper),
                      FadeIn(center_line), FadeIn(t2), run_time=cue.duration*.32)
            self.play(FadeIn(lower), FadeIn(low_time), FadeIn(t1), FadeIn(t3),
                      FadeIn(foot_l), FadeIn(foot_r), FadeIn(a), FadeIn(scale), run_time=cue.duration*.22)
            self.play(Create(chord_l), run_time=cue.duration*.21)
            self.reveal_answer()
            self.play(GrowArrow(rise), Write(five), run_time=cue.duration*.21)

        close_l, close_r = [tex(t, side*width + BASE + DOWN*.38, 27, PALE)
                            for t, side in [(r"1.8\,\mathrm{s}", LEFT), (r"2.2\,\mathrm{s}", RIGHT)]]
        small = tex(r"19.8\,\mathrm{m}", low_time, 29, PALE)
        twenty = tex(r"+20\,\mathrm{cm}", LEFT*3.33 + UP*1.25, 31, SUN)
        # 跟随同一个采样点，先移近，再放大这一小段。
        short_left = TOP + LEFT*width*.2 + DOWN*drop*.04
        tiny = Line(short_left, TOP, stroke_width=4, color=SUN)
        window = VGroup(guide(short_left, BASE + LEFT*width*.2),
                        guide(TOP + RIGHT*width*.2 + DOWN*drop*.04, BASE + RIGHT*width*.2))
        with self.beat("near") as cue:
            self.play(FadeOut(five), FadeOut(rise), FadeOut(foot_l), FadeOut(foot_r),
                      FadeOut(chord_l), FadeOut(scale), FadeOut(t1), FadeOut(t3), FadeOut(low_time), FadeOut(lower),
                      MoveAlongPath(a, ParametricFunction(
                          lambda u: TOP+LEFT*width*u+DOWN*drop*u*u, t_range=[.2, 1, .01]).reverse_points()),
                      run_time=cue.duration*.24)
            self.play(Create(tiny), FadeIn(window), run_time=cue.duration*.13)
            self.play(ReplacementTransform(window, VGroup(foot_l, foot_r)),
                      Transform(tiny, Line(left, TOP, stroke_width=3.4, color=SUN)),
                      a.animate.move_to(left), FadeIn(detail), FadeIn(close_l), FadeIn(close_r), FadeIn(lower),
                      run_time=cue.duration*.26)
            self.wait(cue.duration*.18)
            self.reveal_answer()
            self.play(GrowArrow(rise), FadeIn(small), Write(twenty), run_time=cue.duration*.17)

        avg_l = tex(r"\frac{0.2\,\mathrm{m}}{0.2\,\mathrm{s}}", LEFT*2.85+DOWN*1.37, 32, SUN)
        val_l = tex(r"=+1\,\mathrm{m/s}", LEFT*1.66+DOWN*1.37, 32, SUN)
        avg_r = tex(r"\frac{-0.2\,\mathrm{m}}{0.2\,\mathrm{s}}", RIGHT*1.55+DOWN*1.37, 32, ROSE)
        val_r = tex(r"=-1\,\mathrm{m/s}", RIGHT*2.99+DOWN*1.37, 32, ROSE)
        chord_r = Line(TOP, right, color=ROSE, stroke_width=3.4)
        fall = arrow(TOP + RIGHT*width, RIGHT*width + UP*(right[1]+.1), ROSE)
        minus = tex(r"-20\,\mathrm{cm}", RIGHT*3.33 + UP*1.25, 31, ROSE)
        with self.beat("divide") as cue:
            self.play(Write(avg_l), run_time=cue.duration*.4)
            self.play(Write(val_l), run_time=cue.duration*.32)
        with self.beat("other") as cue:
            self.play(Create(chord_r), FadeIn(b), run_time=cue.duration*.35)
            self.wait(cue.duration*.27)
            self.reveal_answer()
            self.play(GrowArrow(fall), Write(minus), run_time=cue.duration*.17)
            self.play(FadeIn(avg_r), FadeIn(val_r), run_time=cue.duration*.19)

        # 有符号偏移 u = t − 2。两侧各取一个采样点，极限时留下切线。
        line = Line(LEFT*4.6+TOP, RIGHT*4.6+TOP, color=SUN, stroke_width=3)
        rule = tex(r"h(2+u)=20-5u^2", UP*.46, 34, PALE)
        quotient = MathTex(r"\frac{h(2+u)-h(2)}{u}", "=", "-5u", r"\longrightarrow", "0",
                           font_size=39, color=WHITE).move_to(DOWN*.62)
        quotient[2].set_color(SUN)
        quotient[4].set_color(AQUA)
        cond = tex(r"u\to 0", DOWN*1.51, 28, PALE)
        offset = tex(r"u=t-2", UP*3.08, 35, SUN)
        with self.beat("limit") as cue:
            self.play(*(FadeOut(m) for m in (detail, rise, fall, twenty, minus, small, avg_l, val_l, avg_r,
                                             val_r, foot_l, foot_r, lower, center_line, upper)),
                      run_time=cue.duration*.14)
            def converge(group, p):
                u = 1 - .99*p
                for dot, segment, sign in ((group[0], group[1], -1), (group[2], group[3], 1)):
                    v = TOP + RIGHT*sign*width*u + DOWN*drop*u*u
                    dot.move_to(v)
                    segment.put_start_and_end_on(TOP, TOP + RIGHT*sign*width + DOWN*drop*u)
            self.play(UpdateFromAlphaFunc(VGroup(a, tiny, b, chord_r), converge),
                      Write(rule), FadeIn(offset), run_time=cue.duration*.4)
            self.play(FadeOut(a), FadeOut(b), FadeOut(tiny), FadeOut(chord_r), FadeIn(line),
                      Write(quotient[:3]), FadeIn(cond), run_time=cue.duration*.24)
            self.play(Write(quotient[3:]), run_time=cue.duration*.16)
        conclusion = tex(r"v_y(2)=h'(2)=0", DOWN*.3, 48, AQUA)
        with self.beat("slope") as cue:
            self.play(FadeOut(cond), FadeOut(rule), FadeOut(offset), ReplacementTransform(quotient, conclusion),
                      run_time=cue.duration*.45)

        with self.beat("return") as cue:
            self.play(FadeOut(line), FadeOut(conclusion), FadeOut(close_l), FadeOut(close_r),
                      FadeOut(t2), FadeOut(top_time), FadeOut(time_label), FadeOut(ball), FadeIn(ticks),
                      ReplacementTransform(local_curve, arc), run_time=cue.duration*.16)
            ball.move_to(point(0))
            self.add(ball)
            fly(0, 2, cue.duration*.31)
            zero = tex(r"v_y=0", TOP + LEFT*1.35 + UP*.46, 32, SUN)
            self.play(FadeIn(zero), GrowArrow(forward), FadeIn(vx), run_time=cue.duration*.16)
            self.wait(cue.duration*.11)
            self.add(Dot(TOP, color=SUN, radius=.08))
            fly(2, 4, cue.duration*.29)
