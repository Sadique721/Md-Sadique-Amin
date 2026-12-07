import os
from engines.neural_talking_avatar_engine import generate_sadique_talking_reel

IMG = os.path.join("final_face_references", "dec07_frontal_neutral_IMG20261207101248.jpg")
AUD = os.path.join("voice_output", "sadique_official_intro.mp3")

if __name__ == "__main__":
    if os.path.exists(IMG) and os.path.exists(AUD):
        print("[+] Rendered:", generate_sadique_talking_reel(IMG, AUD, "sadique_official_intro_reel.mp4"))
    else:
        print("[!] Run generate_sadique_voice.py first so audio exists:", AUD)
