"""Measure the actual cue timings and export reviewable subtitles and still-frame times."""
import argparse
import json
import math
from pathlib import Path
import sys

if __package__:
    from .prepare_voice import digest
    from .narration_check import read_plan
else:
    from prepare_voice import digest
    from narration_check import read_plan


def timestamp(seconds):
    whole, ms = divmod(round(1000 * seconds), 1000)
    h, rest = divmod(whole, 3600)
    m, s = divmod(rest, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def review(plan, report):
    rows = report["beats"]
    if report["plan"] != digest(plan) or len(rows) != len(plan["beats"]):
        raise ValueError("报告与当前计划不一致")
    last = 0
    warnings, subtitles = [], []
    for index, (beat, row) in enumerate(zip(plan["beats"], rows), 1):
        key = beat["id"]
        start, spoke, motion, end = (row[k] for k in ("start", "speech_end", "motion_end", "end"))
        if (key != row["id"] or row["caption"] != beat["caption"]
                or not all(math.isfinite(v) for v in (start, spoke, motion, end))
                or not (last <= start < spoke <= end + 0.08 and start <= motion <= end)):
            raise ValueError(f"{key} 时间重叠、顺序或字幕不符")
        if "direction" in beat:
            d = beat["direction"]
            moving = any(min(end, s["start"]+s["duration"])-max(start, s["start"]) > .001
                         for s in report.get("shots", []))
            if moving != (d["camera"] == "move"):
                warnings.append(f"{key} 镜头记录与计划 {d['camera']} 不符，请核对 {d['focus']}")
        evidence = row.get("evidence", [])
        if not isinstance(evidence, list):
            raise ValueError(f"{key} 证据标记应为列表")
        mark_time = start
        for mark in evidence:
            if not isinstance(mark, dict) or not isinstance(mark.get("label"), str) or not mark["label"].strip():
                raise ValueError(f"{key} 证据需要说明画面能看到什么")
            t = mark.get("time")
            if type(t) not in (int, float) or not mark_time <= t <= motion:
                raise ValueError(f"{key} 证据时间不在动作范围内或顺序错误")
            mark_time = t
        pause = end - spoke
        if motion > spoke + 0.45:
            warnings.append(f"{key} 动作比口播长 {motion-spoke:.2f} 秒，检查台词与落点")
        switch = row.get("answer_time")
        if "answer" in beat:
            if switch is None or not start < switch < end:
                raise ValueError(f"{key} 答案出现时间无效")
            if report.get("voiced") and "answer_at" in beat and abs(switch-start-beat["answer_at"]) > .11:
                raise ValueError(f"{key} 揭晓与台词标记不符")
            captions = [(start, switch, beat["caption"]), (switch, end, beat["answer"])]
        else:
            captions = [(start, end, beat["caption"])]
        for a, b, caption in captions:
            if b <= a:
                raise ValueError(f"{key} 字幕时长无效")
            if len(caption) / (b - a) > 7:
                warnings.append(f"{key} 阅读速度超过每秒 7 字，试着缩短字幕")
            subtitles.append(f"{len(subtitles)+1}\n{timestamp(a)} --> {timestamp(b)}\n{caption}\n")
        next_start = rows[index]["start"] if index < len(rows) else end
        if beat["intent"] == "预测" and next_start - max(spoke, motion) < 0.7:
            warnings.append(f"{key} 问题结束后留白较短，确认答案是否出现过早")
        print(f"{start:6.2f}–{end:6.2f}  {key:12}  讲解 {spoke-start:4.2f}  余量 {pause:4.2f}  {beat['action']}")
        last = end
    framing = report.get("framing", {})
    for name, samples in framing.get("samples", {}).items():
        if not samples:
            warnings.append(f"{name} 没有渲染采样，请核对保护区间")
    for item in framing.get("issues", []):
        warnings.append(f"{item['start']:.2f}–{item['end']:.2f} 秒 {item['name']} 疑似{item['kind']}")
    return warnings, "\n".join(subtitles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("beats", type=Path)
    parser.add_argument("--srt", type=Path)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.beats.read_text(encoding="utf-8-sig"))
        print("实测配音" if data["voiced"] else "无声阅读时长估计")
        notes, srt = review(read_plan(args.plan), data)
        if args.video:
            from media_probe import probe, duration, video_spec
            info = probe(args.video)
            drift = abs(duration(info) - data["beats"][-1]["end"])
            if drift > 1.5 / video_spec(info)[2]:
                raise ValueError(f"节拍与视频末尾偏差 {drift:.3f} 秒，请隔离缓存后重渲染")
        if args.srt:
            args.srt.write_text(srt, encoding="utf-8")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        sys.exit(f"节奏检查失败，{exc}")
    for note in notes:
        print("[复核]", note)
    sys.exit(int(args.strict and bool(notes)))
