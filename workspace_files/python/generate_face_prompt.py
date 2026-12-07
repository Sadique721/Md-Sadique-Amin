import argparse
import sys

def build_prompt(model="universal", age=24, beard="anchor", angle="frontal", attire="suit"):
    # Common Core Biometrics
    subject = "Md Sadique Amin"
    ethnicity = "24-year-old Indian male software engineer"
    if age == 18:
        ethnicity = "18-year-old youthful Indian male student"
    elif age == 20:
        ethnicity = "20-year-old Indian male tech prodigy"
    elif age == 22:
        ethnicity = "22-year-old Indian male software engineer"
    elif age == 25:
        ethnicity = "25-year-old senior Indian tech lead and architect"

    craniofacial = "Mesofacial lean athletic oval-rectangular face structure with sculpted high cheekbones and defined angular jawline (121-degree gonial angle, 0.74 fWHR)"
    eyes = "Striking, luminous light jade-green hazel irises with an intense, crisp jet-black limbal ring (#1A1D20) and bright white sclera, natural almond eye aperture with +3.8 degree positive canthal tilt"
    brows = "Thick, full, masculine jet-black arched eyebrows with natural feathery texture"
    nose = "Straight, refined nasal bridge with smooth natural tip and 98-degree nasolabial angle"
    mouth = "Calm, intelligent, confident expression with a subtle, warm, charismatic half-smile, defined Cupid's bow and natural warm roseate terracotta lips"
    complexion = "Radiant, fair glowing warm wheatish Indian skin tone (clean, youthful, glowing complexion with realistic skin micropores, ITA +26 deg)"
    hair = "Dense, high-volume textured jet-black quiff hair styled upward into a 5cm pompadour wave with neatly tapered sides"
    mole = "Small natural dark mole (#2A2421) at the base of the lower left neck near the clavicle"

    # Beard Logic
    beard_text = ""
    if beard == "clean":
        beard_text = "Clean-shaven face revealing sharp angular jawline and smooth chin structure"
    elif beard == "stubble":
        beard_text = "Neat 2mm designer stubble along the jawline and chin"
    elif beard == "anchor":
        beard_text = "Sculpted designer anchor beard 12mm long with razor-clean jawline chinstrap along mandible and cleanly shaved cheeks, neatly trimmed mustache hugging upper lip with subtle natural corner separation gap"
    elif beard == "full":
        beard_text = "Full natural extended Sunnah-length tapered black chin beard extending 45mm (1.8 inches) below the chin with natural bushy volume, neatly trimmed mustache sitting cleanly above upper lip with distinct separation gap"

    # Angle Logic
    angle_text = ""
    if angle == "frontal":
        angle_text = "Direct eye-level frontal orthogonal portrait (0 deg yaw), looking directly into the camera lens with bilateral facial symmetry"
    elif angle == "quarter_left":
        angle_text = "Three-quarter quarter turn facing slightly to the left (30 deg yaw), highlighting right jawline definition and left malar cheekbone contour"
    elif angle == "quarter_right":
        angle_text = "Three-quarter quarter turn facing slightly to the right (30 deg yaw), showing sharp left jawline, neck mole, and 3D nasal projection"
    elif angle == "profile_left":
        angle_text = "Side profile view facing left (75 deg yaw), exhibiting full nasal dorsum contour, 121-degree gonial jaw angle, and neck mole"
    elif angle == "profile_right":
        angle_text = "Side profile view facing right (75 deg yaw), exhibiting defined nasal tip projection, chin pogonion, and ear helix"
    elif angle == "high_angle":
        angle_text = "High-angle selfie perspective (+20 deg pitch downward), accentuating upward gaze, hazel eye luminescence, and voluminous quiff lift"

    # Attire & Scene Logic
    attire_text = ""
    if attire == "suit":
        attire_text = "Wearing a bespoke tailored black wool suit blazer with a crisp white formal dress shirt and slim dark tie, modern executive corporate office with soft background bokeh"
    elif attire == "cyberpunk":
        attire_text = "Futuristic cyberpunk aesthetic, wearing a matte black techwear collar jacket, illuminated by subtle green and cyan volumetric binary code hologram reflections, dark moody rain-slicked city bokeh"
    elif attire == "sherwani":
        attire_text = "Wearing an intricately embroidered royal ivory and gold silk imperial Sherwani with mandarin collar, warm ambient lighting of a heritage palace courtyard at golden hour"
    elif attire == "crewneck":
        attire_text = "Wearing a premium minimalist dark charcoal crewneck knit sweater, modern glass tech office with soft daylight"
    elif attire == "gym":
        attire_text = "Wearing a fitted dark athletic performance shirt, healthy post-workout glow, natural morning park trail background"

    # Build per Model
    if model.lower() in ["universal", "generic", "basic"]:
        prompt = (
            f"Ultra-photorealistic 8k portrait of {subject}, a {ethnicity}. "
            f"AUTHENTIC BIOMETRIC FACE SPECIFICATIONS: {craniofacial}. {eyes}. {brows}. {nose}. {mouth}. {complexion}. {hair}. "
            f"BEARD: {beard_text}. {mole}. PERSPECTIVE: {angle_text}. ATTIRE & ENVIRONMENT: {attire_text}. "
            f"Shot on 85mm portrait lens, f/1.8 aperture, natural diffused studio lighting, ultra-detailed skin texture, non-generic authentic likeness, masterpiece."
        )
        neg_prompt = "deformed, bad eyes, incorrect eye spacing, dark brown eyes, black irises, missing limbal ring, negative canthal tilt, cross-eyed, lazy eye, plastic skin, airbrushed, porcelain doll skin, CGI, 3D render, cartoon, anime, illustration, oversaturated, blurry, out of focus, distorted jawline, asymmetrical face, unibrow, patchy beard, missing beard, overgrown unkempt beard, wrong ethnicity, Caucasian features, East Asian features, duplicate, multiple people, watermark, signature, text, jpeg artifacts."
        return prompt, neg_prompt

    elif model.lower() == "flux":
        prompt = (
            f"RAW candid medium close-up portrait of [sadique_amin_v1], a {ethnicity} with fair, radiant, glowing warm wheatish skin tone (gora rang, ITA 26 deg). "
            f"Authentic facial likeness: {craniofacial}. {eyes}. {brows}. {nose}. {mouth}. {hair}. "
            f"{beard_text}. {mole}. {angle_text}. {attire_text}. "
            f"Shot on Hasselblad H6D-100c, 85mm f/1.8 lens, natural diffused lighting, realistic skin micropores, photorealistic 8k UHD."
        )
        return prompt, None

    elif model.lower() == "sdxl":
        prompt = (
            f"score_9, score_8_up, score_7_up, masterpiece, photo of [sadique_amin_v1], a {ethnicity}, authentic individual facial likeness, "
            f"{eyes}, {brows}, {nose}, {complexion}, {beard_text}, {hair}, {mole}, {angle_text}, {attire_text}, "
            f"natural skin pores, realistic subsurface scattering, 85mm portrait photography, soft natural lighting, ultra-detailed 8k."
        )
        neg_prompt = "score_6, score_5, score_4, (worst quality, low quality, normal quality:1.4), deformed, bad eyes, wrong eye color, dark brown eyes, cross-eyed, plastic skin, CGI, 3D render, cartoon, anime, unibrow, wrong ethnicity, duplicate."
        return prompt, neg_prompt

    elif model.lower() == "midjourney":
        prompt = (
            f"/imagine prompt: cinematic 8k portrait of {subject}, {ethnicity}, fair glowing wheatish skin, structured angular jaw, "
            f"almond eyes with luminous light jade-green hazel irises and black limbal ring, {beard_text}, high-volume quiff pompadour hair, "
            f"{mole}, {angle_text}, {attire_text}, natural lighting, Kodak Portra 400 aesthetic, ultra-sharp focus --ar 4:5 --iw 2.0 --stylize 100 --v 6.1"
        )
        return prompt, None

    return "Unknown model", None

