# 连续讲解中的二维运镜

使用 Cairo 渲染。已有固定镜头的 ContinuousScene 可改为继承 CameraLesson。保留 super().construct()、PLAN 和原来的 beat。图形仍用世界坐标。底部字幕由基类自动抵消缩放和位移，字幕背后有与背景同色的遮挡层，重要数字不能放在这里。

从一句话决定取景。例如“看高度”需要保留点到投影之间的水平虚线。“最低点是多少”需要让最低点、负号和刻度同时可见。若正在比较两条曲线，先保留同一缩放比例。需要估计真实速度时，先停稳镜头。

~~~python
from manim import *
from camera_scene import CameraLesson

# 在 construct 内，super().construct() 后
self.pose(LEFT * 2, 8)  # 初始取景，宽度以场景单位计
self.play(self.shot(ORIGIN, 11, 1.6, "把两条等长线段收入同一画面"))
self.play(self.wide(1.8, "回看整个三角形"))
~~~

- pose 直接设置初始位置，放在首帧之前。shot 返回一个动画，缩小宽度是推进，增大宽度是拉远，同宽换中心是平移。wide 回到最初的全景。
- 跟拍时使用数据函数提供中心点。把 shot 放在同一次 play 的数据动画之后。给数据动画单独设 linear，让相机按自己的曲线平滑起停。避免在 play 上统一覆盖 rate_func 或 run_time。
- 例如 `self.play(t.animate(rate_func=linear, run_time=2).set_value(1), self.shot(lambda: line.point_from_proportion(t.get_value()), 9, 2, "追踪切点"))`。若只想轻微跟随，可在固定锚点与运动点之间取加权平均。跟拍随 play 结束，目标仍在移动时要留出前方空间。
- 先用低清试片看连续运动。用 beats.json 的 shots 查看每次镜头的开始时间、指定时长、起止宽度和目的。以渲染后的节拍为准，运镜时长可能按帧舍入。检查起点、中间、终点和刚切换字幕时的画面。若内容掠过字幕或标签被切掉，调构图或回到全景。
- 该模板用于二维平面。空间几何沿用 ThreeDMathScene 的相机与固定图层接口。不要对同一镜头叠加两套相机控制。

## 保护区间

观众需要用到某个数值时，在它进入画面后标记它。保护持续到 release 或场景结束。在切换对象前先结束旧标记，随后对新对象重新标记。

~~~python
self.add(tick)
self.protect("纵轴负刻度", tick)
self.play(self.shot(target, 11, 1.5, "比较两点的高度"))
self.wait(.8)
self.release("纵轴负刻度")
self.play(FadeOut(tick))
~~~

使用 produce.py 渲染。CameraLesson 会在动画更新后检查物件边界与相机画幅、字幕背景的交集。通过 self.wait 复用的静帧按停留区间检查一次。beats.json 的 framing.samples 记录每个物件的检查次数，framing.issues 记录物件、类型和秒数。无采样会给出提示。严格模式遇到提示时停止交付。排查时用新文件名，带上 --review 并去掉 --strict，然后在复审页查看构图区间。修复后重新严格渲染。

边界检查以场景坐标为准，不解析像素、墨迹、透明度或其他图层。不要用它判断文字是否足够大、点是否被其他图形遮住。保护对象在场景中必须继续存在，动画变换产生新对象时请重新绑定。未标记的物件不参与检查。没有警告只能说明所标注的范围通过检查。
