"""Audit rendered video, audio and optional per-scene voiceover timing."""
import argparse
import ast
import json
import math
from pathlib import Path
import re
import subprocess
import sys

if __package__:
    from .media_probe import check_frame_cadence, duration, probe, stream, video_spec
else:
    from media_probe import check_frame_cadence, duration, probe, stream, video_spec


def freeze_spans(log, seconds):
    """FFmpeg emits start and end on separate lines, sometimes without an end at EOF."""
    start = None
    for event, value in re.findall(r"freeze_(start|duration|end):\s*([0-9.eE+-]+)", log):
        value = float(value)
        if event == "start":
            start = value
        elif start is not None:
            yield start, value if event == "duration" else value - start
            start = None
    if start is not None:
        yield start, max(0, seconds - start)


def check_timeline(filename, video_seconds, audio_seconds):
    path = Path(filename).resolve()
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, list):
        entries = [(entry["audio"], entry["start_time"]) for entry in data]
    else:
        entries = data["voiceovers"]
    if not entries:
        raise ValueError("时间轴中没有语音")
    if path.parent.name == "audio_sync" and path.parent.parent.name == "media":
        base = path.parents[2]
    else:
        base = path.parent
    end = 0.0
    for index, (audio, timestamp) in enumerate(entries, 1):
        start = float(timestamp)
        if not math.isfinite(start) or start < 0:
            raise ValueError(f"第 {index} 段语音起点无效")
        if start < end - 0.02:
            raise ValueError(f"第 {index} 段语音重叠 {end-start:.3f} 秒")
        end = start + duration(probe(base / audio), "audio")
    if end > min(video_seconds, audio_seconds) + 0.08:
        raise ValueError(f"最后一段语音结束于 {end:.3f} 秒，超过成片音视频时长")
    print(f"已核对时间轴中的 {len(entries)} 段语音，未发现重叠")


def script_warnings(project):
    """Check literal dialogue and declared voices only, not the sound of the recording."""
    settings = {"VOICE_NAME": set(), "TTS_ENGINE": set()}
    words = ("摄像机", "摄影机", "推镜", "拉远", "横移", "镜头拉", "镜头推", "镜头移", "镜头旋转", "切镜头")
    for file in project.glob("*.py"):
        try:
            root = ast.parse(file.read_text(encoding="utf-8-sig"))
        except (SyntaxError, UnicodeError, OSError) as error:
            yield f"跳过无法分析的脚本 {file.name}，{error}"
            continue
        for node in ast.walk(root):
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in settings:
                        settings[target.id].add(node.value.value)
            if (isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "voiceover"
                    and node.args and isinstance(node.args[0], ast.Constant)):
                if any(word in str(node.args[0].value) for word in words):
                    yield f"{file.name} 第 {node.lineno} 行台词含运镜术语，请复核"
    for key, values in settings.items():
        if len(values) > 1:
            yield f"同目录脚本有多种 {key} 设置，请复核音色"


