# -*- coding: utf-8 -*-
"""
MoneyPrinter Md Sadique Amin Enterprise Adapter
Upgraded from legacy single-script wrapper to delegate cleanly to
integrations.moneyprinter_enterprise (cloned & localized MoneyPrinterTurbo v1.3.11)
locked to final_photos/sadique_profile_permanent.jpg and 120 Hz Edge-TTS.
"""

from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from integrations.moneyprinter_enterprise import moneyprinter_enterprise


async def run_moneyprinter_md_sadique_amin_pipeline(
    prompt_command: str,
    language: str = "hinglish",
    aspect: str = "9:16",
):
    print("=" * 75)
    print("[MoneyPrinter-Md Sadique Amin Enterprise] Initiating Localized Pipeline")
    print(f"[*] Topic: {prompt_command} | Locale: {language} | Aspect: {aspect}")
    print("=" * 75)

    start_time = time.time()
    result = await moneyprinter_enterprise.synthesize_and_render(
        subject=prompt_command,
        language=language,
        aspect=aspect,
        output_filename="sadique_moneyprinter_test_reel.mp4",
    )
    elapsed = time.time() - start_time
    out_video = Path(result["video_path"])
    size_mb = out_video.stat().st_size / (1024 * 1024) if out_video.exists() else 0.0
    print(
        f"[+] Localized Render Complete: {out_video.name} "
        f"({size_mb:.2f} MB | {result['scene_count']} scenes | {elapsed:.2f}s)"
    )
    return str(out_video)


if __name__ == "__main__":
    asyncio.run(run_moneyprinter_md_sadique_amin_pipeline("Sarvam AI & Indian Multilingual Innovation"))
