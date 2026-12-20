"""Shorten selected quiet intervals on copies of PCM recordings before timing a lesson."""
import argparse
from pathlib import Path
import wave

import numpy as np
from narration_check import read_plan


def edit(samples, rate, lead=None, gap=None, keep=()):
    # Require every sample to be quiet. Keep margins on both sides of speech.
    size = max(1, round(rate * .01))
    n = len(samples) // size
    levels = np.abs(samples[:n*size].astype(float).reshape(n, -1)).max(axis=1) if n else np.array([])
    quiet = levels < 130  # approx -48 dBFS
    edges = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2)
    cuts, windows = [], []
    for i, j in edges:
        a, b = int(i)*size, int(j)*size
        if b-a < .30*rate:
            continue
        index = len(windows)
        windows.append([round(a/rate, 3), round(b/rate, 3)])
        limit = lead if a == 0 else gap
        if limit is None or index in keep or j == n:
            continue
        rest = round(limit*rate)
        if b-a <= rest:
            continue
        start = a if not a else a + rest//2
        cuts.append((start, start+b-a-rest))
    chunks, pos = [], 0
    for a,b in cuts:
        chunks.append(samples[pos:a])
        pos = b
    return np.concatenate(chunks+[samples[pos:]]), windows, cuts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
    for beat in read_plan(args.plan)["beats"]:
        key = beat["id"]
        path = args.source / (key + ".wav")
        with wave.open(str(path)) as wav:
            if wav.getsampwidth() != 2:
                raise ValueError(f"{key} 需要 16 位 PCM WAV")
            params = wav.getparams()
            x = np.frombuffer(wav.readframes(params.nframes), "<i2").reshape(-1, params.nchannels)
        y, windows, cuts = edit(x, params.framerate, **beat.get("trim", {}))
        print(key, "静音区间", windows, "可缩短", round((len(x)-len(y))/params.framerate, 3))
        if args.output:
            dest = args.output / path.name
            if dest.resolve() == path.resolve() or (dest.exists() and dest.samefile(path)):
                raise ValueError("请另选目录，保留原始录音")
            with wave.open(str(dest), "wb") as wav:
                wav.setparams(params)
                wav.writeframes(y.tobytes())


if __name__ == "__main__":
    main()
