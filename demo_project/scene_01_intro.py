"""从一个直角三角形开始。"""
from manim import *
from theme_config import ProofScene, A, B, GOLDEN, MINT, SKY, PAPER, WEST


class Scene01Intro(ProofScene):
    def construct(self):
        super().construct()
        start = LEFT * 2.5 + DOWN * 1.3
        u, v = start + RIGHT * A * 1.85, start + UP * B * 1.85
        sides = VGroup(Line(start, u, color=MINT), Line(start, v, color=SKY),
                       Line(u, v, color=GOLDEN)).set_stroke(width=5)
        mark = RightAngle(*sides[:2], length=0.27, color=PAPER)
        labels = VGroup(*(MathTex(name, color=color).next_to(line.get_center(), direction, buff=0.17)
                          for name, line, direction, color in zip(
                              "abc", sides, [DOWN, LEFT, UR], [MINT, SKY, GOLDEN])))
        title = self.heading("直角三角形的三条边，有什么关系？")
        self.play(Create(sides[:2]), Create(mark), run_time=0.9)
        self.play(Create(sides[2]), FadeIn(labels), FadeIn(title), run_time=0.8)
        note = self.note("两条直角边长为 a 和 b，斜边长为 c。")
        self.play(FadeIn(note))
        self.wait(1.4)

        board = self.board(WEST)
        frame, pieces, _ = board
        next_title = self.heading("把四个全等的三角形放进正方形")
        next_note = self.note("每条外边都由一段 a 和一段 b 拼成。")
        self.play(FadeOut(labels), FadeOut(mark), FadeOut(title), FadeOut(note), run_time=0.45)
        self.play(ReplacementTransform(sides, pieces[0]),
                  FadeIn(next_title), FadeIn(next_note), run_time=0.9)
        self.play(LaggedStart(*(TransformFromCopy(pieces[0], p) for p in pieces[1:]),
                              lag_ratio=0.4), Create(frame), run_time=1.8)
        lengths = VGroup(*(MathTex(t, color=c, font_size=36).next_to(
            frame.get_corner(DL) + RIGHT * x, DOWN)
            for t, c, x in [("a", MINT, A / 2), ("b", SKY, A + B / 2)]))
        side = MathTex("a+b", color=PAPER, font_size=44).move_to(RIGHT * 2.8 + UP * 0.25)
        self.play(FadeIn(lengths), Write(side))
        self.wait(1.4)
        self.play(FadeOut(lengths), FadeOut(side), FadeOut(next_note), FadeOut(next_title))
