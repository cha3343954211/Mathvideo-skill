"""Shared stream metadata for rendering, timeline checks and final QA."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess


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


def video_spec(info):
    video = stream(info, "video")
    if not video:
        raise ValueError("缺少视频流")
    rate = Fraction(video.get("avg_frame_rate", "0"))
    if rate <= 0:
        raise ValueError("视频帧率无效")
    return video["width"], video["height"], float(rate)
