from pathlib import Path

import numpy as np
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedVMobject, FadeIn, FadeOut,
    GrowFromCenter, Line, MathTex, Rectangle, ReplacementTransform, UpdateFromAlphaFunc,
    Write, VGroup, PI,
)

from camera_scene import CameraLesson, ease


PAPER, INK, MUTED = "#FAF8F1", "#253440", "#626D73"
BLUE, BLUE_FILL = "#19506E", "#B6D1DB"
GOLD, GOLD_FILL = "#895017", "#F1D198"
RED, RED_FILL = "#A43523", "#F3BCAB"


def math(*parts, size=59, color=INK):
    return MathTex(*parts, font_size=size, color=color)


def on_left(obj, x, y):
    return obj.move_to([x, y, 0], aligned_edge=LEFT)


def tile(lower, width, height, edge, fill):
    return Rectangle(width=width, height=height, stroke_color=edge, stroke_width=2.5,
                     fill_color=fill, fill_opacity=1).move_to(lower + [width/2, height/2, 0])


def ruler(start, end, label, direction, color):
    start, end = np.asarray(start), np.asarray(end)
    mid = (start+end)/2
    return VGroup(
        Line(start, end, color=color, stroke_width=2.3),
        *(Line(p-direction*.075, p+direction*.075, color=color, stroke_width=2.3)
          for p in (start,end)),
        math(label,size=65,color=color).move_to(mid+direction*.31),
    )


