"""从两个等面积的余形读出勾股定理。"""
from manim import *
from theme_config import ProofScene, WEST, EAST, MINT, SKY, GOLDEN


class Scene03Summary(ProofScene):
    def construct(self):
        super().construct()
        left, right = self.board(WEST), self.board(EAST, True)
        self.add(left, right)
        title = self.heading("两个大正方形的面积相等")
        note = self.note("各减去四个全等的三角形，剩下的面积仍然相等。")
        self.play(FadeIn(title), FadeIn(note))
        self.wait(1.5)
        self.play(*(group.animate.fade(0.88) for board in (left, right)
                    for group in board[:2]), run_time=1.35)
        self.wait(1.2)
        equation = MathTex("c^2", "=", "a^2", "+", "b^2", font_size=56).move_to(DOWN*2.66)
        terms = [left[2][0][1], right[2][0][1], right[2][1][1]]
        for i, color in zip([0, 2, 4], [GOLDEN, MINT, SKY]):
            equation[i].set_color(color)
        self.play(FadeOut(note), FadeOut(title))
        self.play(*(TransformFromCopy(label, equation[i]) for label, i in zip(terms, [0, 2, 4])),
                  FadeIn(equation[1]), FadeIn(equation[3]),
                  FadeIn(self.heading("勾股定理")), run_time=1.5)
        self.wait(2.5)
