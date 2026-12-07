# -*- coding: utf-8 -*-
"""
ShortGPT Md Sadique Amin Enterprise Adapter
Delegates cleanly to integrations.shortgpt_enterprise (cloned RayVentura/ShortGPT
EditingEngine step DAG + permanent official avatar + 120 Hz Edge-TTS).
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from integrations.shortgpt_enterprise import shortgpt_enterprise


async def run_shortgpt_md_sadique_amin_pipeline(prompt_command: str, language: str = "hinglish"):
    print("=" * 75)
    print("[ShortGPT-Md Sadique Amin Enterprise] Initiating Timeline DAG Pipeline")
    print(f"[*] Topic: {prompt_command}")
    print("=" * 75)
    start_time = time.time()
    result = shortgpt_enterprise.render_short_from_timeline(prompt_command, language=language)
    elapsed = time.time() - start_time
    out_video = Path(result["video_path"])
    size_mb = out_video.stat().st_size / (1024 * 1024) if out_video.exists() else 0.0
    print(
        f"[+] ShortGPT Render Complete: {out_video.name} "
        f"({size_mb:.2f} MB | {result['step_count']} EditingSteps | {elapsed:.2f}s)"
    )
    return str(out_video)


if __name__ == "__main__":
    asyncio.run(run_shortgpt_md_sadique_amin_pipeline("Next-Gen AI Wearables & Enterprise Studio"))
