"""Opt-in moving camera for timed, flat lessons (Manim Cairo)."""
import numpy as np
from manim import config, MovingCameraScene, UpdateFromAlphaFunc, linear
from continuous_scene import ContinuousScene


def ease(t):
    return t*t*t*(10 + t*(-15 + 6*t))


def bounds(obj):
    return (obj.get_left()[0], obj.get_bottom()[1], obj.get_right()[0], obj.get_top()[1])


def visibility(box, frame, caption=None):
    x, y, u, v = box
    left, bottom, right, top = frame
    if not np.isfinite(box).all():
        raise ValueError("受保护对象坐标无效")
    if x < left-1e-6 or u > right+1e-6 or y < bottom-1e-6 or v > top+1e-6:
        yield "出画"
    if caption is not None:
        a,b,c,d = caption
        if max(x,a) < min(u,c) and max(y,b) < min(v,d):
            yield "字幕遮挡"


class CameraLesson(ContinuousScene, MovingCameraScene):
    def construct(self):
        super().construct()
        self.camera_frame = self.camera.frame
        self.home = self.camera_frame.get_center().copy()
        self.full_width = self.camera_frame.width
        self.shots = []
        self._protected = {}
        self._active = {}
        self.framing = {"samples": {}, "issues": []}
        self._updates = 0
        self._text_limits = {}
        self.framing["mobile"] = {}

    def protect(self, name, obj):
        if not name.strip() or name in self._protected:
            raise ValueError("请使用唯一的对象名")
        self._protected[name] = obj
        self.framing["samples"].setdefault(name, 0)

    def protect_text(self, name, label, min_px=11, screen_width=360):
        """Check the ink height of a single line before adding a background."""
        if not 0 < min_px < screen_width or not np.isfinite(screen_width):
            raise ValueError("预览宽度和目标字高无效")
        self.protect(name, label)
        self._text_limits[name] = (min_px, screen_width)

    def release(self, name):
        self._text_limits.pop(name, None)
        del self._protected[name]
        self._active = {k:v for k,v in self._active.items() if k[0] != name}

    def update_to_time(self, t):
        super().update_to_time(t)
        self._updates += 1
        self._inspect_frame(float(self.renderer.time), 1/config.frame_rate)

    def wait(self, *args, **kwargs):
        # Cairo can repeat one still image without calling update_to_time.
        before, updates = float(self.renderer.time), self._updates
        result = super().wait(*args, **kwargs)
        elapsed = float(self.renderer.time) - before
        if updates == self._updates and elapsed > 0:
            self._inspect_frame(before, elapsed)
        return result

    def _inspect_frame(self, now, span):
        if not self._protected:
            return
        frame = bounds(self.camera_frame)
        caption = bounds(self.caption_mobject) if self.caption_mobject is not None else None
        current = {}
        for name, obj in self._protected.items():
            self.framing["samples"][name] += 1
            box = bounds(obj)
            risks = list(visibility(box, frame, caption))
            if name in self._text_limits:
                limit, width = self._text_limits[name]
                height = float((box[3]-box[1])*width/self.camera_frame.width)
                mobile = self.framing["mobile"]
                if name not in mobile or height < mobile[name]["height_px"]:
                    mobile[name] = dict(height_px=height, width_px=width, time=now)
                if height < limit:
                    risks.append(f"在 {width}px 宽画面低于目标字高 {limit}px")
            for kind in risks:
                key = (name, kind)
                row = self._active.get(key)
                if row is None or now > row["end"] + 1.5/config.frame_rate:
                    row = dict(name=name, kind=kind, start=now)
                    self.framing["issues"].append(row)
                row["end"] = now + span
                current[key] = row
        self._active = current

    def show_caption(self, text):
        super().show_caption(text)
        obj = self.caption_mobject
        if obj is None:
            return
        obj.add_background_rectangle(color=self.camera.background_color, opacity=.96, buff=.1)
        obj.set_z_index(100)
        width = obj.width
        offset = obj.get_center() - self.home

        def pin(label):
            scale = self.camera_frame.width / self.full_width
            label.width = width * scale
            label.move_to(self.camera_frame.get_center() + offset * scale)
        obj.add_updater(pin, call_updater=True)

    def pose(self, center, width):
        center = np.asarray(center, dtype=float)
        if center.shape != (3,) or not np.isfinite(center).all() or not 0 < width <= self.full_width*3:
            raise ValueError("无效镜头位置或画幅")
        self.camera_frame.width = width
        self.camera_frame.move_to(center)

    def shot(self, center, width, seconds, reason):
        """Pass a point or a zero-argument function of the animated data. Play last."""
        if seconds <= 0 or not reason.strip():
            raise ValueError("请填写正时长及镜头要展示的关系")
        origin = self.camera_frame.get_center().copy()
        initial = self.camera_frame.width
        self.shots.append(dict(start=self.renderer.time, duration=seconds, reason=reason,
                               width_from=initial, width_to=width))
        def move(frame, alpha):
            t = ease(alpha)
            target = center() if callable(center) else center
            self.pose((1-t)*origin + t*np.asarray(target), initial*(1-t)+width*t)
        return UpdateFromAlphaFunc(self.camera_frame, move, run_time=seconds, rate_func=linear)

    def wide(self, seconds, reason):
        return self.shot(self.home, self.full_width, seconds, reason)
