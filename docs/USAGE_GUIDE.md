# MathVideo Skill 详细使用说明与实战开发者手册

连续讲解和配音见第 2 节，独立分幕与组件用法见第 3 至 5 节。

---

## 目录

1. [环境安装与全套配置](#1-环境安装与全套配置)
2. [连续讲解与声音](#2-连续讲解与声音)
3. [核心组件与场景 API 详解](#3-核心组件与场景-api-详解)
   - [3.1 10 大美学主题一键换肤](#31-10-大美学主题一键换肤)
   - [3.2 公式智能多项式着色与渐变演进](#32-公式智能多项式着色与渐变演进)
   - [3.3 纯粹单行自适应字幕与毫秒级语画同步](#33-纯粹单行自适应字幕与毫秒级语画同步)
   - [3.4 电影级动态运镜与 3D HUD 抬头显示屏](#34-电影级动态运镜与-3d-hud-抬头显示屏)
   - [3.5 LayoutGuard 空间碰撞与视口越界防护](#35-layoutguard-空间碰撞与视口越界防护)
   - [3.6 高阶数学直觉装置库 (Intuition Rigs)](#36-高阶数学直觉装置库-intuition-rigs)
4. [生产与效能工具链](#4-生产与效能工具链)
   - [4.1 末帧排版检查 (Fast Inspector)](#41-末帧排版检查-fast-inspector)
   - [4.2 离线交互式 Web 故事板看板 (Storyboard Generator)](#42-离线交互式-web-故事板看板-storyboard-generator)
   - [4.3 批量全自动渲染与无损拼接 (Render Manager)](#43-批量全自动渲染与无损拼接-render-manager)
5. [实战样板全流程教学 (从零到成片)](#5-实战样板全流程教学-从零到成片)
6. [常见疑难排查与避坑指南 (FAQ)](#6-常见疑难排查与避坑指南-faq)

---

## 1. 环境安装与全套配置

### 1.1 依赖总览
- **操作系统**：Windows / macOS / Linux
- **Python 环境**：Python 3.10+
- **核心软件**：
  - `manim` (Manim Community Edition $\ge$ v0.18.0)
  - `FFmpeg 和 FFprobe` (音视频转码与合并必需)
  - `MiKTeX` 或 `TeX Live` (LaTeX 公式渲染必需)
  - 中文字体，例如 Noto Sans CJK SC。在线配音可选用 edge-tts。

### 1.2 极速安装步骤

```bash
# 在当前版本的仓库根目录安装 Python 依赖
python -m pip install -r requirements.txt
```

### 1.3 运行环境诊断脚本
项目内建了全自动自检诊断脚本，运行即可检查缺少哪个组件：
```bash
python skills/manim-video/scripts/check_env.py
```
> 若诊断通过，将显示 `[OK] 全部核心依赖检测通过！`。如果提示缺少 FFmpeg 和 FFprobe 或 LaTeX，请根据提示安装并配置环境变量。

---

## 2. 连续讲解与声音

制作新课时，先用[讲解草稿](../skills/manim-video/templates/script_timeline_template.md)写清谁在看、可能误解什么、哪一个图形变化能帮助判断。创作者要求先审稿时，交付时间轴等待审阅。已有脚本或已选声音可以直接沿用。

以[投球示例](../skills/manim-video/examples/apex/README.md)为例，在仓库根目录运行以下命令。

```bash
python skills/manim-video/scripts/produce.py skills/manim-video/examples/apex/scene.py:Apex --plan skills/manim-video/examples/apex/plan.json --engine recordings --recordings skills/manim-video/examples/apex/voice --quality l --output out/apex.mp4 --strict
```

1. 在 plan.json 中把口播写成自然的中文，把字幕缩短到读得完的长度。用 action 指明应当看见的证据。用 pause_after 留出思考时间。
2. 用 ContinuousScene 保留同一个画面。根据每段录音的实测时长安排动作。问句和答案在同一段时，用 reveal_answer() 控制答案出现的时机。
3. recordings 按 id 读取 WAV。silent 估算字幕阅读时间。其他引擎的设置见[声音说明](../skills/manim-video/references/voice_direction.md)。选择 edge 会发送台词到在线服务。
4. 查看 MP4 与抽帧图，按 SRT 和节拍报告抽查每次揭晓前后的声音与画面。复核数学和口播后，用 --quality h 制作高清版本。详见[技能入口](../skills/manim-video/SKILL.md)。

## 3. 核心组件与场景 API 详解

所有核心组件均可在你的场景脚本中直接继承引用：
```python
from base_scene import BaseMathScene, MovingCameraMathScene, ThreeDMathScene
```

### 3.1 10 大美学主题一键换肤
彻底告别死板的纯黑背景，在场景类中声明 `DEFAULT_THEME` 即可自动适配全套文字、网格、坐标系与公式反色：
- `"3b1b_dark"`：3Blue1Brown 经典深空色 (`#121417`)
- `"claude_light"`：Claude 象牙暖米纸学术风（公式自动转深炭灰，绝无白底白字隐形）
- `"claude_dark"`：优雅深邃现代炭灰
- `"nord"`：北极冰川深蓝极简风
- `"chalkboard"`：经典教室深绿黑板风
- `"solarized_light"`：日光清爽浅色纸张风
- `"cyberpunk_neon"`：赛博高对比极客风
- blueprint 工程蓝图
- ink_wash 水墨纸面
- swiss_modern 现代网格

```python
class MyScene(BaseMathScene):
    DEFAULT_THEME = "claude_light"  # 一键切换为顶级学刊质感
```

### 3.2 公式智能多项式着色与渐变演进
不再需要手动数字符下标调试 `tex[0][1:4]`：
```python
formula = self.make_math([r"e^{i\pi}", "+", "1", "=", "0"])
self.colorize_formula(formula, {
    r"e^{i\pi}": self.theme.primary,
    r"1": self.theme.secondary,
    r"0": self.theme.accent
})

# 平滑无缝变形转换
self.stepwise_tex_transform(old_formula, new_formula, run_time=1.2)
```

### 3.3 纯粹单行自适应字幕与毫秒级语画同步
- **单行规范 (Strict Single-Line)**：底部字幕永远保持纯粹单行，杜绝笨重的双行占用纵向画面；
- **智能自适应字号**：
  - $\le 22$ 字：`20pt` 标准典雅
  - $22 \sim 30$ 字：`17.5pt` 精致小巧
  - $> 30$ 字：`15.5pt` 紧凑内敛
  - 底层配备 `scale_to_fit_width(11.2)`，**从物理上 100% 杜绝文字超出屏幕**。
- **语画同步用法**：
```python
with self.voiceover("当时间行进到圆周率派，动点刚好抵达实轴负一。") as tracker:
    # 动画时长自动与实际语音音频时长完全对齐！
    self.play(dot.animate(run_time=tracker.duration).move_to(target_pos))
```

### 3.4 电影级动态运镜与 3D HUD 抬头显示屏
- **`MovingCameraMathScene`**：
  ```python
  self.camera_zoom_to(target_mobject, scale_factor=0.6, run_time=1.5)  # 平滑特写推镜
  self.camera_pan_to(another_mobject, run_time=1.2)                     # 平移追踪
  self.camera_reset(run_time=1.0)                                       # 镜头拉回避全景
  ```
- **`ThreeDMathScene` (3D 沉浸式曲面)**：
  - `add_fixed_in_frame_mobjects(title, hud_panel)`：将 2D 标题、计分板、参数 HUD 牢牢锁定在屏幕前，不随 3D 摄像机翻转；
  - `start_orbital_flight(speed=0.15)`：摄像机如无人机般环绕 3D 曲面平滑巡航巡检。

### 3.5 LayoutGuard 空间碰撞与视口越界防护
```python
# 1. 扫描当前屏幕是否发生元素重叠
self.scan_collisions()

# 2. 自动边界防护：若目标被动画移出屏幕外，自动将其推回安全边界内
self.keep_in_bounds(formula)

# 3. 智能避让：顺着 DOWN 方向将 formula 推开，直到完全脱离 obstacles
self.avoid_overlap(formula, [axes, circle], direction=DOWN, buff=0.35)
```

### 3.6 高阶数学直觉组件库 (Intuition Rigs)
位于 `skills/manim-video/templates/math_rigs.py`：
- **`DynamicTangentRig`**：动态切线追踪装置（支持斜率直角三角形跟随与数值更新）；
- **`DynamicRiemannRig`**：动态黎曼和柱状分割（支持从矩形到极限曲线平滑过渡）；
- **`LinearTransformRig`**：二维矩阵网格动态剪切/旋转变形，带面积守恒平行四边形；
- **`FourierCirclesRig`**：傅里叶周转圆环串联装置；
- **`OrganicMotion.spring_bounce`**：自然弹簧阻尼速率。

---

## 4. 生产与效能工具链

### 4.1 末帧排版检查 (Fast Inspector)
仅输出最后一帧。若动画以淡出收尾，请从实际视频中抽取关键步骤。
```bash
python skills/manim-video/scripts/fast_inspector.py demo_project/scene_01_intro.py Scene01Intro
```
图片将保存在 `media/images/...` 下，便于秒级核验文字是否出界或重合。

### 4.2 离线交互式 Web 故事板看板 (Storyboard Generator)
一键扫描指定分幕，自动提取所有 Scene 的关键帧缩略图与口播字幕台词，生成一个完全独立的响应式 HTML 看板：
```bash
python skills/manim-video/scripts/storyboard_generator.py \
  demo_project \
  --output storyboard.html
```
双击生成的 `storyboard.html`，即可在任何浏览器中像电影分镜墙一样审阅整部视频的视觉与解说流！

### 4.3 批量全自动渲染与无损拼接 (Render Manager)

以下脚本路径为示意。可运行的三幕命令在第 5 节。每一幕必须有与画质匹配的文件，拼接失败不会替换已有成片。使用旁白时先在 Scene 中设置 ENABLE_VOICEOVER 和 TTS_ENGINE，再给渲染命令添加 --voiceover。普通拼接不会主动读取语音时间轴。查看[当前质检参数与声音配置](../skills/manim-video/SKILL.md)。

告别手动合成多段视频：
```bash
# 低清快速拼接预览 (-ql)
python skills/manim-video/scripts/render_manager.py --action pipeline --quality l \
  --scenes scene_01.py:Scene01 scene_02.py:Scene02 --output preview.mp4

# 高清母带级导出 (-qh, 1080p 60fps)
python skills/manim-video/scripts/render_manager.py --action pipeline --quality h \
  --scenes scene_01.py:Scene01 scene_02.py:Scene02 --output master_final.mp4
```

---

## 5. 实战样板全流程教学 (从零到成片)

以经典的 **毕达哥拉斯勾股定理证明** 为例（完整源码见 `demo_project/`）：

1. **分幕解耦**：
   - `scene_01_intro.py` (Scene01Intro)：标出直角边和斜边，用四个全等三角形围出一个正方形；
   - `scene_02_proof.py` (Scene02Proof)：边长 $(a+b)$ 的大正方形几何重拼对称消去；
   - `scene_03_summary.py` (Scene03Summary)：高光顿悟时刻，$a^2 + b^2 = c^2$ 聚焦。
2. **执行一键高清渲染**：
   ```bash
   cd demo_project
   python ../skills/manim-video/scripts/render_manager.py --action pipeline --quality h \
     --scenes scene_01_intro.py:Scene01Intro scene_02_proof.py:Scene02Proof scene_03_summary.py:Scene03Summary \
     --output demo_pythagoras.mp4
   ```
3. **输出成品**：得到无损拼接的高清最终成片 `demo_pythagoras.mp4`！

---

## 6. 常见疑难排查与避坑指南 (FAQ)

### Q1: 中文字体显示为方块或乱码怎么办？
- **原因**：Manim 默认的英文字体不包含中文字库。
- **解法**：`BaseMathScene` 已经默认注入了 `font="Microsoft YaHei"`（Windows）与通用中文字体后备。如果在 Linux 或 macOS 环境，请确保系统已安装 `Noto Sans CJK SC` 或 `PingFang SC`。

### Q2: 公式编译报错 `LaTeX Error` 或找不到 `dvisvgm`？
- **解法**：
  1. 运行 `python skills/manim-video/scripts/check_env.py` 检查 LaTeX 状态；
  2. 确保已安装 MiKTeX 或 TeX Live，且 `latex` 与 `dvisvgm` 所在路径已添加到系统 `PATH` 环境变量中。

### Q3: 为什么不建议在数学视频中加嘈杂的背景音乐？
- **答**：建议先单听口播。尤其在读符号、单位或比较两个数值时，检查配乐是否盖住了关键字。

### Q4: 怎样给仓库贡献新的数学 Rig 装置？
- 非常欢迎！请在 `skills/manim-video/templates/math_rigs.py` 中编写基于 `VGroup` 与 `always_redraw` 的参数化装置，并在 `projects/` 下提交对应的测试场景，发起 Pull Request 即可。

---

复核时按[内容清单](../skills/manim-video/references/anti_ai_review.md)检查画面与声音。
