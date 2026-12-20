"""Create short audio/video review copies around questions and reveals."""
import argparse
import json
from pathlib import Path
import subprocess

from narration_check import read_plan
from pacing_check import review
from media_probe import probe, duration, video_spec


def moments(plan, rows):
    for i, (beat, row) in enumerate(zip(plan["beats"], rows)):
        if beat["intent"] == "预测" and i+1 < len(rows):
            yield beat["id"] + "-think", max(0, row["speech_end"]-1.5), rows[i+1]["start"]+1.5
        if "answer" in beat:
            t = row["answer_time"]
            yield beat["id"] + "-answer", max(0, t-1.6), t+1.6


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--plan", required=True)
    args = p.parse_args()
    video = args.video
    plan = read_plan(args.plan)
    report = json.loads(video.with_suffix(".beats.json").read_text(encoding="utf8"))
    review(plan, report)
    rows = report["beats"]
    info = probe(video)
    if abs(duration(info)-rows[-1]["end"]) > 1.5/video_spec(info)[2]:
        p.error("请使用同一版本的成片和节拍报告")
    folder = video.parent / (video.stem + "-review")
    folder.mkdir(exist_ok=True)
    for key, start, end in moments(plan, rows):
        dest = folder / f"{start:07.2f}-{key}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", str(video),
                        "-t", str(end-start), "-vf", "scale=-2:540", "-c:v", "libx264",
                        "-preset", "veryfast", "-c:a", "aac", str(dest)], check=True)
        print(dest)


if __name__ == "__main__":
    main()
