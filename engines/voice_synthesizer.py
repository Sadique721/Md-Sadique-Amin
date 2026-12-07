"""
Md Sadique Amin Studio Voice Synthesizer Engine (Edge-TTS Male Mastering)
- English Male Voice: en-IN-PrabhatNeural
- Hindi/Hinglish Male Voice: hi-IN-MadhurNeural
- Target Vocal Presence: Natural Indian male baritone (~120 Hz)
"""

import os
import asyncio
import subprocess
import edge_tts
import imageio_ffmpeg

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "voice_output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

STUDIO_MASTERING_FILTER = (
    "highpass=f=75,"
    "equalizer=f=140:width_type=q:w=1.2:g=2.5,"
    "equalizer=f=600:width_type=q:w=1.6:g=-1.5,"
    "equalizer=f=3200:width_type=q:w=1.2:g=2.5,"
    "compand=attacks=0.02:decays=0.2:points=-80/-80|-45/-35|-24/-14|-10/-7|0/-3:gain=3.0,"
    "loudnorm=I=-14:LRA=7:TP=-1.5"
)


def humanize_speech_text(text: str) -> str:
    cleaned = text.replace(" — ", " ... ").replace("—", "... ")
    return " ".join(cleaned.split())


async def synthesize_voice(text: str, filename: str = "sadique_speech.mp3", voice: str = "hi-IN-MadhurNeural") -> str:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    raw_path = os.path.join(OUTPUT_DIR, f"raw_{filename}")
    out_path = os.path.join(OUTPUT_DIR, filename)
    clean_text = humanize_speech_text(text)

    comm = edge_tts.Communicate(clean_text, voice, rate="-2%", pitch="+0Hz")
    await comm.save(raw_path)

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y", "-i", raw_path,
        "-af", STUDIO_MASTERING_FILTER,
        "-ar", "44100", "-b:a", "192k", out_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(out_path):
        os.replace(raw_path, out_path)
    elif os.path.exists(raw_path):
        os.remove(raw_path)
    return out_path