def main():
    parser = argparse.ArgumentParser(description="Md Sadique Amin — Biometric Face Prompt Generator CLI")
    parser.add_argument("--model", choices=["universal", "flux", "sdxl", "midjourney"], default="universal", help="Target AI Model Architecture")
    parser.add_argument("--age", type=int, choices=[18, 20, 22, 24, 25], default=24, help="Target Chronological Age")
    parser.add_argument("--beard", choices=["clean", "stubble", "anchor", "full"], default="anchor", help="Facial Hair State")
    parser.add_argument("--angle", choices=["frontal", "quarter_left", "quarter_right", "profile_left", "profile_right", "high_angle"], default="frontal", help="Camera Angle")
    parser.add_argument("--attire", choices=["suit", "cyberpunk", "sherwani", "crewneck", "gym"], default="suit", help="Attire & Scene Aesthetic")

    args = parser.parse_args()
    prompt, neg = build_prompt(args.model, args.age, args.beard, args.angle, args.attire)

    print("\n" + "="*80)
    print(f"[BIOMETRICS] MD SADIQUE AMIN -- AUTONOMOUS BIOMETRIC PROMPT GENERATOR")
    print(f"Configuration: Model={args.model.upper()} | Age={args.age}yo | Beard={args.beard} | Angle={args.angle} | Attire={args.attire}")
    print("="*80 + "\n")
    print("POSITIVE PROMPT (Copy-Paste this into your AI):\n")
    print(prompt + "\n")
    if neg:
        print("-"*80)
        print("NEGATIVE PROMPT (Copy-Paste this into Negative box):\n")
        print(neg + "\n")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
