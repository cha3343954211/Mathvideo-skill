from pathlib import Path
from manim import *
from camera_scene import CameraLesson
from paper_rig import PaperRig

INK, BG, BLUE, RED = "#153634", "#FCF7E9", "#006A65", "#AB381F"
SEA, GOLD = "#91D4C3", "#FFB052"


class Paper(CameraLesson):
    PLAN = Path(__file__).with_name("plan.json")
    CAPTION_SIZE = 36
    CAPTION_COLOR = INK

    def construct(self):
        super().construct()
        self.camera.background_color=BG
        rig=PaperRig([-5,-1,0],6,3,4)
        def label(txt,where,color=INK,size=36):
            return self.make_text(txt,font_size=size,color=color).move_to(where)
        def outline(shape):
            return Polygon(*shape,stroke_color=INK,stroke_width=4,fill_opacity=0)
        def corner(r):
            f=r.foot
            return VMobject(color=INK,stroke_width=4).set_points_as_corners(
                [f+.26*UP,f+.26*(RIGHT+UP),f+.26*RIGHT])
        dots=VGroup(*[Dot([i,j,0],radius=.023,color="#C6C1AE") for i in range(-8,11) for j in range(-4,5)])
        sheet=outline(rig.vertices(4)).set_fill(SEA,1)
        base=label("6 cm",[-2,-1.62,0],BLUE,44)
        side=label("5 cm",[-4.56,.8,0],RED,44)
        along=Line(rig.a,rig.b,color=BLUE,stroke_width=8)
        diag=Line(rig.a,rig.d,color=RED,stroke_width=8)
        self.add(dots,sheet)
        with self.beat("choice") as b:
            self.play(Create(along),FadeIn(base),run_time=b.duration*.28)
            self.protect_text("底",base)
            self.play(Create(diag),FadeIn(side),run_time=b.duration*.27)
            self.protect_text("斜边",side)
            query=label("6 × 5 ？",UP*3.03,RED,45)
            self.wait(b.duration*.16)
            self.play(FadeIn(query),run_time=.78)
        body,flap=rig.pieces(INK,SEA,GOLD)
        cut=DashedLine(rig.d,rig.foot,color=INK,stroke_width=5,dash_length=.13)
        right=corner(rig)
        with self.beat("cut") as b:
            self.release("斜边")
            self.play(FadeOut(VGroup(side,diag,query)),run_time=.36)
            self.play(Create(cut),run_time=b.duration*.44)
            self.add(body,flap,along,cut)
            self.remove(sheet)
            self.play(Create(right),run_time=.38)
        ghost=DashedVMobject(outline([rig.a,rig.foot,rig.d]),num_dashes=32).set_color("#8D8068")
        with self.beat("move") as b:
            self.release("底")
            self.add(ghost)
            self.play(FadeOut(VGroup(cut,right,along,base)),run_time=.32)
            self.play(flap.animate.shift(rig.delta),run_time=b.duration*.66)
        border=outline(rig.rectangle())
        seam=Line(rig.b,rig.c,color=RED,stroke_width=7)
        with self.beat("seam") as b:
            self.play(Create(seam),run_time=b.duration*.24)
            self.play(FadeOut(ghost),self.shot([2,.24,0],11.4,b.duration*.36,"将拼成的长方形移到画面中央"))
            self.play(Create(border),FadeOut(seam),run_time=b.duration*.27)
        w=label("6 cm",[2,-1.54,0],BLUE)
        h=label("3 cm",[-2.04,.5,0],RED)
        ruler=rig.ruler("vertical",RED)
        floor=Line(*rig.rectangle()[:2],color=BLUE,stroke_width=7)
        with self.beat("measure") as b:
            self.play(Create(floor),FadeIn(w),run_time=b.duration*.24)
            self.protect_text("长方形底",w)
            self.play(Create(ruler),run_time=b.duration*.34)
            self.reveal_answer()
            self.play(FadeIn(h),run_time=.36)
            self.protect_text("垂直高度",h)
        eq=VGroup(label("6",ORIGIN,BLUE),label("×",ORIGIN),label("3",ORIGIN,RED),
                  label("= 18 cm²",ORIGIN)).arrange(RIGHT,buff=.18).move_to([2,2.82,0])
        with self.beat("area") as b:
            self.play(TransformFromCopy(w,eq[0]),FadeIn(eq[1]),TransformFromCopy(h,eq[2]),run_time=b.duration*.38)
            self.reveal_answer()
            self.play(FadeIn(eq[3]),run_time=.82)
        self.release("长方形底")
        self.release("垂直高度")
        small=PaperRig(rig.a,6,3,1)
        top_line=DashedLine([-6,2,0],[6,2,0],color=BLUE)
        with self.beat("test") as b:
            self.play(FadeOut(VGroup(eq,w,h,ruler,border,floor)),self.wide(b.duration*.23,"展示底不动，顶边平移"))
            self.play(flap.animate.shift(-rig.delta),run_time=b.duration*.21)
            self.remove(body,flap)
            self.add(sheet)
            self.play(Create(top_line),FadeIn(along),run_time=.45)
            self.play(Transform(sheet,outline(small.vertices(1)).set_fill(SEA,1)),run_time=b.duration*.34)
        rest,piece=small.pieces(INK,SEA,GOLD)
        with self.beat("resolve") as b:
            self.remove(sheet)
            self.add(rest,piece,along)
            self.play(FadeIn(base),Create(small.ruler("vertical",RED)),run_time=b.duration*.24)
            self.play(piece.animate.shift(small.delta),FadeOut(top_line),FadeOut(along),FadeOut(base),run_time=b.duration*.28)
            self.reveal_answer()
            self.play(FadeIn(eq.copy().move_to([-1,2.88,0])),run_time=.86)
