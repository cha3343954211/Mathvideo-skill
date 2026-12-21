from pathlib import Path

from manim import FadeIn, FadeOut, Line, MathTex, ReplacementTransform, Succession, VGroup, Write
from manim import DOWN, LEFT, RIGHT

from camera_scene import CameraLesson, ease


PAPER = "#FBFAF5"
INK = "#24323C"
READ = "#53636D"
TEAL = "#076B62"
RUST = "#A23827"
EQUAL_X = -2.05
ROWS = (1.26, -.27, -1.86)


def formula(*parts, size=66, color=INK):
    return MathTex(*parts, font_size=size, color=color)


def left_at(obj, x, y):
    return obj.move_to([x, y, 0], aligned_edge=LEFT)


class WorkingLine:
    """A line of working with a fixed equals sign and independently writable terms."""
    def __init__(self, lhs, rhs, row):
        self.equal = formula("=").move_to([EQUAL_X, ROWS[row], 0])
        self.lhs = formula(lhs).next_to(self.equal, LEFT, buff=.19) if lhs is not None else None
        self.rhs = self.place(rhs)

    def place(self, rhs):
        return rhs.next_to(self.equal, RIGHT, buff=.23)

    def parts(self):
        return tuple(obj for obj in (self.lhs, self.equal, self.rhs) if obj is not None)

    def replace(self, scene, rhs):
        scene.play(Succession(FadeOut(self.rhs,run_time=.15),
                              FadeIn(self.place(rhs),run_time=.27)))
        self.rhs = rhs


