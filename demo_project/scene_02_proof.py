"""验证中央正方形，平移四块三角形中的三块。"""
from manim import *
from theme_config import ProofScene, WEST, EAST, GOLDEN


class Scene02Proof(ProofScene):
    def construct(self):
        super().construct()
        frame, pieces, center = self.board(WEST)
        self.add(frame, pieces)
        title = self.heading("中间的四边形，为什么是正方形？")
        note = self.note("四条边都是斜边，长度都是 c。")
        edges = center[0][0].get_vertices()
        lengths = VGroup()
        for i, p in enumerate(edges):
            mid = (p + edges[(i+1) % 4]) / 2
            lengths.add(MathTex("c", font_size=32, color=GOLDEN).move_to(
                mid + 0.23 * normalize(mid - WEST)))
        self.play(FadeIn(title), Create(center[0][0]), FadeIn(note))
        self.play(FadeIn(lengths))
        self.wait(1.2)

        corner = RightAngle(Line(edges[0], edges[1]), Line(edges[0], edges[3]),
                            length=0.25, color=GOLDEN)
        angles = self.note("相邻的两个锐角互余，所以每个内角都是直角。")
        calc = VGroup(MathTex(r"\alpha+\beta=90^\circ"),
                      MathTex(r"180^\circ-(\alpha+\beta)=90^\circ", color=GOLDEN)
                      ).arrange(DOWN, buff=0.5).scale(0.82).move_to(EAST)
        labels = VGroup(MathTex(r"\alpha", font_size=28).move_to(edges[0] + LEFT*.78 + UP*.22),
                        MathTex(r"\beta", font_size=28).move_to(edges[0] + RIGHT*.58 + UP*.26))
        self.play(FadeOut(note), FadeIn(labels), run_time=0.4)
        self.play(FadeIn(angles), Write(calc[0]))
        self.play(Create(corner), Write(calc[1]), run_time=1.2)
        self.wait(1.7)
        self.play(FadeIn(center[0][1]), FadeOut(calc), FadeOut(angles),
                  FadeOut(corner), FadeOut(labels), FadeOut(lengths), FadeOut(title))

        title = self.heading("同样的四块三角形，换一种拼法")
        note = self.note("在右边平移三块三角形，拼出两个矩形。")
        other, target, areas = self.board(EAST, True)
        moving = pieces.copy()
        self.add(moving)
        self.play(FadeIn(title), FadeIn(note), Create(other),
                  moving.animate.shift(EAST - WEST), run_time=1.5)
        self.wait(0.5)
        self.play(*(moving[i].animate.move_to(target[i]) for i in range(3)), run_time=2.2)
        self.play(FadeOut(note), FadeIn(areas), run_time=0.8)
        final = self.note("剩下的两个正方形，边长分别是 a 和 b。")
        self.play(FadeIn(final))
        self.wait(2)
        self.play(FadeOut(final), FadeOut(title))
