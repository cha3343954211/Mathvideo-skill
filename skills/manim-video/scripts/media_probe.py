"""Shared stream metadata for rendering, timeline checks and final QA."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def probe(path):
    path = Path(path)
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"文件不存在或为空：{path}")
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path.resolve())]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"ffprobe 失败：{path}")
    return json.loads(result.stdout)


def stream(info, kind):
    return next((s for s in info["streams"] if s["codec_type"] == kind
                 and not s.get("disposition", {}).get("attached_pic")), None)


def duration(info, kind="video"):
    import math
    track = stream(info, kind)
    if not track:
        raise ValueError(f"缺少 {kind} 流")
    seconds = float(track.get("duration") or info["format"].get("duration") or 0)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError(f"{kind} 时长无效")
    return seconds


def check_frame_cadence(path, info, target_fps):
    """Check decoded frame timestamps against the requested constant frame rate."""
    time_base = Fraction(stream(info, "video")["time_base"])
    fps = Fraction(str(target_fps))
    if min(time_base, fps) <= 0:
        raise ValueError("帧率或时间基准无效")
    step = 1 / (time_base * fps)
    if step < 2:
        raise ValueError("视频时间基准精度不足，无法核对帧间隔")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "V:0",
         "-show_entries", "frame=best_effort_timestamp", "-of", "json", str(path)],
        capture_output=True, encoding="utf-8", errors="replace",
    )
    if result.returncode or result.stderr.strip():
        raise ValueError(f"读取逐帧时间戳失败，{result.stderr.strip()[-900:]}")
    frames = json.loads(result.stdout).get("frames", [])
    if len(frames) < 2 or any("best_effort_timestamp" not in frame for frame in frames):
        raise ValueError("缺少逐帧时间戳")
    timestamps = [int(frame["best_effort_timestamp"]) for frame in frames]
    # Allow rounding in the container time base, plus small muxing deviations.
    tolerance = max(1, float(step) * .05)
    step = float(step)
    for i, (a, b) in enumerate(zip(timestamps, timestamps[1:]), 1):
        if b <= a or abs(b-a-step) > tolerance:
            time = float((a-timestamps[0]) * time_base)
            gap = float((b-a) * time_base) * 1000
            raise ValueError(f"{time:.3f} 秒附近帧间隔 {gap:.2f} ms，预期 {1000/float(fps):.2f} ms")
    return len(timestamps)


def video_spec(info):
    video = stream(info, "video")
    if not video:
        raise ValueError("缺少视频流")
    rate = Fraction(video.get("avg_frame_rate", "0"))
    if rate <= 0:
        raise ValueError("视频帧率无效")
    return video["width"], video["height"], float(rate)
