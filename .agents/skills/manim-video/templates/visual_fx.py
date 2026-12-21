"""
Minimalist Visual Shading & Pure Elegance Engine for Manim
==========================================================
追求 3Blue1Brown 与现代顶级学术期刊的纯粹留白克制美学：
1. FocusDimming: 视线暗场聚光（次要元素淡化沉降，彻底避免与公式穿插碰撞）
2. SleekHorizon: 极简纯净下划线 (1.5px 极细微流光，从中心向两侧丝滑展开)
3. PureTypography: 彻底杜绝任何多余的色块框与发光晕染，保持公式矢量笔画极致锐利
"""

import numpy as np
from manim import (
    VGroup, VMobject, Dot, Circle, Line,
    rate_functions, smooth,
    FadeIn, FadeOut, Create, AnimationGroup,
    DOWN, UP, LEFT, RIGHT,
    WHITE, YELLOW, GOLD, BLUE, TEAL, PURPLE
)


class MinimalistVisualFX:
    """极简克制高级视效"""

    @staticmethod
    def create_sleek_horizon(
        target_mobject: VMobject,
        accent_color=GOLD,
        width_ratio: float = 1.05,
        stroke_width: float = 1.6,
        buff: float = 0.22
    ) -> Line:
        """
        极简流光地平线：
        在公式正下方平滑展开一条极细克制的细线 (1.6px)，无多余边框。
        """
        w = target_mobject.get_width() * width_ratio
        center = target_mobject.get_center()
        y = target_mobject.get_bottom()[1] - buff

        start = np.array([center[0] - w / 2, y, 0])
        end = np.array([center[0] + w / 2, y, 0])

        horizon = Line(
            start=start,
            end=end,
            stroke_color=accent_color,
            stroke_width=stroke_width,
            stroke_opacity=0.8
        )
        return horizon

    @staticmethod
    def play_pure_revelation(
        scene,
        target_formula: VMobject,
        accent_color=GOLD,
        background_mobjects=None,
        sink_shift=DOWN * 0.45,
        run_time: float = 1.8
    ):
        """
        3Blue1Brown 标志性纯粹顿悟时刻：
        1. 背景几何与坐标系不仅平滑暗化至 10%，而且轻微向外沉降 (Sink & Dim)，腾出巨大的视觉留白；
        2. 核心公式纯净显现，下方纤细地平线从中心向两侧优雅生长展开；
        3. 彻底杜绝任何生硬矩形底色框，视觉完全通透。
        """
        horizon = MinimalistVisualFX.create_sleek_horizon(
            target_formula,
            accent_color=accent_color,
            width_ratio=1.05,
            stroke_width=1.6,
            buff=0.22
        )

        anims = [
            Create(horizon, run_time=run_time * 0.85, rate_func=smooth),
        ]

        if background_mobjects:
            for mob in background_mobjects:
                if isinstance(mob, VMobject):
                    anims.append(
                        mob.animate(run_time=run_time * 0.8, rate_func=smooth)
                            .set_opacity(0.10)
                            .shift(sink_shift)
                    )

        scene.play(*anims)
        return horizon


class SleekPulse:
    """极简微呼吸动画组件"""
    @staticmethod
    def attach_subtle_breath(line_mobject: Line, min_opacity: float = 0.5, max_opacity: float = 0.9, period: float = 2.4):
        def updater(mob, dt):
            t = getattr(mob, "_breath_t", 0.0) + dt
            setattr(mob, "_breath_t", t)
            phase = (np.sin(t * (2 * np.pi / period)) + 1.0) / 2.0
            mob.set_stroke(opacity=min_opacity + (max_opacity - min_opacity) * phase)
        line_mobject.add_updater(updater)
        return line_mobject


class MotionCurve:
    """有机缓动曲线预设，避免机械线性运动"""
    settle = staticmethod(rate_functions.ease_out_cubic)
    glide = staticmethod(rate_functions.ease_in_out_cubic)
    pop = staticmethod(rate_functions.ease_out_back)
    soft = staticmethod(smooth)

    @staticmethod
    def spring_settle(t: float) -> float:
        """轻阻尼弹簧落位曲线：起步轻快、末端柔和回稳，无生硬急刹。"""
        if t <= 0.0:
            return 0.0
        if t >= 1.0:
            return 1.0
        return 1.0 - np.exp(-6.2 * t) * np.cos(1.35 * np.pi * t)


def add_soft_shadow(
    mobject: VMobject,
    offset=(0.06, -0.07, 0.0),
    opacity: float = 0.14,
    color: str = "#153634",
) -> VGroup:
    """
    为几何图形或卡片添加轻投影，形成纸片层叠感。
    返回 VGroup(shadow, mobject)，使用 group[1] 引用原对象。
    """
    shadow = mobject.copy()
    shadow.set_stroke(width=0, opacity=0)
    shadow.set_fill(color=color, opacity=opacity)
    shadow.shift(np.array(offset, dtype=float))
    return VGroup(shadow, mobject)


def dim_history_anims(history_mobjects, opacity: float = 0.46, run_time: float = 0.45):
    """生成将历史步骤平滑降透明度的动画列表，使视线聚焦当前步骤。"""
    return [
        mob.animate(run_time=run_time, rate_func=MotionCurve.soft).set_opacity(opacity)
        for mob in history_mobjects
        if mob is not None
    ]


def subtle_paper_plate(
    width: float,
    height: float,
    center,
    fill_color: str = "#F4EEE0",
    stroke_color: str = "#E2D8C3",
    corner_radius: float = 0.22,
):
    """在保留纯净原背景的前提下，为图形主舞台添加极轻的书页插图托盘。"""
    from manim import RoundedRectangle
    return RoundedRectangle(
        width=width,
        height=height,
        corner_radius=corner_radius,
        fill_color=fill_color,
        fill_opacity=0.85,
        stroke_color=stroke_color,
        stroke_width=1.8,
    ).move_to(np.array(center, dtype=float))


def align_equation_row(lhs_group: VGroup, equals_mob: VMobject, rhs_group: VGroup, equals_x: float, y: float, buff: float = 0.16) -> VGroup:
    """按等号中心横坐标精确对齐单行等式，方便多行推导垂直对齐。"""
    equals_mob.move_to(np.array([equals_x, y, 0.0]))
    lhs_group.next_to(equals_mob, LEFT, buff=buff, aligned_edge=DOWN)
    rhs_group.next_to(equals_mob, RIGHT, buff=buff, aligned_edge=DOWN)
    # 微调基线使左、右与等号视觉居中对齐
    lhs_group.shift(UP * (equals_mob.get_center()[1] - lhs_group.get_center()[1]))
    rhs_group.shift(UP * (equals_mob.get_center()[1] - rhs_group.get_center()[1]))
    return VGroup(lhs_group, equals_mob, rhs_group)



