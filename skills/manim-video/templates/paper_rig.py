"""Area-preserving shear and dissection on a horizontal base."""
import numpy as np
from manim import RIGHT, UP, Polygon, VGroup, Line


class PaperRig:
    def __init__(self, origin, base, height, offset, unit=1):
        if not np.isfinite([base,height,offset,unit]).all() or min(base,height,unit)<=0 or not 0<offset<base:
            raise ValueError("单刀拼接要求正底、正高、正比例且 0 < 水平偏移 < 底")
        self.origin = np.array(origin,dtype=float)
        self.base, self.height, self.offset, self.unit = base,height,offset,unit
        self.delta = base*unit*RIGHT
        self.a, self.b, self.c, self.d = self.vertices(offset)
        self.foot = self.a + offset*unit*RIGHT

    def vertices(self, offset):
        a = self.origin
        d = a + self.unit*(offset*RIGHT+self.height*UP)
        return a, a+self.delta, d+self.delta, d

    def pieces(self, ink, fixed, moving):
        def paper(points, color):
            return Polygon(*points, fill_color=color,fill_opacity=1,stroke_width=3,stroke_color=ink)
        return (paper([self.foot,self.b,self.c,self.d],fixed),
                paper([self.a,self.foot,self.d],moving))

    def rectangle(self):
        return [self.foot,self.foot+self.delta,self.c,self.d]

    def ruler(self, direction, ink):
        start = self.foot if direction=="vertical" else self.a
        delta = self.d-self.foot if direction=="vertical" else self.delta
        n = self.height if direction=="vertical" else self.base
        if direction not in ("vertical","horizontal") or int(n)!=n:
            raise ValueError("等距刻度需要整数长度和 horizontal 或 vertical")
        normal = RIGHT if direction=="vertical" else UP
        return VGroup(Line(start,start+delta,color=ink,stroke_width=4),
                      *[Line(start+delta*i/n-normal*.1,start+delta*i/n+normal*.1,
                             color=ink,stroke_width=4) for i in range(int(n)+1)])
