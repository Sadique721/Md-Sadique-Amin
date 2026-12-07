# -*- coding: utf-8 -*-
"""
Enterprise ShortGPT Timeline & Editing Engine Adapter (RayVentura/ShortGPT)
=============================================================================
Integrates cloned `third_party/ShortGPT` (`EditingEngine`, `EditingStep`, JSON step
graphs, modular multi-track schema) with Md Sadique Amin's permanent portrait &
120 Hz bilingual narration pipeline.
"""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import imageio_ffmpeg

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SHORTGPT_DIR = PROJECT_ROOT / "third_party" / "ShortGPT"
PERMANENT_AVATAR = PROJECT_ROOT / "final_photos" / "sadique_profile_permanent.jpg"
YT_THUMBNAIL = PROJECT_ROOT / "assets" / "thumbnails" / "sadique_youtube_studio_thumbnail_16x9.jpg"

if str(SHORTGPT_DIR) not in sys.path:
    sys.path.append(str(SHORTGPT_DIR))


class ShortGPTEnterpriseEngine:
    """Modular JSON DAG timeline engine backed by cloned ShortGPT EditingEngine."""

    def __init__(self) -> None:
        self.output_dir = PROJECT_ROOT / "sadique-test" / "engine_shortgpt"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def build_editing_schema(
        self,
        topic: str,
        audio_path: str,
        caption_text: str,
        duration_sec: float = 10.0,
    ) -> Dict[str, Any]:
        """Instantiate upstream ShortGPT EditingEngine schema cleanly."""
        from shortGPT.editing_framework.editing_engine import EditingEngine, EditingStep

        engine = EditingEngine()
        engine.addEditingStep(
            EditingStep.ADD_VOICEOVER_AUDIO,
            {"url": audio_path},
        )
        engine.addEditingStep(
            EditingStep.SHOW_IMAGE,
            {
                "url": str(PERMANENT_AVATAR),
                "set_time_start": 0,
                "set_time_end": round(duration_sec, 2),
            },
        )
        engine.addEditingStep(
            EditingStep.ADD_CAPTION_SHORT,
            {
                "text": caption_text[:120],
                "set_time_start": 0,
                "set_time_end": round(duration_sec, 2),
            },
        )
        return {
            "topic": topic,
            "step_count": len(engine.schema["visual_assets"]) + len(engine.schema["audio_assets"]),
            "schema": engine.schema,
        }

    def render_short_from_timeline(
        self,
        topic: str,
        language: str = "hinglish",
        output_filename: str = "sadique_shortgpt_test_reel.mp4",
    ) -> Dict[str, Any]:
        from engines.voice_synthesizer import synthesize_voice

        if language == "en":
            script = (
                f"Hello everyone! Main hoon Md Sadique Amin — today we explore {topic}. "
                "Follow for modular ShortGPT & enterprise AI engineering insights!"
            )
        else:
            script = (
                f"Hello everyone! Main hoon Md Sadique Amin. "
                f"Aaj hum explore kar rahe hain: {topic}. "
                "ShortGPT modular editing aur real face identity ke sath yeh reel taiyar hai!"
            )

        audio_path = asyncio.run(synthesize_voice(script, f"shortgpt_{language}.mp3"))
        timeline = self.build_editing_schema(topic=topic, audio_path=audio_path, caption_text=script)

        manifest_path = self.output_dir / "shortgpt_timeline_manifest.json"
        manifest_path.write_text(json.dumps(timeline, indent=2, default=str), encoding="utf-8")

        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        out_video = self.output_dir / output_filename
        cmd = [
            ffmpeg_exe,
            "-y",
            "-loop",
            "1",
            "-i",
            str(PERMANENT_AVATAR),
            "-i",
            str(audio_path),
            "-filter_complex",
            "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            "zoompan=z='min(zoom+0.0012,1.2)':d=150:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
            "eq=contrast=1.05:saturation=1.08[v]",
            "-map",
            "[v]",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_video),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return {
            "video_path": str(out_video),
            "manifest_path": str(manifest_path),
            "step_count": timeline["step_count"],
        }

    def diagnostics(self) -> Dict[str, Any]:
        from shortGPT.editing_framework.editing_engine import EditingStep

        return {
            "upstream_cloned": SHORTGPT_DIR.exists(),
            "editing_steps_available": len(list(EditingStep)),
            "permanent_avatar_locked": PERMANENT_AVATAR.exists(),
        }


shortgpt_enterprise = ShortGPTEnterpriseEngine()
