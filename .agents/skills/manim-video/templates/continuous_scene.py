"""One persistent Manim scene. Named cues change the explanation, not the stage."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys

from manim import DOWN, Text, config

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from narration_check import read_plan
from prepare_voice import digest
from base_scene import BaseMathScene, FONT_CHINESE, VoiceoverTracker


class ContinuousScene(BaseMathScene):
    """Set PLAN in the subclass and call super().construct() before the first beat."""
    CAPTION_SIZE = 27
    CAPTION_COLOR = None

    def construct(self):
        super().construct()
        self.plan = read_plan(self.PLAN)
        self.records = []
        self._evidence = None
        self.track = None
        self.burn_captions = os.environ.get("MATHVIDEO_CAPTIONS", "burned") != "separate"
        track_name = os.environ.get("MATHVIDEO_TRACK")
        if track_name:
            track_path = Path(track_name).resolve()
            self.track = json.loads(track_path.read_text(encoding="utf-8-sig"))
            if self.track["plan"] != digest(self.plan):
                raise ValueError("台词计划与音轨不匹配，请重新运行 prepare_voice.py")
            self.folder = track_path.parent

    def show_caption(self, text):
        if self.caption_mobject is not None:
            self.remove(self.caption_mobject)
            self.caption_mobject = None
        if not self.burn_captions:
            return
        label = Text(text, font=FONT_CHINESE, font_size=self.CAPTION_SIZE,
                     color=self.CAPTION_COLOR or self.theme.text_main)
        if label.width > config.frame_width - 1.6:
            label.scale_to_fit_width(config.frame_width - 1.6)
        self.caption_mobject = label.to_edge(DOWN, buff=0.43).set_z_index(100)
        self.add(self.caption_mobject)

    def reveal_answer(self):
        """Switch captions at the moment the evidence arrives, inside the same audio take."""
        spec = self.plan["beats"][len(self.records)]
        if "answer" not in spec or self.answer_time is not None:
            raise ValueError(f"{spec['id']} 没有待揭晓的答案")
        if self.track and "answer_at" in spec:
            target = spec["answer_at"]
            if target >= self.take_duration:
                raise ValueError(f"{spec['id']} 揭晓时间超出录音")
            left = self.take_start + target - self.renderer.time
            if left < -max(.08, 1.5/config.frame_rate):
                raise ValueError(f"{spec['id']} 动作超过揭晓时间 {-left:.2f} 秒")
            if left >= 1/config.frame_rate:
                self.wait(left)
        self.answer_time = self.renderer.time
        self.show_caption(spec["answer"])

    def mark_evidence(self, label):
        """Record when a view makes one mathematical relationship visible."""
        if self._evidence is None or not isinstance(label, str) or not label.strip():
            raise ValueError("请在讲解段内标记实际可见的证据")
        self._evidence.append({"time": float(self.renderer.time), "label": label.strip()})

    @contextmanager
    def beat(self, key):
        """Start a spoken phrase and pad to its measured end. Keep the drawing alive."""
        i = len(self.records)
        if i >= len(self.plan["beats"]) or self.plan["beats"][i]["id"] != key:
            raise ValueError(f"画面与台词顺序不一致，第 {i+1} 段收到 {key}")
        spec = self.plan["beats"][i]
        before, after = spec.get("pause_before", 0), spec.get("pause_after", 0)
        if before:
            if self.caption_mobject is not None:
                self.remove(self.caption_mobject)
                self.caption_mobject = None
            self.wait(before)
        self.answer_time = None
        self.show_caption(spec["caption"])
        start = self.renderer.time
        path = None
        if self.track:
            clip = self.track["clips"][key]
            path = self.folder / clip["file"]
            if not path.is_file():
                raise FileNotFoundError(path)
            seconds = clip["seconds"]
            self.voiceover_timeline.append((str(path), start))
        else:
            seconds = max(2.2, len(spec["caption"]) / 4.5 + 0.7)
        self.take_start, self.take_duration = start, seconds
        self._evidence = []
        yield VoiceoverTracker(duration=seconds, audio_path=path)
        if "answer" in spec and self.answer_time is None:
            raise ValueError(f"{key} 漏掉了答案字幕，请调用 reveal_answer()")
        action_end = self.renderer.time
        if not self.track and self.answer_time is not None:
            # Give the second caption its own reading window from the actual reveal.
            seconds = max(seconds, self.answer_time - start + max(1.6, len(spec["answer"]) / 5))
        remaining = seconds - (action_end - start)
        if remaining > 0:
            self.wait(max(remaining, 1 / config.frame_rate))
        if after:
            self.wait(after)
        if self.track and self.renderer.time < start + seconds - 1e-6:
            # Static waits can round down to the preceding frame.
            self.wait(1 / config.frame_rate)
        row = {"id": key, "answer_time": self.answer_time, "caption": spec["caption"], "start": start,
               "speech_end": start + seconds, "motion_end": action_end, "end": self.renderer.time}
        if self._evidence:
            row["evidence"] = self._evidence
        self.records.append(row)
        self._evidence = None

    def tear_down(self):
        if len(self.records) != len(self.plan["beats"]):
            raise ValueError("有未播放的讲解段落")
        super().tear_down()
        out = Path("media/audio_sync")
        out.mkdir(parents=True, exist_ok=True)
        report = {"plan": digest(self.plan), "voiced": bool(self.track), "beats": self.records}
        if hasattr(self, "shots"):
            report["shots"] = self.shots
        if hasattr(self, "framing"):
            report["framing"] = self.framing
        (out / f"{type(self).__name__}_beats.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
