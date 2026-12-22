"""Build an offline review page from the rendered MP4 and its timing report."""
import argparse
import base64
import html
import json
import math
import os
from pathlib import Path
import subprocess
from urllib.parse import quote

from media_probe import probe, duration, file_sha256, video_spec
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
        for mark in row.get("evidence", []):
            t = mark["time"]
            a, b = max(row["start"], t-1.2), min(row["end"], t+1.4)
            timeline.append((a,b,"关键画面",mark["label"],"",
                             [max(a,min(b,t+x)) for x in (-.65,-.18,0,.28,.65)]))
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


def load_report(video, plan, *, require_bound=False):
    report = json.loads(video.with_suffix(".beats.json").read_text(encoding="utf8"))
    fingerprint = report.get("video_sha256")
    if not fingerprint:
        if require_bound:
            raise ValueError(f"{video.name} 缺少成片指纹，请重新通过 produce.py 导出")
        print(f"复核 {video.name} 使用旧版报告，无法核对成片指纹")
    elif fingerprint != file_sha256(video):
        raise ValueError(f"{video.name} 与节拍报告的指纹不符，请使用同一次导出")
    review(plan, report)
    info = probe(video)
    total, fps = duration(info), video_spec(info)[2]
    if abs(total-report["beats"][-1]["end"]) > 1.5/fps:
        raise ValueError("请核对节拍报告和成片版本")
    return report, total, fps


def build(video, plan, settle):
    report, total, fps = load_report(video, plan)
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


