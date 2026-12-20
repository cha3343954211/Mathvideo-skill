"""
Scene 02: 黎曼积分无限细分逼近 (Chalkboard 经典常春藤黑板粉笔主题)
展示:
1. Chalkboard 黑板粉笔质感配色
2. DynamicRiemannRig: 离散矩形向连续微积分面积的平滑极限逼近
3. 对照近似值与精确积分
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *
from theme_config import ChalkboardScene, DynamicRiemannRig

class RiemannChalkboardScene(ChalkboardScene):
    def construct(self):
        super().construct()

        # 1. 标题与引入
        self.add(self.make_text("用矩形估算曲线下的面积", font_size=32).move_to(UP*3))
        self.set_caption("从 0.5 到 3.5，怎样估算这段曲线下方的面积？")

        # 2. 坐标系与函数构建
        axes = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 4, 1],
            x_length=7.0,
            y_length=4.5,
            axis_config={
                "color": "#829C92",
                "stroke_width": 2,
                "include_numbers": False
            }
        ).shift(DOWN * 0.4 + LEFT * 1.5)

        # 曲线 f(x) = -0.35*(x-1.8)^2 + 2.8
        func = lambda x: -0.35 * ((x - 1.8) ** 2) + 2.8
        graph = axes.plot(func, x_range=[0.3, 3.7], color=self.theme.primary, stroke_width=3.5)

        curve_label = self.make_math(r"f(x)=2.8-0.35(x-1.8)^2", font_size=27, color=self.theme.primary)
        curve_label.move_to(LEFT*1.5 + UP*1.95)

        self.play(Create(axes), Create(graph), FadeIn(curve_label), run_time=1.5)
        self.pause(0.5)

        # 3. 初始低细分矩形 (n = 4)
        self.set_caption("把区间等分成 4 份，用每段左端点的函数值作为矩形的高。")
        n_tracker = ValueTracker(4)

        riemann_rig = DynamicRiemannRig(
            axes=axes,
            func=func,
            x_range=[0.5, 3.5],
            n_tracker=n_tracker,
            color_scheme=(self.theme.secondary, self.theme.success),
            fill_opacity=0.65,
            stroke_width=1.2,
            show_area_label=True
        )

        self.play(FadeIn(riemann_rig), run_time=1.0)
        self.pause(1.0)

        # 4. 动态细分：从 n=4 递增到 n=12
        self.set_caption("增加到 12 份，矩形的上边缘更贴近曲线。")
        self.play(n_tracker.animate.set_value(12), run_time=2.0, rate_func=smooth)
        self.pause(0.6)

        # 5. 极限逼近：从 n=12 递增到 n=40
        self.set_caption("继续增加到 40 份，看看面积和如何变化。")
        self.play(n_tracker.animate.set_value(40), run_time=3.0, rate_func=smooth)
        self.pause(0.5)

        self.set_caption("40 个矩形给出近似值。让分割无限加细，黎曼和的极限就是定积分。")
        integral_tex = self.make_math([r"\lim_{n\to\infty} S_n", "=",
                                       r"\int_{0.5}^{3.5} f(x)\,dx"], font_size=29)
        integral_tex[0].set_color(YELLOW)
        integral_tex[2].set_color(self.theme.primary)
        integral_tex.move_to(RIGHT * 4.15 + DOWN * 0.25)
        exact = self.make_math("=7.5705", font_size=31, color=self.theme.primary)
        exact.next_to(integral_tex, DOWN, buff=0.3)
        self.play(Write(integral_tex), FadeIn(exact))
        self.wait(2.8)
