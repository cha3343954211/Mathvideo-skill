"""Compile a narration plan to measured local clips, once per voice and take."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __package__:
    from .narration_check import read_plan
    from .media_probe import probe, duration
else:
    from narration_check import read_plan
    from media_probe import probe, duration


def digest(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def synthesize(plan, folder, engine, recordings):
    if engine == "recordings":
        if not recordings:
            raise ValueError("请用 --recordings 指定包含每段 id.wav 的目录")
        return {b["id"]: recordings / (b["id"] + ".wav") for b in plan["beats"]}
    if engine == "voxcpm":
        if not os.getenv("VOXCPM_MODEL_DIR"):
            raise ValueError("请设置 VOXCPM_MODEL_DIR")
        speaker = plan.get("voice")
        if not speaker:
            raise ValueError("请填写计划中的 voice，描述讲解者的语气")
        first = plan["beats"][0]["text"]
        model = os.environ["VOXCPM_MODEL_DIR"]
        batch = [{"key": digest(["continuation-v1", model, speaker, first, b["text"]]),
                  "text": b["text"]} for b in plan["beats"]]
        files = {b["id"]: folder / (item["key"] + ".wav")
                 for b, item in zip(plan["beats"], batch)}
        if not all(f.is_file() and f.stat().st_size for f in files.values()):
            with TemporaryDirectory(dir=folder) as tmp:
                request = Path(tmp) / "in.json"
                request.write_text(json.dumps(batch, ensure_ascii=False), encoding="utf-8")
                subprocess.run([os.getenv("VOXCPM_PYTHON") or sys.executable,
                                str(Path(__file__).with_name("voxcpm_batch.py")), "--anchor",
                                "--voice_design", speaker, "--json_in", str(request),
                                "--json_out", str(Path(tmp) / "out.json"), "--out_dir", str(folder)],
                               check=True)
        return files
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "templates"))
    from audio_engine import AudioEngine
    return {b["id"]: AudioEngine.generate_speech(
        b["text"], engine=engine, cache_dir=folder,
        voice=plan.get(engine + "_voice"))[0] for b in plan["beats"]}


def prepare(plan_path, output, engine="recordings", recordings=None):
    plan = read_plan(plan_path)
    output = Path(output).resolve()
    folder = output.parent / "takes"
    folder.mkdir(parents=True, exist_ok=True)
    clips = synthesize(plan, folder, engine, recordings)
    result = {"plan": digest(plan), "engine": engine, "clips": {}}
    for b in plan["beats"]:
        key = b["id"]
        source = clips[key].resolve()
        speed = b.get("speed", 1)
        stamp = digest([hashlib.sha256(source.read_bytes()).hexdigest(), speed])
        path = folder / f"{key}-{stamp[:16]}.wav"
        if not path.exists():
            with TemporaryDirectory(dir=folder) as tmp:
                staged = Path(tmp) / "clip.wav"
                # Apply tempo to speech only. Never compress the thinking pause.
                filters = f"atempo={speed}," if speed != 1 else ""
                filters += "highpass=f=60,afade=t=in:d=0.008,areverse,afade=t=in:d=0.012,areverse"
                subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(source),
                                "-af", filters, "-ar", "48000", "-ac", "1", str(staged)], check=True)
                staged.replace(path)
        seconds = duration(probe(path), "audio")
        result["clips"][key] = {"file": path.relative_to(output.parent).as_posix(), "seconds": seconds}
        print(f"{key:15} {seconds:.2f} s  {b['caption']}")
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output", type=Path, default=Path("media/narration/track.json"))
    parser.add_argument("--engine", choices=["voxcpm", "local", "edge", "recordings"], required=True)
    parser.add_argument("--recordings", type=Path)
    args = parser.parse_args()
    prepare(args.plan, args.output, args.engine, args.recordings)
