"""
Scene 01: 动切线追踪与导数极值探索 (Nord 极光主题)
展示:
1. DynamicTangentRig: 动点与切线自适应追踪，导数数值实时计算与联动
2. FormulaRig: 公式智能局部着色与平滑推导演化
3. 对照极值点和拐点处的斜率
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *
from theme_config import NordScene, DynamicTangentRig

class DynamicDerivativeScene(NordScene):
    def construct(self):
        super().construct()

        self.set_caption("沿曲线移动一点，看看切线的斜率如何变化。")
        axes = Axes(x_range=[-3, 3, 1], y_range=[-3, 4, 1],
                    x_length=7.2, y_length=4.8,
                    axis_config={"color": "#899BB0", "stroke_width": 1.6})
        axes.shift(LEFT * 2.5 + DOWN * 0.35)
        func = lambda x: 0.25 * x**3 - x + 0.5
        graph = axes.plot(func, x_range=[-2.8, 2.8], color=self.theme.primary, stroke_width=3.5)
        title = self.make_text("切线在哪里水平？", font_size=32).move_to(UP * 3)
        panel = RIGHT * 3.8
        formula = self.make_math(["f(x)", "=", r"\frac{1}{4}x^3-x+\frac{1}{2}"], font_size=32)
        self.colorize_formula(formula, {"f(x)": self.theme.primary})
        formula.move_to(panel + UP * 1.35)
        self.play(Create(axes), Create(graph), FadeIn(title), FadeIn(formula), run_time=1.5)
        x = ValueTracker(-2.2)
        rig = DynamicTangentRig(axes, func, x, tangent_length=3.1,
                                tangent_color=self.theme.accent, dot_color=self.theme.accent,
                                label_position=panel + DOWN * 0.85)
        self.play(FadeIn(rig))
        turning = 2 / np.sqrt(3)
        self.set_caption("曲线先上升，斜率为正。到达极大值点时，斜率降到零。")
        self.play(x.animate.set_value(-turning), run_time=3)
        self.wait(1)
        self.set_caption("继续向右，曲线开始下降。在拐点处，斜率为 −1。")
        self.play(x.animate.set_value(0), run_time=2.5)
        derivative = self.make_math(["f'(x)", "=", r"\frac{3}{4}x^2-1"], font_size=32)
        self.colorize_formula(derivative, {"f'(x)": self.theme.accent})
        derivative.move_to(panel + UP * 0.3)
        self.play(Write(derivative))
        self.wait(0.8)
        self.set_caption("曲线仍在下降，直到极小值点，斜率才回到零。")
        self.play(x.animate.set_value(turning), run_time=2.6)
        self.wait(1)
        self.set_caption("越过极小值点，斜率才变成正数。")
        self.play(x.animate.set_value(2.1), run_time=2)
        self.wait(1.25)
        self.clear_caption()
        self.play(FadeOut(VGroup(title, axes, graph, rig, formula, derivative)), run_time=0.6)
