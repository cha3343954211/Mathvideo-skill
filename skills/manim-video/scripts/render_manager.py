"""Render every requested scene and concatenate only verified, compatible streams."""
import argparse
import os
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __package__:
    from .media_probe import duration, probe, stream, video_spec
else:
    from media_probe import duration, probe, stream, video_spec

QUALITY = {"l": (854, 480, 15), "m": (1280, 720, 30),
           "h": (1920, 1080, 60), "k": (3840, 2160, 60)}


def scene_arg(value):
    script, sep, name = value.rpartition(":")
    if not sep or not script.lower().endswith(".py") or not name.isidentifier():
        raise argparse.ArgumentTypeError(f"请使用 script.py:SceneName，收到 {value}")
    return Path(script), name


def scene_output(script, name, quality):
    _, height, fps = QUALITY[quality]
    return Path("media/videos") / script.stem / f"{height}p{fps}" / f"{name}.mp4"


def render_scene(script_path, scene_name, quality="l", preview=False):
    cmd = [sys.executable, "-m", "manim", "render", f"-q{quality}"]
    # 缓存命中的动画按原始时长快进，未命中的按帧取整。混用会累积口播偏移。
    if os.environ.get("MATHVIDEO_TRACK") or os.environ.get("MATHVIDEO_TIMED") == "1":
        cmd.append("--disable_caching")
    if preview:
        cmd.append("-p")
    return subprocess.run([*cmd, str(script_path), scene_name]).returncode == 0


def signature(info):
    video, audio = stream(info, "video"), stream(info, "audio")
    return (tuple(video[k] for k in ("codec_name", "pix_fmt", "width", "height", "time_base")),
            tuple(audio[k] for k in ("codec_name", "sample_rate", "channels")) if audio else None)


def verify_clip(path, quality=None):
    data = probe(path)
    width, height, fps = video_spec(data)
    duration(data)
    if quality:
        w, h, target = QUALITY[quality]
        if (w, h) != (width, height) or abs(fps - target) > 0.1:
            raise ValueError(f"{path} 实际为 {width}×{height} {fps:.2f} fps，预期 {w}×{h} {target} fps")
    return data


def stitch_videos(video_list, output_file, quality=None):
    paths = [Path(v).resolve() for v in video_list]
    output = Path(output_file).resolve()
    if not paths or output in paths:
        raise ValueError("缺少分幕或输出文件与输入文件相同")
    clips = [verify_clip(p, quality) for p in paths]
    for path, data in zip(paths, clips):
        if (signature(data) != signature(clips[0])
                or abs(video_spec(data)[2] - video_spec(clips[0])[2]) > 0.1):
            raise ValueError(f"视频或音轨规格不一致，无法直接拼接：{path}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        listing = Path(temp) / "inputs.txt"
        lines = []
        for path in paths:
            escaped = path.as_posix().replace("'", "'\\''")
            lines.append(f"file '{escaped}'\n")
        listing.write_text("".join(lines), encoding="utf-8")
        staged = Path(temp) / "joined.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-f", "concat", "-safe", "0",
                        "-i", str(listing), "-c", "copy", "-movflags", "+faststart", str(staged)],
                       check=True)
        result = verify_clip(staged, quality)
        expected = sum(duration(clip) for clip in clips)
        if abs(duration(result) - expected) > max(0.1, 0.04 * len(clips)):
            raise ValueError("拼接后的时长与分幕总时长不符")
        staged.replace(output)
    print(f"已拼接 {len(paths)} 幕，时长 {duration(result):.2f} 秒，输出 {output}")
    return True


def mix_voiceover(path, name):
    """Mix the current scene's timeline in the same working directory as Manim."""
    templates = str(Path(__file__).resolve().parents[1] / "templates")
    if templates not in sys.path:
        sys.path.insert(0, templates)
    from audio_engine import AudioEngine
    if __package__:
        from .qa import check_timeline
    else:
        from qa import check_timeline
    timeline = Path("media/audio_sync") / f"{name}_timeline.json"
    tracks = json.loads(timeline.read_text(encoding="utf-8"))["voiceovers"]
    seconds = duration(probe(path))
    check_timeline(timeline, seconds, seconds)
    output = path.with_name(path.stem + "_voiced.mp4")
    if not AudioEngine.mix_scene_audio(path, tracks, output):
        raise ValueError(f"混音失败：{path}")
    mixed = probe(output)
    check_timeline(timeline, duration(mixed), duration(mixed, "audio"))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=["render", "stitch", "pipeline"], default="pipeline")
    parser.add_argument("--quality", choices=QUALITY, default="l")
    parser.add_argument("--scenes", nargs="+", required=True, type=scene_arg)
    parser.add_argument("--output", default="final_math_video.mp4")
    parser.add_argument("--voiceover", action="store_true", help="每幕渲染后严格核对并混入本幕语音")
    parser.add_argument("--narration", type=Path, help="连续场景的 track.json，自动启用 --voiceover")
    args = parser.parse_args()
    templates = str(Path(__file__).resolve().parents[1] / "templates")
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, [templates, os.environ.get("PYTHONPATH")]))
    os.environ.pop("MATHVIDEO_TRACK", None)
    if args.narration:
        if len(args.scenes) != 1 or not args.narration.is_file():
            parser.error("--narration 需要一个场景和一个已生成的 track.json")
        os.environ["MATHVIDEO_TRACK"] = str(args.narration.resolve())
        args.voiceover = True
    if args.voiceover:
        os.environ["MATHVIDEO_TIMED"] = "1"
    if args.voiceover and args.action == "stitch":
        parser.error("--voiceover 需要当次渲染的时间轴，请用 render 或 pipeline")
    paths = [scene_output(script, name, args.quality) for script, name in args.scenes]
    try:
        sources = {}
        clips = []
        for (script, name), path in zip(args.scenes, paths):
            if sources.setdefault(path, script.resolve()) != script.resolve():
                raise ValueError(f"不同脚本将写入同一分幕：{path}")
            if args.action != "stitch":
                if not script.is_file():
                    raise ValueError(f"找不到脚本：{script}")
                timeline = Path("media/audio_sync") / f"{name}_timeline.json"
                previous = timeline.stat().st_mtime_ns if args.voiceover and timeline.exists() else None
                before = path.stat().st_mtime_ns if path.exists() else None
                if not render_scene(script, name, args.quality):
                    return 1
                if not path.exists() or path.stat().st_mtime_ns == before:
                    raise ValueError(f"未生成新分幕：{path}")
                verify_clip(path, args.quality)
                if args.voiceover:
                    if not timeline.exists() or timeline.stat().st_mtime_ns == previous:
                        raise ValueError(f"未生成本幕语音时间轴，请确认 ENABLE_VOICEOVER 和 voiceover()：{name}")
                    path = mix_voiceover(path, name)
            clips.append(path)
        if args.action != "render" and not stitch_videos(clips, args.output, args.quality):
            return 1
    except (OSError, TypeError, ValueError, KeyError, ZeroDivisionError, subprocess.CalledProcessError) as error:
        print(f"渲染或拼接失败：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
