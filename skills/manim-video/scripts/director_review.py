"""Build an offline review page from the rendered MP4 and its timing report."""
import argparse
import base64
import html
import json
import math
from pathlib import Path
import subprocess
from urllib.parse import quote

from media_probe import probe, duration, video_spec
from narration_check import read_plan
from pacing_check import review


def events(plan, report, total, fps, settle=.30):
    if not math.isfinite(settle) or settle < 0:
        raise ValueError("settle 需要非负秒数")
    shots = []
    rows = report["beats"]
    timeline = []
    for issue in report.get("framing", {}).get("issues", []):
        a,b = issue["start"], issue["end"]
        timeline.append((a-.4,b+.4,"构图",issue["name"]+" · "+issue["kind"],
                         "复查边界与字幕",[a-.2,a,(a+b)/2,b-1/fps,b+.2]))
    for shot in report.get("shots", []):
        a, length = shot["start"], shot["duration"]
        b = a + length
        if not (0 <= a < total and a < b <= total + 1.5/fps):
            raise ValueError("镜头时间超出视频")
        shots.append((a,b))
        timeline.append((a,b,"运镜",shot["reason"],"",[a+length*x for x in (0,.25,.5,.75,1)]))
    for i, (spec, row) in enumerate(zip(plan["beats"], rows)):
        if spec.get("direction"):
            d = spec["direction"]
            a, b = row["start"], row["end"]
            timeline.append((a,b,"观察",d["focus"]+" → "+d["evidence"],"",
                             [a+(b-a)*f for f in (.05,.25,.5,.75,.95)]))
        t = row.get("answer_time")
        if t is not None:
            last = max((b for a,b in shots if a <= t), default=None)
            note = ""
            if last is not None and t < last + settle:
                note = "揭晓时镜头仍在运动" if t < last else f"镜头停下约 {t-last:.2f} 秒后揭晓"
            timeline.append((t-1,t+1,"揭晓",spec["answer"],note,[t+x for x in (-.7,-.18,0,.2,.7)]))
        if spec["intent"] == "预测" and i+1 < len(rows):
            a, b = row["speech_end"], rows[i+1]["start"]
            note = "留白期间仍有运镜" if any(min(b,y)-max(a,x)>1/fps for x,y in shots) else ""
            timeline.append((a-.4,b+.4,"预测",spec["caption"],note,[a-.3,a,(a+b)/2,b,b+.3]))
    return [(max(0,a),min(total,b),kind,title,note,
             [max(0,min(round(t*fps),round(total*fps)-1))/fps for t in times])
            for a,b,kind,title,note,times in sorted(timeline)]


def thumbnail(video, t):
    data = subprocess.check_output(["ffmpeg","-v","error","-ss",str(max(0,t-.0001)),
            "-i",str(video),"-frames:v","1","-vf","scale=420:-2","-q:v","3",
            "-f","image2pipe","-vcodec","mjpeg","-"])
    if not data:
        raise ValueError(f"{t:.3f} 秒抽帧失败")
    return base64.b64encode(data).decode("ascii")


def build(video, plan, settle):
    report = json.loads(video.with_suffix(".beats.json").read_text(encoding="utf8"))
    review(plan, report)
    info = probe(video)
    total, fps = duration(info), video_spec(info)[2]
    if abs(total-report["beats"][-1]["end"]) > 1.5/fps:
        raise ValueError("请核对节拍报告和成片版本")
    items = events(plan, report, total, fps, settle)
    if not items:
        print("没有标注运镜、预测或揭晓，跳过抽帧")
        return
    body = ["""<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>数学短片复审</title>
<style>body{background:#101925;color:#e6edf2;font:16px system-ui;margin:auto;max-width:1320px;padding:1em}
video{max-height:39vh;display:block;width:100%;background:#08101a;position:sticky;top:0}
section{padding:14px 0;border-bottom:1px solid #405164}b{color:#65e8c4}em{color:#ffc076}
div{display:flex;gap:4px;overflow:auto;margin-top:10px}button{color:#d3e8fe;background:#21334a;border:0;
border-radius:4px;padding:6px;cursor:pointer}div button{min-width:180px;flex:1}img{width:100%}
button:hover{background:#376088}</style><h2>数学短片复审</h2>
<p>点击缩略图定位。检查过渡中的裁字、字幕遮挡和过早揭晓。橙色提示按镜头计划估算，需回放确认。</p>""",
            f'<video id="film" controls preload="metadata" src="{quote(video.name)}"></video>']
    cache = {}
    for a,b,kind,title,note,times in items:
        body.append(f'<section><button onclick="playPart({a},{b})">回放 {a:.2f}–{b:.2f}s</button> '
                    f'<b>{kind}</b>　{html.escape(title)}　<em>{note}</em><div>')
        if note:
            print(f"复核 {a:.2f}s {note}")
        for t in times:
            if t not in cache:
                cache[t] = thumbnail(video,t)
            body.append(f'<button onclick="seekTo({t})"><img alt="关键帧" src="data:image/jpeg;base64,{cache[t]}">{t:.3f}s</button>')
        body.append("</div></section>")
    body.append("""<script>
const v=document.getElementById('film')
let stopAt=Infinity
function seekTo(t){stopAt=Infinity;v.pause();v.currentTime=t}
function playPart(a,b){v.currentTime=a;stopAt=b;v.play()}
v.ontimeupdate=()=>{if(v.currentTime>=stopAt){stopAt=Infinity;v.pause()}}
</script></html>""")
    out = video.with_suffix(".review.html")
    out.write_text("".join(body),encoding="utf8")
    print(out, len(items), "段", len(cache), "帧")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--settle", type=float, default=.30)
    args = parser.parse_args()
    build(args.video, read_plan(args.plan), args.settle)
