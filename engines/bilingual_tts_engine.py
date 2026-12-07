# -*- coding: utf-8 -*-
"""
Md Sadique Amin Bilingual Male TTS Engine (Edge-TTS)
- English: 'en-IN-PrabhatNeural'
- Hinglish / Hindi: 'hi-IN-MadhurNeural'
"""

import os
import sys
import asyncio
from typing import Dict, Any, Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

VOICE_ENGLISH = "en-IN-PrabhatNeural"
VOICE_HINGLISH = "hi-IN-MadhurNeural"
VOICE_ENGLISH_FALLBACK = "en-US-AndrewNeural"
VOICE_HINGLISH_FALLBACK = "hi-IN-MadhurNeural"


async def _synthesize_file_async(text: str, voice: str, output_path: str, fallback_voice: Optional[str] = None) -> bool:
    try:
        import edge_tts
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        tmp_path = output_path + ".tmp.mp3"
        try:
            comm = edge_tts.Communicate(text, voice, rate="-2%", pitch="+0Hz")
            await comm.save(tmp_path)
            if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 512:
                os.replace(tmp_path, output_path)
                return True
        except Exception:
            if fallback_voice and fallback_voice != voice:
                comm2 = edge_tts.Communicate(text, fallback_voice, rate="-2%", pitch="+0Hz")
                await comm2.save(tmp_path)
                if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 512:
                    os.replace(tmp_path, output_path)
                    return True
    except Exception:
        pass
    return False


def synthesize_slot_bilingual_audio(slot_id: int, cycle_date: str, script_en: str, script_hi: str, base_dir: Optional[str] = None) -> Dict[str, Any]:
    root = base_dir or os.path.join(PROJECT_ROOT, "audio", cycle_date)
    os.makedirs(root, exist_ok=True)
    path_en = os.path.join(root, f"slot_{slot_id:02d}_en.mp3")
    path_hi = os.path.join(root, f"slot_{slot_id:02d}_hi.mp3")

    if os.path.exists(path_en) and os.path.getsize(path_en) > 512 and os.path.exists(path_hi) and os.path.getsize(path_hi) > 512:
        return {"tts_path_en": path_en, "tts_path_hi": path_hi, "en_ready": True, "hi_ready": True}

    async def _run_both():
        ok_en = await _synthesize_file_async(script_en, VOICE_ENGLISH, path_en, VOICE_ENGLISH_FALLBACK)
        ok_hi = await _synthesize_file_async(script_hi, VOICE_HINGLISH, path_hi, VOICE_HINGLISH_FALLBACK)
        return ok_en, ok_hi

    try:
        try:
            loop = asyncio.get_running_loop()
            ok_en, ok_hi = False, False
        except RuntimeError:
            ok_en, ok_hi = asyncio.run(_run_both())
    except Exception:
        ok_en, ok_hi = False, False

    return {
        "tts_path_en": path_en if ok_en else "",
        "tts_path_hi": path_hi if ok_hi else "",
        "en_ready": bool(ok_en),
        "hi_ready": bool(ok_hi),
    }
