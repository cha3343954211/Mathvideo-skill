# 制作与交付命令

按任务只读取需要的部分。以下相对路径以技能目录为起点。独立项目可在自己的目录运行，将脚本、场景和素材改用绝对路径。并行制作使用独立工作目录，避免共用中间产物和 TeX 缓存。先用 python scripts/check_env.py 检查依赖。

## 连续讲解

继承 [ContinuousScene](../templates/continuous_scene.py)，用 PLAN 指向计划，construct 开头调用 super().construct()，按 id 依次写 with self.beat("move")。模板搜索路径由制作命令添加。直接调用 manim 时需自己将 templates 加入 PYTHONPATH。录音替换后重跑制作命令，核对原有 answer_at。

~~~shell
python scripts/produce.py examples/paper/scene.py:Paper --plan examples/paper/plan.json --engine recordings --recordings examples/paper/voice --quality l --output out/Paper.mp4 --strict
~~~

- quality l 用于快速检查构图。运动试片用 m（30 fps），h 导出 1080p、60 fps。
- produce.py 会按目标帧率核对每一帧显示时间，检查间距异常。独立复查运行 python scripts/qa.py out/Paper.mp4 --cadence 60 --strict。此检查针对时间戳。相同内容的静帧、物件速度跳变和镜头是否舒适仍需回放。
- 默认 --captions burned。选择 --captions separate 时不在画面绘制字幕，两种模式都会导出同一条时间线的 SRT。计划中的 caption 和 answer 允许概括口播。需要逐字无障碍字幕时，应另行核对完整台词和时间。
- --review 导出可点击定位的 HTML，与对应 MP4 一起打开。也可对已有成片运行 python scripts/director_review.py out/Paper.mp4 --plan examples/paper/plan.json。新的节拍报告包含 MP4 指纹，复审时会校验。旧报告仍可生成单片复审页，终端会提示指纹尚未绑定。
- strict 将脚本、节拍或成片检查警告视为失败。调试可另取文件名并去掉 --strict。导出成功后才替换已有结果。标准技术检查要求短边至少 1080、帧率至少 23.9 fps。低清预览自动使用预览规格。

在场景中使用 self.mark_evidence("可在该帧看到的关系") 后，节拍报告会记录关键画面的实际渲染时刻，复审页可定位并回放前后片段。数学解释和画面是否成立仍需人工核对。

## 对照一次改动

用 produce.py 分别导出两份 MP4 和节拍报告。希望比较讲法时，尽量保留题目、旁白和画幅，只改待检验的段落。两份计划可有不同的时长。按同一个段落 id 对齐后，在实际回放里检查证据和揭晓顺序。

~~~shell
python scripts/director_review.py out/revised.mp4 --plan examples/double-angle/plan.json --compare out/baseline.mp4 --beat sign
~~~

原讲法换了计划时另传 --compare-plan。对照要求两份报告都已绑定到实际成片。HTML 依赖两份 MP4 的相对路径。回放后可以导出批注 JSON，其中的段落 id、视频指纹和时间能让下一次修改定位到对应画面。

## 选择声音

| 引擎 | 使用条件 |
|---|---|
| recordings | --recordings 下为 id.wav，可使用实例附录或自己的录音 |
| silent | 无音轨，参照字幕阅读时长 |
| local | Windows SAPI 和 pywin32，可设 local_voice |
| edge | 在线配音，会把台词送至服务，可设 edge_voice |
| voxcpm | 本地模型。配置 VOXCPM_MODEL_DIR，可设 VOXCPM_PYTHON 与 VOXCPM_DEVICE |

## 既有分幕与独立场景

用 [场景基类](../templates/base_scene.py) 保留既有 2D 或 3D 工作方式。中文用 make_text，公式用 make_math。[数学组件](../templates/math_rigs.py)可让图形与读数共享参数。排版用 [布局工具](../templates/layout_guard.py) 辅助，再看关键帧和实际画面。[其他动画范式](math_animation_patterns.md) · [常见排错](common_pitfalls.md)

~~~shell
python scripts/render_manager.py --quality l --scenes intro.py:Intro proof.py:Proof --output preview.mp4
python scripts/contact_sheet.py --video preview.mp4 -n 9 -o sheet.png
python scripts/qa.py preview.mp4 --preview
~~~

旧式旁白使用 self.voiceover(text)，渲染管理器传 --voiceover，逐幕核对新时间轴并混音。无声片省略此选项。拼接已有原始分幕用 --action stitch。不要拿单幕的时间轴核对整部视频。
