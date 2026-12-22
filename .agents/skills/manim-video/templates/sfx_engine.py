"""Lightweight procedural UI/editorial sound cues mixed strictly from beats.json."""
from pathlib import Path
import subprocess
import wave
import numpy as np

SAMPLE_RATE = 48000


def _write_wav(path: Path, samples: np.ndarray):
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def ensure_sfx_assets(directory: Path):
    """Generate two soft, non-harsh acoustic cues (wood pop & gentle chime) if absent."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    pop_path = directory / "pop.wav"
    chime_path = directory / "chime.wav"

    if not pop_path.is_file():
        t = np.linspace(0, 0.065, int(SAMPLE_RATE * 0.065), endpoint=False)
        env = np.exp(-t * 62.0) * (1.0 - np.exp(-t * 900.0))
        freq = 320.0 + 180.0 * np.exp(-t * 90.0)
        sig = (0.75 * np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2.0 * t)) * env * 0.35
        _write_wav(pop_path, sig)

    if not chime_path.is_file():
        t = np.linspace(0, 0.42, int(SAMPLE_RATE * 0.42), endpoint=False)
        env1 = np.exp(-t * 8.5) * (1.0 - np.exp(-t * 450.0))
        env2 = np.exp(-np.maximum(0, t - 0.045) * 9.5) * (1.0 - np.exp(-np.maximum(0, t - 0.045) * 450.0))
        tone1 = np.sin(2 * np.pi * 523.25 * t) * env1 * 0.22  # C5
        tone2 = np.where(t >= 0.045, np.sin(2 * np.pi * 783.99 * (t - 0.045)) * env2 * 0.16, 0.0)  # G5
        _write_wav(chime_path, tone1 + tone2)

    return pop_path, chime_path


def collect_cues(beats_report: dict):
    """Extract (kind, timestamp_sec) cues from a ContinuousScene beats report."""
    cues = []
    for beat in beats_report.get("beats", []):
        answer_time = beat.get("answer_time")
        evidences = beat.get("evidence") or []
        for ev in evidences:
            t = ev.get("time")
            if t is None:
                continue
            # Avoid stacking a pop directly on top of a chime at the exact same moment.
            if answer_time is not None and abs(float(t) - float(answer_time)) < 0.15:
                continue
            cues.append(("pop", float(t)))
        if answer_time is not None:
            cues.append(("chime", float(answer_time)))
    return sorted(cues, key=lambda item: item[1])


def mix_sfx_into_video(video: Path, beats_report: dict, work_dir: Path, gain: float = 0.55):
    """Mix soft procedural SFX aligned to beats_report timestamps without altering video frames."""
    cues = collect_cues(beats_report)
    if not cues:
        return False
    pop_path, chime_path = ensure_sfx_assets(work_dir)
    staged = video.with_name(video.stem + "_sfx.mp4")

    inputs = ["-i", str(video)]
    filters = []
    mix_labels = ["[0:a]"]
    for idx, (kind, sec) in enumerate(cues, start=1):
        cue_file = chime_path if kind == "chime" else pop_path
        inputs += ["-i", str(cue_file)]
        delay_ms = max(0, int(round(sec * 1000)))
        level = gain if kind == "chime" else gain * 0.72
        lbl = f"[s{idx}]"
        filters.append(f"[{idx}:a]aresample=48000,volume={level:.3f},adelay={delay_ms}|{delay_ms}{lbl}")
        mix_labels.append(lbl)

    total = len(mix_labels)
    filters.append(
        f"{''.join(mix_labels)}amix=inputs={total}:duration=first:normalize=0,"
        f"alimiter=limit=0.95[aout]"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-xerror",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "0:V:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(staged),
    ]
    subprocess.run(cmd, check=True)
    staged.replace(video)
    return True
