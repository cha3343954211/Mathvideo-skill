# MathVideo Skill

用 Manim 制作中文数学教学视频。先从关键的一镜开始，再进入完整制作。[技能入口](skills/manim-video/SKILL.md) · [开发手册](docs/USAGE_GUIDE.md)

从仓库根目录执行。剪纸示例附有普通话配音，可离线运行。公式类示例需要 LaTeX 和 dvisvgm。

~~~shell
python -m pip install -r requirements.txt
python skills/manim-video/scripts/check_env.py
python skills/manim-video/scripts/produce.py skills/manim-video/examples/paper/scene.py:Paper --plan skills/manim-video/examples/paper/plan.json --engine recordings --recordings skills/manim-video/examples/paper/voice --quality h --output out/Paper.mp4 --review --strict
~~~

1080p 成片以 60 fps 渲染，并检查实际逐帧时间戳。默认输出带字幕视频和单独的 SRT。给命令加 --captions separate，可得到干净画面和独立字幕文件。把复审 HTML 与成片放在同一目录打开。[其他制作方式](skills/manim-video/references/rendering.md)

| 示例 | 讲清楚的关系 |
|---|---|
| [剪纸](skills/manim-video/examples/paper/README.md) | 斜边在拼合后成为接缝，面积取决于底和高 |
| [配方](skills/manim-video/examples/complete-square/README.md) | 先看缺角两边，再用新增面积说明为什么补 9 又减 9 |
| [倍角例 5](skills/manim-video/examples/double-angle/README.md) | 按已知量选公式，在原位代入，并用象限定符号 |
| [正弦](skills/manim-video/examples/sine/camera.py) | 转动点的高度投影形成正弦曲线 |
| [投球](skills/manim-video/examples/apex/README.md) | 最高点时竖直速度为零，水平速度仍存在 |
| [三角形平移](skills/manim-video/examples/geometry/scene.py) | 顶点离参考线更远时，三角形的高仍可不变 |
| [勾股定理](demo_project/) | 两种重排留下等面积的空缺 |

主目录是 skills/manim-video，.agents/skills/manim-video 是同步副本。回归测试运行 python -m unittest discover -s tests -v。

原项目采用 [MIT 许可](LICENSE)。[GitHub 仓库](https://github.com/cha3343954211/Mathvideo-skill)
