"""Validate a teaching plan and flag concrete wording problems for editing."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

FILLERS = ("众所周知", "不难发现", "显而易见", "让我们一起走进", "带你领略", "神奇的魅力",
           "奇妙之旅", "令人惊叹", "揭开神秘面纱", "完美诠释", "这就是数学之美", "小伙伴们")
DIRECTIONS = ("镜头推", "镜头拉", "镜头切", "摄像机", "摄影机", "切换场景", "淡入淡出", "运镜")


def number(value, low=0, high=float("inf")):
    return type(value) in (int, float) and math.isfinite(value) and low <= value <= high


def validate(plan):
    if not isinstance(plan, dict) or not isinstance(plan.get("beats"), list) or not plan["beats"]:
        raise ValueError("需要非空 beats 数组")
    seen = set()
    for i, beat in enumerate(plan["beats"], 1):
        if not isinstance(beat, dict):
            raise ValueError(f"第 {i} 段应为对象")
        key = beat.get("id")
        if not isinstance(key, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}", key) or key in seen:
            raise ValueError(f"第 {i} 段 id 无效或重复：{key}")
        seen.add(key)
        for name in ("text", "caption", "intent", "action"):
            if not isinstance(beat.get(name), str) or not beat[name].strip():
                raise ValueError(f"{key} 缺少 {name}")
        if "answer" in beat and (not isinstance(beat["answer"], str) or not beat["answer"].strip()):
            raise ValueError(f"{key} 的答案字幕不能为空")
        if "direction" in beat:
            direction = beat["direction"]
            if not isinstance(direction, dict) or any(
                    not isinstance(direction.get(k), str) or not direction[k].strip()
                    for k in ("focus", "evidence", "camera")):
                raise ValueError(f"{key} 分镜需说明关注对象、证据和机位")
            if direction["camera"] not in ("hold", "move"):
                raise ValueError(f"{key} 机位应为 hold 或 move")
        trim = beat.get("trim", {})
        if (not isinstance(trim, dict) or set(trim) - {"lead", "gap", "keep"}
                or not number(trim.get("lead", .12), .08)
                or not number(trim.get("gap", .35), .2)
                or not isinstance(trim.get("keep", []), list)
                or any(type(i) != int or i < 0 for i in trim.get("keep", []))):
            raise ValueError(f"{key} 剪辑设置无效，lead 至少 0.08 秒，gap 至少 0.2 秒")
        if "answer_at" in beat and ("answer" not in beat or not number(beat["answer_at"], .05)):
            raise ValueError(f"{key} 揭晓时间无效")
        for name in ("pause_before", "pause_after"):
            if not number(beat.get(name, 0)):
                raise ValueError(f"{key} 的 {name} 必须是非负秒数")
        if not number(beat.get("speed", 1), 0.5, 2):
            raise ValueError(f"{key} 的 speed 超出单次变速范围 0.5–2")
    return plan


def read_plan(path):
    return validate(json.loads(Path(path).read_text(encoding="utf-8-sig")))


def suggestions(plan):
    for field in ("audience", "question", "misconception", "checks"):
        if not plan.get(field):
            yield f"缺少 {field}，补充受众、要解决的问题、可能的误解或验算依据"
    previous = ""
    previous_caption = ""
    for i, beat in enumerate(plan["beats"]):
        key, text, caption = beat["id"], beat["text"], beat["caption"]
        for phrase in FILLERS + DIRECTIONS:
            if phrase in text or phrase in caption:
                yield f"{key} 「{phrase}」可否删去，或改成能从图上观察到的量？"
        if caption == previous_caption and caption:
            yield f"{key} 字幕与上一段完全相同，核对是否忘了更新"
        if max(len(caption), len(beat.get("answer", ""))) > 26:
            yield f"{key} 字幕超过 26 字，按意义断开，检查手机上的可读性"
        if max(map(len, re.split(r"[，。！？；、…,.?!]", text))) > 25:
            yield f"{key} 试读最长分句，在换气处断开"
        if text[:4] == previous[:4] and len(text) >= 5:
            yield f"{key} 与上一段起句相同，核对是否有意重复"
        if beat.get("answer") and "预测" in beat["intent"] and "answer_at" not in beat:
            yield f"{key} 预测段含有 answer 但未指定 answer_at，确认揭晓不会抢跑"
        if re.search(r"[?？]", text) and re.search(r"[?？].{2,}", text) and "预测" in beat["intent"]:
            yield f"{key} 问完马上给出信息，请把预测与揭晓分开"
        if text.endswith(("？", "?")) and beat["intent"] == "预测":
            gap = beat.get("pause_after", 0)
            if i+1 < len(plan["beats"]):
                gap += plan["beats"][i+1].get("pause_before", 0)
            if gap < 0.8:
                yield f"{key} 提问后仅留 {gap:.2f} 秒，给观众一次尝试的机会"
        if re.search(r"\\[a-z]+|[²³√=≈Δ∫]", text):
            yield f"{key} 口播含公式符号，另写可直接读出的中文，符号留给画面"
        previous = text
        previous_caption = caption


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan)
        notes = list(suggestions(plan))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"{len(plan['beats'])} 段，{len(notes)} 条复核建议。需要另听口播并核对数学。")
    for note in notes:
        print(note)
    return int(bool(notes) and args.strict)


if __name__ == "__main__":
    sys.exit(main())
