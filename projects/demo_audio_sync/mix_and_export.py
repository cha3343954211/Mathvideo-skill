"""Mix a previously rendered AudioSyncScene in this project directory."""
import argparse
import os
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1] / "skills/manim-video/scripts"))
from render_manager import QUALITY, mix_voiceover, scene_output, stitch_videos


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quality", choices=QUALITY, default="l")
    args = parser.parse_args()
    os.chdir(root)
    source = scene_output(Path("scene_01_voiceover_demo.py"), "AudioSyncScene", args.quality)
    voiced = mix_voiceover(source, "AudioSyncScene")
    stitch_videos([voiced], "demo_audio_sync_final.mp4", args.quality)
