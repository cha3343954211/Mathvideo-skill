# 球飞到最高点，速度是零吗？

本例用同一条抛物线回答两个问题。「球还在往右走吗？」看等时照片的间距。「球还在上升吗？」看两侧的高度差和时间差。

## 复现

在技能目录中运行。voice 中是为本例用 VoxCPM2 本地生成的 13 段普通话合成音。默认示例使用这些音频，不需要模型、在线服务或私人声音样本。球的大小与自转仅供识别，轨迹以球心为准。横向位置与时间成正比，局部重标横纵轴后要按标注单位读斜率。

```text
python scripts/produce.py examples/apex/scene.py:Apex --plan examples/apex/plan.json --engine recordings --recordings examples/apex/voice --quality h --output out/apex.mp4 --strict
```

如果更换了题目或口播，请同时更换录音。准备自己的 WAV 时按 id 命名。也可以把 --engine recordings 和 --recordings 路径一同换成 --engine voxcpm、--engine local 或 --engine silent。VoxCPM 使用本地模型目录、安装有 voxcpm 和 soundfile 的解释器及其支持的设备。通过 VOXCPM_MODEL_DIR、VOXCPM_PYTHON 和 VOXCPM_DEVICE 传入，未指定设备时使用 cpu。

## 分步调试

```text
python scripts/narration_check.py examples/apex/plan.json
python scripts/prepare_voice.py examples/apex/plan.json --engine recordings --recordings examples/apex/voice
python scripts/render_manager.py --quality l --narration media/narration/track.json --scenes examples/apex/scene.py:Apex --output preview.mp4
python scripts/pacing_check.py examples/apex/plan.json media/audio_sync/Apex_beats.json --video preview.mp4 --srt preview.srt
python scripts/qa.py preview.mp4 --preview --timeline media/audio_sync/Apex_timeline.json
```

计划内容改变会使旧音轨清单失效。重新执行 prepare_voice，未改变的音频可以复用。提问与答案的实际落点由场景里的 reveal_answer 决定。改录音后，在节拍报告中找出 answer_time，并检查它前后各半秒的字幕和画面。
