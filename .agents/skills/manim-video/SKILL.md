---
name: manim-video
description: 用 Manim 创作、修改或排查数学教学视频。适用于自然中文讲解、几何证明、函数和微积分动画、配音字幕同步、分幕渲染、内容复审与视频技术检查。
metadata:
  tags: [manim, math-video, education, visualization, narration]
---

# 数学视频制作

## 从观众会想错的地方开始

先找出观众真正要弄明白的一个问题，以及他们已经会用的一种方法。按[教学设计](references/teaching_design.md)选能在图上验证的现象。比如讲导数，先让球飞过最高点，观众判断速度是否为零，再分别量水平位移和高度差。其他题材不必套用提问开头。

- 新建课程时，用[讲解草稿](templates/script_timeline_template.md)对齐受众、时长、画幅、问题和证据。按创作者的审稿要求推进，沿用已确定的内容与声音选择。调试、复现或修改已有场景时保留用户要求不变的部分。
- [口播试读](references/natural_narration.md)时把自己当成在给一个人讲题。先说具体变化，再给名称。删掉能套在任何题目上的开场白、赞叹和结尾。让读者有机会想出答案，尤其检查字幕有没有抢答。
- 写[分镜](templates/storyboard_template.md)前选一个一直留在画面里的对象。依照[画面衔接](references/visual_storytelling.md)和[动作选择](references/motion_principles.md)，让移动表示数量变化、位置关系或推理。省去没有解释作用的双语标题、弹跳、闪烁、装饰性推拉和清屏。需要比较时再分屏。
- 先按[数学验算](references/math_verification.md)核对假设、单位、符号、至少一组具体数值及边界情况。数学错误先修正，再打磨动画。

## 从数学关系选择画面

新课先按[分镜与视觉设计](references/directing.md)选出需要观众亲眼看见的变化。可在每段加入 direction，写明关注对象、证据、机位。用 --review 逐段回放并检查。面向小屏时，用 CameraLesson.protect_text 标记关键单行数字，再看缩小后的成片。

[剪纸示例](examples/paper/README.md)用[拼接组件](templates/paper_rig.py)演示斜边为什么不参与面积乘法。[分镜计划](examples/paper/plan.json)中有两次预测，第二次只改变水平偏移。与[正弦曲线](examples/sine/camera.py)对比，面积拼接期间保持机位稳定，轨迹追踪时可以随点移动。

## 先做一次听觉和画面试验

选一个最容易误解的瞬间，先做几秒试片。静音时观众能否顺着同一个对象看到证据？单听口播时，是否每句都重新起调或机械停顿？一段里只保留一个需要视线追踪的变化。按[停顿剪辑与关键句对齐](references/phrase_editing.md)试听、调整，再推进全片。保留原始录音，别剪掉本该让观众思考的时间。

[正弦示例](examples/sine/scene.py)和[讲解计划](examples/sine/plan.json)演示了怎样先让观众看到投影，再引入坐标。附带剪好的合成音，可在技能目录执行。使用 [phrase_edit](scripts/phrase_edit.py) 编辑新录音，使用 [review_cuts](scripts/review_cuts.py) 导出重点片段供复听。

~~~shell
python scripts/produce.py examples/sine/scene.py:Sine --plan examples/sine/plan.json --engine recordings --recordings examples/sine/voice --quality h --output out/Sine.mp4
python scripts/review_cuts.py out/Sine.mp4 --plan examples/sine/plan.json
~~~

## 按教学需要选机位

需要从局部看全貌、追踪切点、沿投影线切换观察对象时，使用[连续运镜模板](templates/camera_scene.py)。先读[取景、跟拍与字幕固定](references/camera.md)。镜头从哪儿出发、结束时必须同时看到什么，写进分镜。讲数值或留时间让人预测时保持画面稳定。无需移动就能说明关系的段落继续用固定机位。

[正弦运镜版](examples/sine/camera.py)复用固定版的台词和录音。在技能目录运行下面的命令。镜头记录随节拍报告写入 shots。抽查运动中途的字幕和边缘标签。

~~~shell
python scripts/produce.py examples/sine/camera.py:SineCamera --plan examples/sine/plan.json --engine recordings --recordings examples/sine/voice --quality h --output out/SineCamera.mp4 --strict
~~~

## 选择制作路径

在独立项目目录运行，使用绝对路径定位本技能。下例从技能目录执行，适合单任务。分开并行任务的工作目录，避免共用 TeX 临时文件。用 `python scripts/check_env.py` 确认 Manim、FFmpeg、FFprobe、LaTeX、dvisvgm 和中文字体可用。

### 连续讲解与配音

建议先阅读[投球示例](examples/apex/plan.json)及[场景](examples/apex/scene.py)。下面的命令直接使用随包附带的 13 段离线合成音，不用下载模型。去掉 --strict 时，编辑建议和疑似停顿仅提示复核。

```text
python scripts/produce.py examples/apex/scene.py:Apex --plan examples/apex/plan.json --engine recordings --recordings examples/apex/voice --quality l --output out/apex.mp4 --strict
```

新建独立项目时可复制[三角形场景](examples/geometry/scene.py)和[计划](examples/geometry/plan.json)，在项目目录运行下面的命令，将路径改为实际技能位置。制作命令会自动加入模板搜索路径，独立调用 manim 时需自行把 templates 加入 PYTHONPATH。将 --quality 改为 h 可导出高清片。