class CompleteSquare(CameraLesson):
    PLAN = Path(__file__).with_name("plan.json")
    CAPTION_COLOR = INK
    CAPTION_SIZE = 33

    def construct(self):
        super().construct()
        self.camera.background_color = PAPER
        # Example length x=4.2 units on a common scale. Algebra keeps x symbolic.
        unit, x_value = .62, 4.2
        side, three = unit*x_value, unit*3
        origin = np.array([-5.90,-2.12,0])
        corner = origin + side*(RIGHT+UP)
        strip_left = origin + side*RIGHT
        upper_left = origin + side*UP
        whole_width = side+three

        square = tile(origin, side, side, BLUE, BLUE_FILL)
        long_strip = tile(strip_left, 2*three, side, GOLD, GOLD_FILL)
        first = tile(strip_left, three, side, GOLD, GOLD_FILL)
        second = tile(strip_left+three*RIGHT, three, side, GOLD, GOLD_FILL)
        gap = tile(corner, three, three, RED, RED_FILL)
        x_squared = math(r"x^2",color=BLUE).move_to(square)
        six_x = math(r"6x",color=GOLD).move_to(long_strip)
        one_three_x = math(r"3x",size=66,color=GOLD).move_to(first)
        two_three_x = math(r"3x",size=66,color=GOLD).move_to(second)
        nine = math("9",size=66,color=RED).move_to(gap)
        x_ruler = ruler(origin+DOWN*.24,strip_left+DOWN*.24,"x",DOWN,BLUE)
        six_ruler = ruler(strip_left+DOWN*.24,strip_left+2*three*RIGHT+DOWN*.24,"6",DOWN,GOLD)
        save_ruler = ruler(strip_left+DOWN*.24,strip_left+three*RIGHT+DOWN*.24,"3",DOWN,GOLD)
        model = on_left(math("x>0",size=39,color=MUTED),-5.90,2.98)

        expression = on_left(math(r"x^2",r"+",r"6x",size=65),1.0,1.13)
        split = on_left(math(r"x^2",r"+",r"3x",r"+",r"3x",size=65),1.0,1.13)
        for row in (expression,split):
            row[0].set_color(BLUE)
            for term in row[2::2]:
                term.set_color(GOLD)

        with self.beat("start") as cue:
            self.add(model,square,long_strip,x_squared,six_x,x_ruler,six_ruler)
            self.play(Write(expression),run_time=.70,rate_func=ease)
            self.protect_text("原式", expression)
            self.mark_evidence("方块面积 x²，长条面积 6x")
            self.wait(max(.2,cue.duration*.43))
            self.play(long_strip.animate.set_stroke(GOLD,width=4),run_time=.36,rate_func=ease)

        split_line = Line(strip_left+three*RIGHT,strip_left+three*RIGHT+side*UP,
                          stroke_color=GOLD,stroke_width=4)
        extra_ruler = ruler(strip_left+three*RIGHT+DOWN*.24,
                            strip_left+2*three*RIGHT+DOWN*.24,"3",DOWN,GOLD)
        with self.beat("split") as cue:
            self.play(Create(split_line),run_time=.61,rate_func=ease)
            self.remove(long_strip,split_line)
            self.add(first,second)
            self.play(FadeOut(six_x),FadeIn(one_three_x),FadeIn(two_three_x),
                      FadeOut(six_ruler),FadeIn(save_ruler),FadeIn(extra_ruler),
                      run_time=.49,rate_func=ease)
            self.protect_text("右侧面积",one_three_x)
            self.protect_text("待转动面积",two_three_x)
            self.release("原式")
            self.play(ReplacementTransform(expression,split),run_time=.6,rate_func=ease)
            self.protect_text("拆分式",split)
            self.mark_evidence("一条 6x 已拆成两条 3x")
            self.wait(max(.1,cue.duration*.18))

        missing = DashedVMobject(gap.copy().set_fill(opacity=0),num_dashes=24)
        old_pose = second.copy()
        source = second.get_center()
        destination = upper_left + side/2*RIGHT + three/2*UP
        def place_strip(piece, t):
            middle = (1-t)*source + t*destination + .65*np.sin(PI*t)*UP
            piece.become(old_pose.copy().rotate(PI/2*t).move_to(middle))
            two_three_x.move_to(middle)

        with self.beat("move") as cue:
            self.play(FadeOut(extra_ruler),run_time=.23)
            self.wait(max(.10,cue.duration*.17))
            self.play(UpdateFromAlphaFunc(second,place_strip,run_time=1.78,rate_func=ease))
            self.play(Create(missing),run_time=.56,rate_func=ease)
            self.mark_evidence("同一块 3x 旋转平移后，右上留下缺角")

        across = ruler(corner+three*UP+.22*UP,corner+three*(RIGHT+UP)+.22*UP,"3",UP,RED)
        upright = ruler(corner+three*RIGHT+.22*RIGHT,corner+three*(RIGHT+UP)+.22*RIGHT,"3",RIGHT,RED)
        outer_measure = ruler(upper_left+(three+.24)*UP,
                              upper_left+whole_width*RIGHT+(three+.24)*UP,"x+3",UP,INK)
        outer = Rectangle(width=whole_width,height=whole_width,stroke_color=INK,stroke_width=2.6)
        outer.move_to(origin+whole_width/2*(RIGHT+UP))
        filled = on_left(math(r"x^2+6x",r"+9",size=61),1.0,1.13)
        filled[1].set_color(RED)
        whole_formula = on_left(math(r"=",r"(x+3)^2",size=65),1.0,-.10)
        with self.beat("gap") as cue:
            self.play(FadeIn(across),FadeIn(upright),run_time=.46)
            self.protect_text("缺角横边",across[-1])
            self.protect_text("缺角竖边",upright[-1])
            self.mark_evidence("缺角两边都长 3，可读出 3×3")
            self.wait(max(.2,cue.duration*.19))
            self.release("拆分式")
            self.play(GrowFromCenter(gap),FadeOut(missing),FadeOut(split),run_time=.64,rate_func=ease)
            self.play(Write(nine),Write(filled),run_time=.59,rate_func=ease)
            self.protect_text("补齐后的面积",filled)
            self.release("缺角横边")
            self.release("缺角竖边")
            self.play(FadeOut(across),FadeOut(upright),Create(outer),
                      FadeIn(outer_measure),run_time=.60,rate_func=ease)
            self.protect_text("外框边长",outer_measure[-1])
            self.play(Write(whole_formula),run_time=.55,rate_func=ease)
            self.mark_evidence("补入面积 9 后，外框边长为 x+3")

        # Preserve the full-square outline to keep the subtraction visually legible.
        original_area = on_left(math(r"x^2+6x",size=61),1.0,1.13)
        result = on_left(math(r"=",r"(x+3)^2",r"-9",size=61),1.0,-.10)
        result[2].set_color(RED)
        with self.beat("balance") as cue:
            self.release("补齐后的面积")
            self.play(gap.animate.set_fill(RED_FILL,opacity=.02),nine.animate.set_opacity(0),
                      Create(missing),FadeOut(filled),FadeOut(whole_formula),run_time=.74,rate_func=ease)
            self.play(Write(original_area),Write(result),run_time=.63,rate_func=ease)
            self.protect_text("配方恒等式",result)
            self.mark_evidence("新增面积 9 退出，右侧从完整平方减 9")
            self.wait(max(.2,cue.duration*.34))
            self.play(outer.animate.set_stroke(MUTED,width=1.7),run_time=.37)