def scan(path, has_audio, max_freeze_sec):
    # 细小的公式笔画只影响少量像素，降低噪声容限以免把书写误判为静止。
    filters = f"blackdetect=d=1.2:pic_th=0.99:pix_th=0.08,freezedetect=n=-75dB:d={max_freeze_sec}"
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-xerror", "-i", str(path),
           "-map", "0:V:0", "-vf", filters]
    if has_audio:
        cmd += ["-map", "0:a:0", "-af", "ebur128=peak=true:framelog=verbose"]
    result = subprocess.run([*cmd, "-f", "null", "-"], capture_output=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(f"解码或检测失败\n{result.stderr[-900:]}")
    return result.stderr


def audit_video(video_path, max_freeze_sec=3.0, target_lufs=-14.0, *,
                preview=False, strict=False, timeline=None, require_audio=False, cadence=None):
    path = Path(video_path).resolve()
    errors, warnings = [], []
    try:
        if not (math.isfinite(max_freeze_sec) and max_freeze_sec > 0 and math.isfinite(target_lufs)):
            raise ValueError("冻结阈值必须为正数，响度目标必须为有限数值")
        info = probe(path)
        width, height, fps = video_spec(info)
        seconds = duration(info)
        has_audio = stream(info, "audio") is not None
        print(f"{path.name}  {width}×{height}  {fps:.2f} fps  {seconds:.2f} 秒",
              "有音轨" if has_audio else "无音轨")
        if not preview and (min(width, height) < 1080 or fps < 23.9):
            errors.append("未达到交付基线（短边至少 1080 像素，帧率至少 23.9 fps）。低清检查请使用 --preview")
        if (require_audio or timeline) and not has_audio:
            errors.append("缺少所需音轨")

        if cadence is not None:
            frames = check_frame_cadence(path, info, cadence)
            print(f"帧间隔连续，已按 {cadence:g} fps 核对 {frames} 帧")

        log = scan(path, has_audio, max_freeze_sec)
        for start, end in re.findall(r"black_start:([\d.eE+-]+)\s+black_end:([\d.eE+-]+)", log):
            errors.append(f"黑屏 {float(start):.2f}–{float(end):.2f} 秒")
        for start, length in freeze_spans(log, seconds):
            warnings.append(f"疑似冻结 {start:.2f}–{start+length:.2f} 秒，持续 {length:.2f} 秒，请确认是否为教学停顿")
        if has_audio:
            match = re.search(r"Integrated loudness:\s+I:\s+([-\d.inf]+)\s+LUFS", log)
            peak = re.search(r"True peak:\s+Peak:\s+([-\d.inf]+)\s+dBFS", log)
            if not match or not peak:
                raise ValueError("未取得响度或峰值数据")
            level = float(match[1])
            print(f"集成响度 {level:.1f} LUFS，真实峰值 {peak[1]} dBFS")
            peak_db = float(peak[1])
            if peak_db == -math.inf:
                errors.append("音轨完全静音")
            elif peak_db < -60.0:
                warnings.append(f"音轨几乎静音（真实峰值 {peak_db:.1f} dBFS），请核对混音音量")
            elif not math.isfinite(level) or abs(level - target_lufs) > 2:
                warnings.append(f"响度超出目标 {target_lufs:g} ± 2 LUFS")
        if timeline and has_audio:
            check_timeline(timeline, seconds, duration(info, "audio"))
        elif not timeline:
            print("未提供 --timeline，跳过语音重叠检查")
        project = path.parent.parent if path.parent.name in ("media", "output", "out") else path.parent
        warnings.extend(script_warnings(project))
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as error:
        errors.append(f"检查无法完成，{error}")

    for warning in warnings:
        print("[WARNING]", warning)
    for error in errors:
        print("[ERROR]", error)
    failed = bool(errors or (strict and warnings))
    status = "FAILED" if failed else "WARNING" if warnings else "PASSED"
    print("预览技术检查" if preview else "交付技术检查", status, "（数学内容需另行核对）")
    return not failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--max-freeze", type=float, default=3.0)
    parser.add_argument("--target-lufs", type=float, default=-14.0)
    parser.add_argument("--preview", action="store_true", help="跳过交付分辨率和帧率要求")
    parser.add_argument("--strict", action="store_true", help="警告也返回非零退出码")
    parser.add_argument("--require-audio", action="store_true", help="必须有音轨")
    parser.add_argument("--timeline", type=Path, help="核对本幕对应的语音时间轴 JSON")
    parser.add_argument("--cadence", type=float, help="按指定恒定帧率核对逐帧时间戳")
    args = parser.parse_args()
    return 0 if audit_video(args.video, args.max_freeze, args.target_lufs, preview=args.preview,
                            strict=args.strict, timeline=args.timeline, require_audio=args.require_audio,
                            cadence=args.cadence) else 1


if __name__ == "__main__":
    sys.exit(main())