def compare_beat(current, current_plan, baseline, baseline_plan, beat):
    films = []
    out = current.with_suffix(f".{beat}.compare.html")
    for label, path, plan in (("原讲法", baseline, baseline_plan), ("修订讲法", current, current_plan)):
        report, total, _ = load_report(path, plan, require_bound=True)
        row = next((row for row in report["beats"] if row["id"] == beat), None)
        if row is None:
            raise ValueError(f"{path.name} 没有段落 {beat}")
        if not 0 <= row["start"] < min(total, row["end"]):
            raise ValueError(f"{path.name} 的段落 {beat} 时段无效")
        films.append({
            "label": label,
            "src": quote(Path(os.path.relpath(path.resolve(), out.parent.resolve())).as_posix()),
            "start": row["start"],
            "end": min(total, row["end"]),
            "sha256": report["video_sha256"],
        })
    if films[0]["sha256"] == films[1]["sha256"]:
        raise ValueError("两个文件的成片指纹相同，请选择不同的讲法")
    topic = next(spec for spec in current_plan["beats"] if spec["id"] == beat)
    title = html.escape(topic.get("direction", {}).get("focus", beat))
    metadata = json.dumps({"beat": beat, "films": films}, ensure_ascii=False).replace("<", "\\u003c")
    out.write_text(f"""<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 段落复审</title>
<style>
*{{box-sizing:border-box}}
body{{background:#15212a;color:#eff4f5;font:16px system-ui;max-width:1260px;margin:auto;padding:24px}}
h1{{font-size:28px;margin:0 0 12px}} h2{{font-size:16px;margin:0 0 10px}}
p{{color:#c1d4db;margin:8px 0 14px}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin:20px 0}}
section{{background:#1b2b36;border:1px solid #3a505d;border-radius:8px;padding:16px}}
video{{display:block;width:100%;aspect-ratio:16/9;background:#101920;margin-bottom:10px}}
button,select,textarea{{font:inherit;color:inherit;background:#253c49;border:1px solid #69858f;border-radius:5px;padding:8px}}
button{{cursor:pointer}} button:hover{{background:#355463}}
textarea{{display:block;width:100%;margin:10px 0;resize:vertical}}
#notes li{{margin:.5em 0;overflow-wrap:anywhere}}
@media(max-width:720px){{.grid{{grid-template-columns:1fr}}body{{padding:14px}}}}
</style>
<h1>{title}</h1>
<button id="both">从该步起点同时播放</button>
<p>两边按各自段落起点对齐，播放两段时只听右侧声音。</p>
<div class="grid" id="films"></div>
<section><h2>批注</h2>
<label for="variant">画面</label> <select id="variant"><option value="0">原讲法</option><option value="1">修订讲法</option></select>
<label for="note">意见</label><textarea id="note" rows="2" placeholder="在要评论的画面暂停后填写"></textarea>
<button id="add">记下当前时间</button> <button id="export" disabled>导出批注 JSON</button>
<p id="status" role="status"></p><ol id="notes"></ol>
</section>
<script type="application/json" id="data">{metadata}</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent)
const root=document.getElementById('films')
const status=document.getElementById('status')
const players=data.films.map(film=>{{
    const part=document.createElement('section')
    const title=document.createElement('h2')
    title.textContent=film.label+' · '+film.start.toFixed(2)+'–'+film.end.toFixed(2)+' 秒'
    const player=document.createElement('video')
    player.controls=true
    player.preload='metadata'
    player.playsInline=true
    player.src=film.src
    player.addEventListener('loadedmetadata',()=>{{player.currentTime=film.start}},{{once:true}})
    player.addEventListener('timeupdate',()=>{{
        if (player.stopAt!==undefined && player.currentTime>=player.stopAt) {{
            player.pause()
            player.stopAt=undefined
        }}
    }})
    player.addEventListener('error',()=>{{status.textContent='无法读取'+film.label+'。请保留和页面相同的文件布局。'}})
    const button=document.createElement('button')
    button.textContent='单独回放这一步'
    button.onclick=()=>{{
        for(const other of players) other.pause()
        play(player,film,false)
    }}
    part.append(title,player,button)
    root.append(part)
    return player
}})
function play(player,film,mute) {{
    if(player.readyState===0) {{
        status.textContent='视频正在加载，请稍后再播放。'
        return
    }}
    player.currentTime=film.start
    player.stopAt=film.end
    player.muted=mute
    player.play().catch(()=>{{status.textContent='播放失败，可用播放器的播放按钮重试。'}})
}}
document.getElementById('both').onclick=()=>players.forEach((player,i)=>play(player,data.films[i],i===0))
const notes=[]
const input=document.getElementById('note')
const exportButton=document.getElementById('export')
document.getElementById('add').onclick=()=>{{
    const i=Number(document.getElementById('variant').value)
    const text=input.value.trim()
    const film=data.films[i]
    const time=players[i].currentTime
    if(!text) {{status.textContent='请填写意见。';return}}
    if(players[i].readyState===0 || time<film.start-.05 || time>film.end+.30) {{
        status.textContent='请把播放器停在本段要批注的位置。';return
    }}
    const at=Math.min(film.end,Math.max(film.start,time))
    notes.push({{beat:data.beat,video_sha256:film.sha256,time:at,offset:at-film.start,text}})
    const item=document.createElement('li')
    item.textContent=film.label+' · '+at.toFixed(2)+' 秒 · '+text
    document.getElementById('notes').append(item)
    input.value=''
    exportButton.disabled=false
    status.textContent='已添加。可以导出本次批注。'
}}
exportButton.onclick=()=>{{
    const file=new Blob([JSON.stringify(notes,null,2)],{{type:'application/json'}})
    const link=document.createElement('a')
    link.download=data.beat+'.review-notes.json'
    link.href=URL.createObjectURL(file)
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),1000)
}}
</script></html>""", encoding="utf8")
    print(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--settle", type=float, default=.30)
    parser.add_argument("--compare", type=Path, help="选一份原讲法成片，通过段落 id 对照")
    parser.add_argument("--compare-plan", type=Path, help="原讲法使用的计划，默认与当前讲法相同")
    parser.add_argument("--beat", help="两份计划共有的段落 id")
    args = parser.parse_args()
    if bool(args.compare) != bool(args.beat) or (args.compare_plan and not args.compare):
        parser.error("--compare 与 --beat 需一起使用，必要时再给 --compare-plan")
    try:
        plan = read_plan(args.plan)
        if args.compare:
            previous = read_plan(args.compare_plan) if args.compare_plan else plan
            compare_beat(args.video, plan, args.compare, previous, args.beat)
        else:
            build(args.video, plan, args.settle)
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"复审失败，{error}\n")
