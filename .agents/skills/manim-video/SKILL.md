---
name: manim-video
description: 用 Manim 把数学知识讲清楚。适用于几何、函数、证明和公式推导的图像呈现，以及中文教学动画、对齐配音和成片复审。
metadata:
  tags: [manim, math-video, education, visualization, narration]
---

# 数学视频制作

根据观众已经会做的事，选一个能看见的数学关系。先核对假设、单位、符号和关键数值，再决定画面。图上的比较、测量或变换应当能支持口播的结论。[验算方法](references/math_verification.md)

## 先用画面给出证据

确定学生看完能解释哪一个关系。先画输入、保留的参照、发生变化的量和结果，再让旁白指出理由。比较时先固定其余条件。公式步骤要能回指图中同一段长度、面积或方向。先验一帧或一段无声试镜，判断画面里是否有观众能指认的证据。[知识图像设计](references/visual-explanation.md) · [配方缺角示例](examples/complete-square/README.md)

## 先做最关键的一镜

- 为新片选出观众看懂关系的那一刻。先做粗画面或数秒试镜，用目标屏幕大小看。整个试镜里应能追踪同一个量或对象。小改动直接预览受影响的段落。[分镜草稿](templates/storyboard_template.md)
- 按题材选构图和视觉锚点。数值贴着对应的边、点或刻度。让辅助线在需要的时候出现，让已用完的信息退出。比较、读式和拼合时优先稳住机位。需要换观察范围时保留参照物，并重标改变的刻度。[画面、配色和运镜](references/directing.md)
- 给关键动作独立定时，回放检查运动起停。用可听清的词或可看见的状态来对齐揭晓，让口播适应动作。预测只在观众有足够线索时使用。试听一整段推理，确认数字、停顿和呼吸。[口播与配音](references/voice_direction.md) · [剪辑与对齐](references/phrase_editing.md)

公式推导演示默认用同一块演算区。主公式和本步条件放在同一阅读区域，等号固定，每次替换当前用到的一项。已经算出的结果按需出现。解题先让手头的已知量决定第一步，角度范围等条件在真正用到时指出。章节页眉只在需要交代新题时出现，并排卡片留给真正需要同时比较的结论。先回放一段短试镜，确认能看出哪一项变了、为何能变。[公式推导演示](references/directing.md) · [倍角例 5](examples/double-angle/README.md)

## 制作

- 从[讲解计划](templates/narration_plan.json)开始。text 是可念出的台词，caption 是简短的观看提示，action 是应看见的变化。需要分段揭晓时填 answer，在证据出现时调用 reveal_answer()。使用合适的例子搭场景。[剪纸与测量](examples/paper/README.md) · [正弦与投影](examples/sine/camera.py) · [投球与变化率](examples/apex/README.md)
- 按[制作命令](references/rendering.md)准备配音、预览和导出。已有录音优先沿用。需要后期加字幕或希望画面留白时用 --captions separate，另交 SRT。无旁白的作品默认保留必要的阅读提示。
- 需要运镜、出画或小屏字高检查时用 CameraLesson。只有要用到的数字、单位和点才标记保护区间。[相机与保护区间](references/camera.md)

## 交付复审

把画面缩到目标屏幕大小，查看转场中途、答案出现前后和最密集的一帧。关闭声音检查对象是否跟得上，单听口播检查单位和停顿，再一起回放确认声画指向同一个量。排查遮挡、提前揭晓和图内文字重复后，用严格模式导出。技术检查覆盖文件、音轨、时序和已标记物件。成片仍需要按实际画面和声音复核。[复审步骤](references/anti_ai_review.md)
