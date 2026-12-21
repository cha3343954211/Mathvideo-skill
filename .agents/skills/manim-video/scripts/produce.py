"""Build one continuous lesson and verify the picture, timing, voice and captions."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

from render_manager import QUALITY

SCRIPTS = Path(__file__).resolve().parent


def run(script, *args, env=None):
    cmd = [sys.executable, str(SCRIPTS / script), *map(str, args)]
    subprocess.run(cmd, check=True, env=env)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", help="path/to/scene.py:SceneName")
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--engine", required=True, choices=["silent", "recordings", "local", "voxcpm", "edge"])
    p.add_argument("--recordings", type=Path)
    p.add_argument("--quality", choices=QUALITY, default="l")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--captions", choices=("burned", "separate"), default="burned",
                   help="内嵌字幕或只导出 SRT")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--review", action="store_true", help="额外导出可回放的镜头与字幕复审页")
    a = p.parse_args()
    script, sep, name = a.scene.rpartition(":")
    if not sep or not name.isidentifier() or not Path(script).is_file():
        p.error("请提供现有场景 script.py:ClassName")
    if a.output.suffix.lower() != ".mp4":
        p.error("输出应为 MP4 文件")
    if bool(a.recordings) != (a.engine == "recordings"):
        p.error("--recordings 与 --engine recordings 必须一起使用")
    strict = ["--strict"] if a.strict else []
    run("narration_check.py", a.plan, *strict)
    out = a.output.resolve()
    out.parent.mkdir(exist_ok=True, parents=True)
    sync = Path("media/audio_sync")
    track = Path("media/narration") / name / "track.json"
    flags = []
    audio = []
    if a.engine != "silent":
        source = ["--recordings", a.recordings] if a.recordings else []
        run("prepare_voice.py", a.plan, "--engine", a.engine, "--output", track, *source)
        flags = ["--narration", track]
        audio = ["--timeline", sync / f"{name}_timeline.json", "--require-audio"]
    render_env = dict(os.environ, MATHVIDEO_TIMED="1", MATHVIDEO_CAPTIONS=a.captions)
    from shutil import copyfile
    from tempfile import TemporaryDirectory
    beats = sync / f"{name}_beats.json"
    previous = beats.stat().st_mtime_ns if beats.exists() else None
    with TemporaryDirectory(dir=out.parent) as temp:
        # Publish a matching set only after every check passes.
        video = Path(temp) / out.name
        run("render_manager.py", "--quality", a.quality, "--scenes", a.scene, "--output", video, *flags, env=render_env)
        if not beats.is_file() or beats.stat().st_mtime_ns == previous:
            sys.exit("本次渲染未生成节拍报告，请检查 ContinuousScene.tear_down()")
        run("pacing_check.py", a.plan, beats, "--srt", video.with_suffix(".srt"), "--video", video, *strict)
        copyfile(beats, video.with_suffix(".beats.json"))
        preview = ["--preview"] if a.quality in "lm" else []
        run("contact_sheet.py", "--video", video, "-n", 12, "--cols", 3, "-o", video.with_suffix(".png"))
        run("qa.py", video, "--cadence", QUALITY[a.quality][2], *preview, *audio, *strict)
        extras = []
        if a.review:
            run("director_review.py", video, "--plan", a.plan)
            if video.with_suffix(".review.html").exists():
                extras.append(".review.html")
        for suffix in (".srt", ".beats.json", ".png", *extras, ".mp4"):
            video.with_suffix(suffix).replace(out.with_suffix(suffix))
    print(f"请复核画面、语音和数学推导。成片、字幕和拼图位于 {out.parent}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode or 1)
