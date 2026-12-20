"""从可微曲线上的一点出发，用三段旁白说明极大值点的切线。"""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import *
from theme_config import NordScene, DynamicTangentRig

class AudioSyncScene(NordScene):
    ENABLE_VOICEOVER = True  # 激活真人质感 TTS 配音
    TTS_ENGINE = os.getenv("MATHVIDEO_TTS", "local")
    VOICE_NAME = os.getenv("MATHVIDEO_VOICE", "kangkang" if TTS_ENGINE == "local" else "zh-CN-YunxiNeural")

    def construct(self):
        super().construct()

        # 1. 标题与引入
        self.play_show_title("切线的斜率怎样变化？", "")

        # 2. 坐标系与函数
        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[-3, 4, 1],
            x_length=7.5,
            y_length=5.0,
            axis_config={"color": "#8298B2", "stroke_width": 2}
        ).shift(DOWN * 0.4 + LEFT * 1.5)

        func = lambda x: 0.25 * (x**3) - x + 0.5
        graph = axes.plot(func, x_range=[-2.8, 2.8], color=self.theme.primary, stroke_width=3.5)

        x_tracker = ValueTracker(-2.2)
        rig = DynamicTangentRig(
            axes=axes,
            func=func,
            tracker=x_tracker,
            tangent_length=3.2,
            tangent_color=self.theme.accent,
            dot_color=self.theme.accent,
            show_slope_label=True,
            show_projections=True,
            label_position=RIGHT * 4,
            decimal_places=2
        )

        with self.voiceover("在曲线上取一点。函数在这一点的导数，等于切线的斜率。") as cue:
            self.play(Create(axes), Create(graph), run_time=cue.duration * .32)
            self.play(FadeIn(rig), run_time=cue.duration * .2)
            identity = self.make_math("k=f'(x)", color=self.theme.accent).move_to(RIGHT*4+UP)
            self.play(Write(identity), run_time=cue.duration * .3)

        with self.voiceover("让点沿着曲线向右移动。切线越来越平，斜率逐渐减小。") as cue:
            self.play(x_tracker.animate.set_value(-2 / np.sqrt(3)), run_time=cue.duration,
                      rate_func=linear)

        with self.voiceover("到达极大值点，切线变成水平线。这里的导数等于零。") as cue:
            point = rig.dot.get_center()
            horizontal = DashedLine(point + LEFT * 2.45, point + RIGHT * 2.45,
                                    color=self.theme.accent, stroke_width=3)
            conclusion = self.make_math(r"f'(x_0)=0", color=self.theme.accent)
            conclusion.move_to(RIGHT * 4 + DOWN * 1.2)
            marker = self.make_math("x_0", font_size=30).next_to(axes.c2p(-2 / np.sqrt(3), 0), DOWN)
            self.play(FadeIn(marker), Create(horizontal), run_time=cue.duration * .4)
            self.play(Write(conclusion), run_time=cue.duration * .35)
        self.wait(0.8)
