# MathVideo Skill

用 Manim 制作中文数学讲解视频。先看[创作流程](skills/manim-video/SKILL.md)或[开发手册](docs/USAGE_GUIDE.md)。技能主目录为 `skills/manim-video`，项目内的 `.agents/skills/manim-video` 是同步副本。

## V5 分镜检查、几何剪拼与小屏预览

[剪纸短片](skills/manim-video/examples/paper/README.md)中，颜色跟着纸片移动。重新拼成长方形，斜边就变成了接缝。讲解计划记录每段的观察对象、证据和机位，工具核对登记的镜头动作与计划是否相符。详见[视觉设计说明](skills/manim-video/references/directing.md)。

~~~shell
python skills/manim-video/scripts/produce.py skills/manim-video/examples/paper/scene.py:Paper --plan skills/manim-video/examples/paper/plan.json --engine recordings --recordings skills/manim-video/examples/paper/voice --quality h --output out/Paper.mp4 --review
~~~

## V4.2 关键物件检查

在 CameraLesson 中用 protect 和 release 指定关键物件必须可见的时段。渲染时检查出画与字幕遮挡，并把风险区间加入复审页。[用法和限制](skills/manim-video/references/camera.md)包含静态停顿检查。正弦示例标注了两个点、三个刻度和高度轴标题。

## V4.1 镜头与字幕复审

给下方制作命令追加 `--review` 可导出离线复审页。保留页面和同名 MP4，在浏览器打开 HTML，点击缩略图可定位。也可单独运行以下命令。

~~~shell
python skills/manim-video/scripts/director_review.py out/SineCamera.mp4 --plan skills/manim-video/examples/sine/plan.json
~~~

## V4 连续讲解运镜

[正弦运镜场景](skills/manim-video/examples/sine/camera.py)使用 [CameraLesson](skills/manim-video/templates/camera_scene.py)，支持平移、推拉、跟随数据和恢复全景。与固定机位示例共用讲稿和配音。[构图与字幕说明](skills/manim-video/references/camera.md)列出取景方法和复核要点。

~~~shell
python skills/manim-video/scripts/produce.py skills/manim-video/examples/sine/camera.py:SineCamera --plan skills/manim-video/examples/sine/plan.json --engine recordings --recordings skills/manim-video/examples/sine/voice --quality h --output out/SineCamera.mp4 --strict
~~~

## V3 口播剪辑和关键时刻复审

[正弦函数示例](skills/manim-video/examples/sine/scene.py)附有九段已剪辑的合成旁白和五处答案时间标记。使用[剪辑说明](skills/manim-video/references/phrase_editing.md)中的命令，分别试听句首、句中和预测后的停顿。下列命令从仓库根目录运行。

~~~shell
python skills/manim-video/scripts/produce.py skills/manim-video/examples/sine/scene.py:Sine --plan skills/manim-video/examples/sine/plan.json --engine recordings --recordings skills/manim-video/examples/sine/voice --quality h --output out/Sine.mp4 --strict
python skills/manim-video/scripts/review_cuts.py out/Sine.mp4 --plan skills/manim-video/examples/sine/plan.json
~~~

## 从一个误解开始

球飞到最高点，速度是零吗？先把球每隔半秒的位置留下来。观众看见球在水平方向依然走了六米，再沿着同一条曲线去量高度。把一秒缩短到零点二秒，最后再写出极限。

[讲解计划](skills/manim-video/examples/apex/plan.json)分开写口播、字幕和画面动作。[场景](skills/manim-video/examples/apex/scene.py)按实测配音长度播放，在证据出现时切换答案字幕。另有[三角形平移示例](skills/manim-video/examples/geometry/scene.py)，用原位轮廓和两条高说明面积为什么没变。

## 运行示例

使用本版本的仓库目录。先安装 Python 3.10+、FFmpeg、FFprobe 和中文字体。投球示例还要安装 LaTeX 与 dvisvgm。下列两条制作命令均可在依赖装好后离线运行。

~~~shell
python -m pip install -r requirements.txt
python skills/manim-video/scripts/check_env.py
python skills/manim-video/scripts/produce.py skills/manim-video/examples/apex/scene.py:Apex --plan skills/manim-video/examples/apex/plan.json --engine recordings --recordings skills/manim-video/examples/apex/voice --quality h --output out/Apex.mp4 --strict
python skills/manim-video/scripts/produce.py skills/manim-video/examples/geometry/scene.py:Slide --plan skills/manim-video/examples/geometry/plan.json --engine silent --quality h --output out/Slide.mp4 --strict
~~~

投球示例附带 13 段用 VoxCPM2 合成的普通话 WAV。改台词时换掉对应录音，或按[声音说明](skills/manim-video/references/voice_direction.md)重新生成。选择 edge 或旧版 auto 可能把台词交给在线语音服务。

## 做自己的课

- 先写下观众容易想错的地方，选一个能在画面上验证的例子。可以从[时间轴草稿](skills/manim-video/templates/script_timeline_template.md)和[分镜](skills/manim-video/templates/storyboard_template.md)开始。按创作者要求安排审稿。
- 复制 geometry 下面的 scene.py 和 plan.json 到项目目录。改写计划和动画，把上方第二条制作命令中的场景路径、类名、计划路径和输出路径换成自己的。多个任务并行时使用独立工作目录。
- 用 `--quality l` 预览，用 `--quality h` 导出 1080p60。MP4 已内嵌可见字幕，另存 SRT、节拍 JSON 和抽帧图。严格模式遇到建议或警告时也会失败。需要看带警告的试片时，去掉 `--strict` 并另取文件名。
- 依照[内容复审](skills/manim-video/references/anti_ai_review.md)分别检查画面、声音和推导。自动检查无法判断观众有没有听懂。

例如可以这样发起任务。

> 给学过三角形面积公式的初中生做一段无声短片。把三角形往右上方挪一格，顶点变高了，面积也会变大吗？先留时间让学生猜。保留原位置，画出两条高，再代入公式。

## 分幕示例与回归测试

[勾股定理](demo_project/)使用三幕拼接。[开发手册](docs/USAGE_GUIDE.md)还介绍主题、公式着色、镜头、布局、数学组件与分幕渲染。以下最后两条命令使用 Windows 本地 SAPI 示例，可通过 MATHVIDEO_TTS 和 MATHVIDEO_VOICE 调整引擎及音色。

~~~shell
python -m unittest discover -s tests -v
python skills/manim-video/scripts/qa.py demo_project/demo_pythagoras.mp4 --strict
python skills/manim-video/scripts/render_manager.py --voiceover --quality m --scenes projects/demo_audio_sync/scene_01_voiceover_demo.py:AudioSyncScene --output narrated.mp4
python skills/manim-video/scripts/qa.py narrated.mp4 --preview --timeline media/audio_sync/AudioSyncScene_timeline.json
~~~

原项目 [cha3343954211/Mathvideo-skill](https://github.com/cha3343954211/Mathvideo-skill) 采用 [MIT License](LICENSE)。