```text
python /path/to/manim-video/scripts/produce.py scene.py:Slide --plan plan.json --engine silent --quality l --output out/slide.mp4 --strict
```

1. 复制[讲解计划](templates/narration_plan.json)后按题目改写。每段使用唯一 id。text 用可直接读出的中文，caption 是可在屏幕上读完的短句，intent 说明观众要做什么，action 说明哪项证据发生变化。用 `python scripts/narration_check.py plan.json` 找到口号、运镜词、过长分句和过早揭晓的风险。复核建议时保留真正必要的重复。
2. 继承 [ContinuousScene](templates/continuous_scene.py)，用 `PLAN = Path(__file__).with_name("plan.json")` 绑定脚本，construct 开头调用 `super().construct()`。按计划顺序使用 `with self.beat("move") as cue:`，用 cue.duration 给动作分配时间。若同一段录音先提问再回答，填写 answer 字幕，讲到答案时调用 `self.reveal_answer()`。前后两个节拍不自动清空图形。
3. 按[声音试制](references/voice_direction.md)选择声音和试听方法。按[节奏与留白](references/pacing.md)安排停顿。pause_before、pause_after 为秒，speed 为播放倍率。语速微调不改变思考留白。真实录音更换后重做音轨和渲染。
4. [制作命令](scripts/produce.py)依次检查文案、准备配音、渲染、混音、导出 SRT 与节拍 JSON、抽帧和质检。先用 l 预览，通过内容复核后换 h 导出 1080p60。检查通过后才替换交付文件。SRT 与画面中的字幕相同，交付时无需再次叠加。分步命令见[示例说明](examples/apex/README.md)。

声音选项如下。保持一条主讲音色，默认不加背景音乐。

- silent 按字幕长度安排阅读时间，答案从实际揭晓时刻单独计时，不需要音频。recordings 读取 --recordings 目录中的 id.wav。
- local 使用 Windows SAPI 和 pywin32，可设 local_voice。edge 需要网络且会向在线服务发送台词，可设 edge_voice。不要将需离线的内容交给 edge 或旧版 auto。
- voxcpm 使用本地模型，需要设置 VOXCPM_MODEL_DIR，可设置 VOXCPM_PYTHON 与 VOXCPM_DEVICE。在 voice 中描述说话场合和音色。先听首段，后续沿用它的语音和文字上下文，仍需实听音色和数学读法。

### 既有脚本与独立分幕

- [场景基类](templates/base_scene.py)支持静态、移动相机和三维视图。中文用 make_text，公式用 make_math。分组后再上色，例如 `eq = self.make_math(["x", "+", "y"])` 和 `self.colorize_formula(eq, {"x": self.theme.primary})`。
- [数学组件](templates/math_rigs.py)让图形与读数共用参数。重要状态主动调用 `self.scan_collisions()`，用[布局工具](templates/layout_guard.py)辅助检查。包围盒不能判断数学关系。按需查[动画范式](references/math_animation_patterns.md)、[配色](references/color_and_typography.md)和[排错](references/common_pitfalls.md)。
- 旧式旁白开启 ENABLE_VOICEOVER，选定 TTS_ENGINE 后用 `with self.voiceover(text) as cue:`。运行[渲染管理器](scripts/render_manager.py)时加 --voiceover 表示每幕都必须有新时间轴，逐幕验证混音后拼接。无声片去掉此选项。仅拼接已有原始分幕用 --action stitch。单幕时间轴不能用来核对整部多幕成片。

```text
python scripts/render_manager.py --quality l --scenes intro.py:Intro proof.py:Proof --output preview.mp4
python scripts/contact_sheet.py --video preview.mp4 -n 9 -o sheet.png
python scripts/qa.py preview.mp4 --preview
```

在 CameraLesson 里，重点关系出现时用 `self.protect("高度 −1", minus_one_label)` 标记必须看见的刻度、单位或点。故意移出画面、替换或删除之前用 `self.release("高度 −1")`。优先标注具体数字，整组坐标轴的包围盒可能覆盖很多留白。详见[保护区间](references/camera.md)。

## 交付前

需要检查运镜或字幕落点时，给 produce.py 加 --review，或单独运行[复审工具](scripts/director_review.py)。把生成的 .review.html 与同名 MP4 放在同一目录。按缩略图定位，回放每次提问、运镜和揭晓。镜头停下不足 0.30 秒就揭晓会提示复看，数值可用 --settle 调整。没有标注时不会生成页面。

~~~shell
python scripts/director_review.py out/SineCamera.mp4 --plan examples/sine/plan.json
~~~

字幕位置固定仍可能遮住刻度。对照运动前后，确认负号、单位、角标和横轴文字可读。跟拍时若高度是要比较的量，尽量保持水平基线稳定，优先只跟随横坐标。复审工具按镜头计划抽样，不检查每个像素。修改后使用同一批次的成片和节拍报告重新生成页面。

执行[内容复审](references/anti_ai_review.md)。静音看图、闭眼听声、对照看关键时刻，尤其复查提问与回答之间的留白、坐标变换和公式读法。改过的地方重渲染并复查。不要把自动检查结果写成自然度评分。

[技术检查](scripts/qa.py)默认要求短边至少 1080 像素、平均帧率至少 23.9 fps。其他规格用 --preview 并单独核对。黑屏、损坏、缺少必需音轨和时间轴错误会返回非零状态。疑似冻结、响度偏离 −14 ± 2 LUFS 等提示复核，--strict 会将警告视为失败。交付时附上视频、可编辑文件和未核实项。
