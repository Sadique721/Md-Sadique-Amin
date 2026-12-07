import asyncio
import os
import sys
from pathlib import Path
_REPO_ROOT = str(Path(__file__).resolve().parent.parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from engines.voice_synthesizer import synthesize_voice

SCRIPT = (
    "Hello everyone! Main hoon Md Sadique Amin. "
    "Welcome to my official software engineering, AI research, and biometric studio hub."
)


async def main():
    out = await synthesize_voice(SCRIPT, "sadique_official_intro.mp3", voice="hi-IN-MadhurNeural")
    print("[+] Synthesized:", out)


if __name__ == "__main__":
    asyncio.run(main())