class DoubleAngle(CameraLesson):
    PLAN = Path(__file__).with_name("plan.json")
    CAPTION_SIZE = 34
    CAPTION_COLOR = INK

    def construct(self):
        super().construct()
        self.camera.background_color = PAPER
        given = left_at(formula(r"\sin 2\alpha=",r"\frac{5}{13}",size=59),-5.4,2.67)
        allowed = left_at(formula(r"\frac{\pi}{4}<\alpha<\frac{\pi}{2}",size=57),1.45,2.67)
        given[1].set_color(TEAL)
        self.add(given,allowed)
        self.protect_text("已知正弦",given)
        self.protect_text("角度范围",allowed)

        def wait_to(cue, fraction):
            remaining = cue.duration*fraction-(self.renderer.time-self.take_start)
            if remaining >= .045:
                self.wait(remaining)

        def at(cue, fraction, action):
            wait_to(cue,fraction)
            action()

        def write(*objects, seconds=.5):
            self.play(*(Write(obj) for obj in objects),run_time=seconds,rate_func=ease)

        def underline(obj,color):
            line=Line(obj.get_left()+DOWN*(obj.height/2+.12),
                      obj.get_right()+DOWN*(obj.height/2+.12),color=color,stroke_width=4)
            write(line,seconds=.38)
            return line

        def dim(line):
            return [obj.animate.set_color(READ) for obj in line.parts()]

        wanted = left_at(formula(r"\cos 4\alpha,\quad\sin 4\alpha,\quad\tan 4\alpha",
                                 size=59,color=READ),-5.4,1.50)
        c_start=WorkingLine(r"\cos 4\alpha",formula(r"1-2",r"\sin^2 2\alpha"),0)
        c_start.rhs[1].set_color(TEAL)
        with self.beat("cosine") as cue:
            self.add(wanted)
            at(cue,.27,lambda:self.play(FadeOut(wanted),run_time=.25))
            at(cue,.36,lambda:write(c_start.lhs,c_start.equal))
            mark = Line(given.get_left()+DOWN*(given.height/2+.12),
                        given.get_right()+DOWN*(given.height/2+.12),color=TEAL,stroke_width=4)
            at(cue,.50,lambda:write(mark,seconds=.38))
            at(cue,.66,lambda:write(c_start.rhs,seconds=.68))

        c_insert=WorkingLine(None,formula(r"1-2\left(\frac{5}{13}\right)^2"),1)
        c_mid=WorkingLine(None,formula(r"1-\frac{50}{169}"),1)
        c_result=WorkingLine(None,formula(r"\frac{119}{169}",color=TEAL),2)
        with self.beat("substitute") as cue:
            self.play(*dim(c_start),FadeOut(mark),run_time=.27)
            at(cue,.18,lambda:write(c_insert.equal,c_insert.rhs,seconds=.58))
            at(cue,.49,lambda:c_insert.replace(self,c_mid.rhs))
            at(cue,.76,lambda:write(c_result.equal,c_result.rhs,seconds=.55))

        doubled = left_at(formula(r"\frac{\pi}{2}<2\alpha<\pi",size=66),-4.3,1.12)
        starting_range = left_at(allowed.copy(),-4.3,1.12)
        multiplier = formula(r"\times 2",size=48,color=RUST).next_to(starting_range,RIGHT,buff=.32)
        quadrant = left_at(self.make_text("第二象限",font_size=33,color=RUST),-4.3,-.20)
        target_sign = left_at(formula(r"\cos 2\alpha",size=66),-4.3,-1.40)
        sign = formula(r"<0",color=RUST).next_to(target_sign,RIGHT,buff=.17)
        with self.beat("sign") as cue:
            self.play(FadeOut(VGroup(*c_start.parts(),c_insert.equal,c_insert.rhs,
                                     c_result.equal,c_result.rhs)),run_time=.31)
            wait_to(cue,.18)
            self.release("角度范围")
            self.play(ReplacementTransform(allowed,starting_range),run_time=.55,rate_func=ease)
            self.protect_text("演算中的范围",starting_range)
            at(cue,.36,lambda:write(multiplier,seconds=.34))
            wait_to(cue,.45)
            self.release("演算中的范围")
            self.play(ReplacementTransform(starting_range,doubled),FadeOut(multiplier),
                      run_time=.53,rate_func=ease)
            self.protect_text("第二象限区间",doubled)
            at(cue,.65,lambda:self.play(FadeIn(quadrant),run_time=.32))
            at(cue,.78,lambda:write(target_sign,seconds=.36))
            at(cue,.84,lambda:write(sign,seconds=.38))

        root=WorkingLine(r"\cos 2\alpha",formula(r"-",r"\sqrt{1-\sin^2 2\alpha}"),0)
        root.rhs[0].set_color(RUST)
        root_sub=WorkingLine(None,formula(r"-\sqrt{1-(5/13)^2}"),1)
        root_final=WorkingLine(None,formula(r"-\frac{12}{13}",color=RUST),2)
        with self.beat("root") as cue:
            self.play(FadeOut(VGroup(target_sign,sign,quadrant)),
                      doubled.animate.move_to([1.45,2.67,0],aligned_edge=LEFT),
                      run_time=.39,rate_func=ease)
            at(cue,.17,lambda:write(*root.parts(),seconds=.61))
            at(cue,.44,lambda:write(root_sub.equal,root_sub.rhs,seconds=.52))
            at(cue,.75,lambda:write(root_final.equal,root_final.rhs,seconds=.53))

        pair = left_at(formula(r"\cos 2\alpha=",r"-\frac{12}{13}",size=57),1.45,2.67)
        pair[1].set_color(RUST)
        s_start=WorkingLine(r"\sin 4\alpha",formula(r"2\sin 2\alpha\cos 2\alpha"),0)
        s_sub=WorkingLine(None,
                          formula(r"2\cdot",r"\frac{5}{13}",r"\cdot",r"\biggl(-\frac{12}{13}\biggr)"),1)
        s_sub.rhs[1].set_color(TEAL)
        s_sub.rhs[3].set_color(RUST)
        s_result=WorkingLine(None,formula(r"-\frac{120}{169}",color=RUST),2)
        with self.beat("sine") as cue:
            self.release("第二象限区间")
            self.play(FadeOut(VGroup(*root.parts(),root_sub.equal,root_sub.rhs,
                                     root_final.equal,root_final.rhs,doubled)),
                      FadeIn(pair),run_time=.34)
            self.protect_text("二倍角余弦",pair)
            at(cue,.12,lambda:write(*s_start.parts(),seconds=.6))
            at(cue,.42,lambda:write(s_sub.equal,s_sub.rhs,seconds=.62))
            at(cue,.74,lambda:write(s_result.equal,s_result.rhs,seconds=.52))

        saved_sin=WorkingLine(r"\sin 4\alpha",formula(r"-\frac{120}{169}"),0)
        saved_cos=WorkingLine(r"\cos 4\alpha",formula(r"\frac{119}{169}"),1)
        tangent=WorkingLine(r"\tan 4\alpha",formula(r"\frac{-120/169}{119/169}"),2)
        with self.beat("tangent") as cue:
            self.release("已知正弦")
            self.release("二倍角余弦")
            self.play(FadeOut(VGroup(given,pair,*s_start.parts(),s_sub.equal,s_sub.rhs,
                                     s_result.equal,s_result.rhs)),run_time=.3)
            write(*saved_sin.parts(),*saved_cos.parts(),seconds=.53)
            at(cue,.28,lambda:write(*tangent.parts(),seconds=.63))
            at(cue,.72,lambda:tangent.replace(self,formula(r"-\frac{120}{119}",color=TEAL)))
