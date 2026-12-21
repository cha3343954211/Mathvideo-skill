from pathlib import Path
from manim import *
from camera_scene import CameraLesson, ease

class SineCamera(CameraLesson):
    PLAN = Path(__file__).with_name("plan.json")
    def construct(self):
        super().construct()
        self.camera.background_color="#0C1A2B"
        gold, mint, white, dim, coral="#FFBC66","#51E0CA","#EFF4F8","#547088","#FF8B80"
        c=4.45*LEFT+.12*UP
        o=1.25*LEFT+.12*UP
        r=1.86
        def label(s,x,y,size=24,col=white):
            return self.make_text(s,font_size=size,color=col).move_to([x,y,0])
        a=ValueTracker(0)
        def p():
            t=a.get_value()
            return c+r*(RIGHT*np.cos(t)+UP*np.sin(t))
        def q(t):
            return o+RIGHT*7*t/TAU+UP*r*np.sin(t)
        # Build one angular grid. Reveal a prefix without moving earlier vertices.
        full_curve = VMobject(stroke_width=5,stroke_color=mint).set_points_as_corners(
            [q(v) for v in np.linspace(0,TAU,361)]
        )
        ring=Circle(radius=r,color="#A1B6CD",stroke_width=3).move_to(c)
        ray=always_redraw(lambda:Line(c,p(),color=gold,stroke_width=4))
        ball=Dot(p(),radius=.107,color=gold).set_z_index(8)
        ball.add_updater(lambda m:m.move_to(p()))
        axis=Line(c-2.12*RIGHT,c+2.12*RIGHT,color=dim)
        center=Dot(c,color=white,radius=.06)
        self.add(axis,ring,ray,center,ball)
        # Open on the moving point and its vertical shadow.
        rail=Line(1.4*RIGHT+UP*(.12-r),1.4*RIGHT+UP*(.12+r),color=dim)
        shadow=always_redraw(lambda:Dot(1.4*RIGHT+UP*p()[1],color=mint,radius=.095))
        guide=always_redraw(lambda:DashedLine(p(),1.4*RIGHT+UP*p()[1],color=gold,stroke_width=2))
        note=label("高度",1.4,2.34,26,mint)
        self.add(rail,guide,shadow)
        def turn(t,d):
            self.play(a.animate.set_value(t),rate_func=linear,run_time=d)
        self.pose(p()+.32*UP, 6.2)
        with self.beat("start") as b:
            self.play(a.animate(rate_func=linear,run_time=b.duration*.92).set_value(TAU),
                      FadeIn(note,run_time=b.duration*.49,rate_func=squish_rate_func(smooth,.64,.94)),
                      self.shot(2.48*LEFT+.13*UP,10.65, b.duration*.49,"从圆周上的点拉远，看见高度投影"))
            guide.clear_updaters()
            shadow.clear_updaters()
        a.set_value(0)
        with self.beat("unit") as b:
            self.play(FadeOut(VGroup(guide,shadow,note,rail),run_time=.5),
                      FadeIn(label("单位圆",-4.45,2.97,30),run_time=1.1),
                      self.shot(c+.24*UP,10.9,1.12,"圆心归中，标出半径"))
            one=label("1",-3.54,.46,25,gold)
            self.play(FadeIn(one),run_time=.6)
            self.wait(.12)
            self.play(Create(Line(c-r*UP,c+r*UP,color=dim)),FadeIn(label("0",-4.7,-.14)),FadeOut(one))
        graph=VGroup(Arrow(o-.22*RIGHT,o+7.64*RIGHT,buff=0,color=dim,stroke_width=3),
                     Arrow(o-2.16*UP,o+2.38*UP,buff=0,color=dim,stroke_width=3),
                     label("角度",6.33,-.23,20),label("高度",-1.25,2.8,21))
        for v in [1,0,-1]:
            graph.add(label(str(v).replace("-","−"),-1.57,.12+r*v,21))
            if v:
                graph.add(Line(o+r*v*UP,o+r*v*UP+7*RIGHT,color="#284157",stroke_width=2))
        for j in range(1,5):
            x=-1.25+1.75*j
            graph.add(label(str(90*j)+"°",x,-2.27,21),
                      Line([x,-1.91,0],[x,2.16,0],color="#284157",stroke_width=2))
        curve=full_curve.copy()
        curve.add_updater(lambda line:line.pointwise_become_partial(
            full_curve,0,np.clip(a.get_value()/TAU,0,1)),call_updater=True)
        link=always_redraw(lambda:DashedLine(p(),q(a.get_value()),dash_length=.09,color=gold,stroke_width=2))
        for index in (4,6,7):
            graph[index].add_background_rectangle(color=self.camera.background_color,opacity=1,buff=.035)
            graph[index].set_z_index(6)
        tip=Dot(o,color=mint,radius=.096).set_z_index(9)
        tip.add_updater(lambda m:m.move_to(q(a.get_value())))
        def height():
            sign=np.sin(a.get_value())
            return Line(p()*RIGHT+c*UP,p()+1e-6*UP,stroke_width=6,color=mint if sign>=0 else coral)
        bar=always_redraw(height)
        second_ticks=VGroup(*[label(str(360+90*j)+"°",-1.25+1.75*j,-2.27,21, gold) for j in range(5)])
        with self.beat("rise") as b:
            self.play(FadeIn(graph,run_time=1.15),self.wide(b.duration*.34,"沿横轴向右展开坐标系"))
            self.add(curve,link,tip,bar)
            for name, obj in [("圆周点",ball), ("曲线端点",tip), ("高度 1",graph[4]),
                              ("高度 0",graph[6]), ("高度 −1",graph[7]), ("高度轴标题",graph[3])]:
                self.protect(name, obj)
            turn(PI/6,b.duration*.64)
        with self.beat("top") as b:
            self.play(a.animate(rate_func=ease,run_time=b.duration*.6).set_value(PI/2),
                      self.shot(lambda: ((c+q(a.get_value()))*.5+.57*RIGHT)*RIGHT,
                                12.7,b.duration*.6,"跟随曲线端点，保留圆顶与波峰"))
            self.reveal_answer()
            self.play(Indicate(graph[4],color=mint),run_time=.65)
        with self.beat("guess") as b:
            hint=Arc(radius=r,start_angle=PI/2,angle=PI/2,arc_center=c,color=gold,stroke_width=5)
            self.play(Create(hint),run_time=b.duration*.55)
            self.play(FadeOut(hint),run_time=.6)
        with self.beat("half") as b:
            turn(PI,b.duration*.39)
            self.reveal_answer()
            self.wait(.45)
            self.play(Indicate(graph[6],color=gold),run_time=.8)
        with self.beat("low") as b:
            self.play(a.animate(rate_func=linear,run_time=b.duration*.79).set_value(1.5*PI),
                      self.wide(b.duration*.72,"拉回全景，留出波谷和下一段曲线的位置"))
            self.reveal_answer()
        formula=label("y = sin θ",2.25,2.97,33,mint)
        with self.beat("end") as b:
            turn(TAU,b.duration*.46)
            self.reveal_answer()
            self.play(FadeIn(formula),run_time=.85)

        with self.beat("repeat") as b:
            self.remove(curve)
            self.add(full_curve.copy().set_stroke("#396A72"),curve)
            a.set_value(0)
            rule=label("sin(θ + 360°) = sin θ",2.25,2.97,32,mint)
            self.play(*[FadeOut(graph[j]) for j in (9,11,13,15)],FadeIn(second_ticks),run_time=.72)
            turn(1.5*PI,b.duration*.56)
            self.reveal_answer()
            self.play(ReplacementTransform(formula,rule),a.animate.set_value(TAU),rate_func=linear,run_time=b.duration*.19)
            link.clear_updaters()
            self.play(FadeOut(link),run_time=.32)
