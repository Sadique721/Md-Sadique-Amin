# 🧬 MD SADIQUE AMIN — FINAL MASTER FACE BIOMETRIC SPECIFICATION (V2 DEC-2026 FRONTAL-CORRECTED EDITION)

> **Version:** `5.2.0-DEC07-FINAL-POLISHED-2026`  
> **Updated:** `2026-12-07` | **Subject UID:** `MSA-BIO-721-IND-20020305`  
> **Devices Audited:** OPPO A78 5G (`WS9X6LLJXW7H7TFQ`, USB ADB) + Windows 11 Laptop  
> **Corpus Audited:** `8,375` candidate images -> **`1,105` unique verified real photos** (`88%` weighted Current 2026: Dec `40%`, Nov `30%`, Aug–Oct `18%`, Historical `12%`)

---

## 1. Forensic Drift Audit: Why Gemini Images #1 & #2 Drifted From Real Face

Quantitative YuNet + SFace measurement comparing your **2 generated Gemini images** against your **real December 7, 2026 frontal selfies** (`dec07_frontal_neutral` & `dec07_frontal_smile`):

| Metric / Feature (`IPD` = Inter-Pupillary Distance Yardstick) | Real Dec 7 Face | Gemini Image 1 (`GEN_1`) | Root Cause & Exact Fix Applied |
| :--- | :--- | :--- | :--- |
| **SFace Cosine Identity Match** | **`0.7230 – 0.8531`** | **`0.1501` (`GEN_2: 0.2144`)** | Previous buzzwords (`0.74 fWHR`, `"sculpted cheekbones"`, `"crisp 121° jaw"`) made Gemini morph a narrow fashion model instead of copying your real bone structure. |
| **Skin Colorimetry & Eye Color** | `#CAA195–#C59B8F`, olive-hazel iris | **`#E9B9A0`**, olive-hazel iris | **Image 1 got your bright neutral wheatish skin color & olive-hazel iris right** (`GEN_2` had too warm/orange tan). |
| **Face Height / IPD Ratio** | **`2.12 – 2.41` (`fWHR 0.826 – 0.870`)** | **`2.933` (`+30%` too tall!)** | Generated face stretched vertically into a gaunt tall rectangle with hollow cheeks. Fixed to **balanced natural oval fullness with healthy soft rounded cheeks**. |
| **Eye Line -> Nose Tip (`Eye->Nose / IPD`)** | **`0.711 – 0.753`** | **`0.617` (`-16%` too short!)** | Real nose is **longer, medium-width across bridge, ending in a softly rounded full tip** (`GEN_1` drew a short pinched pin-nose). |
| **Nose Tip -> Mouth (`Philtrum / IPD`)** | **`0.412 – 0.444`** *(compact)* | **`0.507` (`+18%` too long!)** | Stretched upper lip in `GEN_1`. Restored **compact balanced philtrum (`1.71x` shorter than eye-to-nose length)**. |
| **Mouth Width & Lip Shape** | **`0.84 – 0.86 IPD` (`0.433–0.453 W`)** | **`0.846 IPD` (`0.378 W`, pointy Cupid bow)** | Real mouth is **proportionally wider across lower face with a gentler flatter upper-lip curve** (`GEN_1` made tiny pouty Vogue lips). |
| **Eyebrows** | Thick, naturally soft-curved dome arch, clean **~2.2 cm center gap** | Razor-threaded angular V-brows pinched `5 mm` together | Removed "chiseled/arched runway" drift; locked natural feathery gap. |
| **Chin Beard (`Mouth -> Beard End / IPD`)** | **`1.18 – 1.32`** *(full rounded U-beard extending below chin)* | **`0.972`** *(short 8 mm pointy V-stubble)* | `GEN_1` stripped the bottom 25–30 mm beard and isolated the soul patch on bare chin skin. Restored **full rounded Dec 2026 chin beard extending 25–30 mm below jaw + blended broad soul patch + softer un-carved cheek fade**. |
| **Hair Volume Height** | Compact **`~2.5–3.0 cm`** soft textured wave | Giant **`1.09 IPD`** towering 6–7 cm pompadour | Replaced `"4-5 cm lift"` with **compact natural 2.5–3.0 cm textured wavy crown**. |
| **Neck Crop & Mole Position** | Small dark mole above **viewer's left clavicle**; clothed neckline | Exposed naked shirtless shoulders (`GEN_2` centered mole) | Anchored small mole on **viewer's left lower neck base**, cropped cleanly at base of neck (no wide shirtless shoulder span). |

---

## 2. Authoritative Corrected Ground-Truth Profile (`final_face_biometrics_2026.json` `v5.1.0`)

- **True Frontal Proportions (IPD = 1.000):** `Face Width = 1.84 – 1.99 IPD` (`IPD/Width 0.503 – 0.543`), `Face Height = 2.12 – 2.41 IPD` (`fWHR 0.826 – 0.870`), `Eye->Nose = 0.71 – 0.75 IPD`, `Nose->Mouth = 0.41 – 0.44 IPD` (`Nose / Philtrum = 1.71x`), `Mouth Width = 0.84 – 0.86 IPD` (`0.433 – 0.453 Face Width`), `Mouth->Beard Bottom = 1.18 – 1.32 IPD`.
- **Ocular Iris Pigment:** Bichromatic Light Olive-Hazel (`#8C6E4B` inner amber starburst -> `#6B7767` muted olive-sage outer iris + `#222624` dark charcoal limbal ring), clear sclera, `+3.5°` almond aperture.
- **Skin & Micropores:** Fair/light neutral warm wheatish Indian complexion matching Reference Image #1's brightness (`#C09B8E–#E9B9A0` under diffused studio softbox), visible authentic natural dermal pores & skin texture.
- **Primary Reference Set (`final_face_references/`):**
  1. `dec07_frontal_smile_IMG20261207101239.jpg`
  2. `dec07_frontal_neutral_IMG20261207101248.jpg`
  3. `nov28_daylight_eyes_IMG20261128092713.jpg`

---

## 3. Direct Google Gemini Image Create (`gemini.google.com`) Copy-Paste Prompt Pack (V2 Fixed)

### Upload These Exact 3 Photos (Never Mix Older/Generated Photos in Fresh Run)
1. [dec07_frontal_neutral_IMG20261207101248.jpg](file:///d:/current%20using%20file/Mine/Md%20Sadique%20Amin/final_face_references/dec07_frontal_neutral_IMG20261207101248.jpg) *(PRIMARY: Exact skull shape, cheek fullness, nose width/tip, wider gentle lips, compact ~2.5–3 cm wavy hair, full rounded Dec 2026 lower beard, viewer-left neck mole)*
2. [dec07_frontal_smile_IMG20261207101239.jpg](file:///d:/current%20using%20file/Mine/Md%20Sadique%20Amin/final_face_references/dec07_frontal_smile_IMG20261207101239.jpg) *(SECONDARY: Real ear shape, soft mid-cheek volume, mustache-to-beard transition)*
3. [nov28_daylight_eyes_IMG20261128092713.jpg](file:///d:/current%20using%20file/Mine/Md%20Sadique%20Amin/final_face_references/nov28_daylight_eyes_IMG20261128092713.jpg) *(EYE REFERENCE ONLY: Natural daylight bichromatic olive-hazel iris color & natural unplucked brow hair texture)*

---

### Prompt A — Fresh Generation V2 *(Use With the 3 Photos Above — Strict Anti-Model-Morphing Lock)*
```text
Generate a square 1:1 ultra-photorealistic macro close-up biometric studio portrait of the EXACT real Indian man shown in uploaded Photo 1 and Photo 2 (December 7 photos), rendered with clean diffused studio lighting on a flat neutral light-gray backdrop (#CCCCCC).

CRITICAL IDENTITY RULE (DO NOT BEAUTIFY OR TURN HIM INTO A MODEL):
- Copy 100% of his real unedited craniofacial bone structure, facial proportions, nose, mouth, hair volume, and beard directly from Photo 1 and Photo 2. Do NOT carve sunken model cheekbones, do NOT slim his cheeks, do NOT give him a pointy V-jaw, do NOT shrink or pinch his nose, do NOT enlarge or pout his lips, and do NOT give him a tall towering barber pompadour.

EXACT ANATOMY TO PRESERVE FROM PHOTO 1 & PHOTO 2:
- Face Proportion & Cheeks: Natural balanced oval-full Indian male face (wider balanced mid-face, healthy soft rounded lower cheeks and gentle malar fullness—NO hollow buccal-fat cheeks). Symmetrical eye-level camera angle (0 deg yaw, 0 deg pitch) looking directly into the lens.
- Forehead & Hair: Compact-to-medium balanced forehead slightly wider at temples; dense jet-black wavy hair (#2B2932) at compact natural height (~2.5-3.0 cm volume pushed gently up and to the side just like Photo 1, cleanly tapered sides—NOT a giant tall 6 cm pompadour tower).
- Eyebrows & Eyes: Thick, natural, gently rounded-arch dark charcoal eyebrows separated by a clean natural ~2 cm gap above the nose bridge (NOT razor-sharp V-angled brows squeezed together). Copy the exact bichromatic light olive-hazel iris color from Photo 3 (#8C6E4B warm amber-hazel inner ring fading to #6B7767 muted olive outer iris with dark charcoal limbal ring #222624), set slightly wider apart naturally just like Photo 1, bright clear sclera with soft diffused square studio softbox catchlight.
- Nose & Philtrum: Keep his REAL longer, medium-width natural Indian nasal bridge descending smoothly into a softly rounded, gently full nasal tip exactly like Photo 1 (NOT a short narrow pointed pin-nose). Keep his compact natural philtrum space between nose and upper lip.
- Mouth & Expression: Wider, relaxed natural mouth matching Photo 1 (wider gentle upper-lip curve without a sharp exaggerated Cupid's-bow pout, naturally full muted rose lips #AE776F in a calm subtle warm closed-lip resting expression).
- Dec 2026 Beard (EXACT MATCH TO PHOTO 1): Full, thick, naturally rounded U-shaped black beard extending visibly 25-30 mm BELOW his lower chin/jawline, with a broad dark soul patch blending naturally downward into the chin beard (do NOT isolate a tiny triangle soul patch or trim down to short 8mm designer stubble), natural fuller beard density tapering smoothly upward along the cheeks (6-8 mm soft cheek edge rather than harsh razor-painted lines), and natural dark mustache hugging the upper lip.
- Skin & Lower-Neck Beauty Mark ('Til'): Noticeably fair, bright, clear neutral warm wheatish complexion (#E9B9A0 under clean diffused studio softbox light, clean clear surface without blotchy tan or muddy spots), subtle fine natural adult pores with zero airbrushing. Place ONLY a tiny, completely FLAT 1.5mm pinhead light-brown beauty mark ('til', completely flush flat against skin, strictly ZERO protruding 3D bump or wart/massa) low on the viewer's LEFT neck base/upper clavicle area—keep the right jawline and upper neck 100% smooth and clean.

STUDIO FRAMING:
- Tight canonical 1:1 macro close-up crop with ~4% clean light-gray breathing room above the hair crown down to the base of the neck and subtle clean dark crew-neck collar edge so shoulders do not appear bare shirtless. Shot on 105mm macro portrait lens, f/4, even flat softbox studio lighting, #CCCCCC backdrop, RAW unretouched photograph.
```

---

### Prompt B — Direct 1-Step Fix Prompt *(Upload Your Generated Image 1 + Real Photo 1 `dec07_frontal_neutral` Side-by-Side)*
> Use this when replying directly in Gemini if you want to keep Image 1's exact skin lighting & eye color while snapping ONLY the structure, nose, hair, brows, lips & beard onto your real face:

```text
Keep the exact skin color tone, diffused #CCCCCC studio lighting, real skin pore texture, neck mole placement, and bichromatic light olive-hazel eye color from Image 1 (the studio portrait), ONLY reshape the entire facial anatomy and hair/beard to match 100% identically with Image 2 (my real December 7 selfie):
1. Widen the face slightly and restore healthy natural rounded cheek fullness (remove hollow sucked-in model cheeks and elongated face height).
2. Lower the top hair volume by ~40% to match Image 2's compact natural 2.5-3 cm wavy hairstyle instead of the tall puffy pompadour.
3. Adjust eyebrows to Image 2's slightly rounder, softer-edged thicker brows with a natural wider gap between them above the nose.
4. Change the nose to Image 2's longer natural medium-width Indian nasal bridge and softly rounded full tip, and shorten the stretched upper-lip philtrum gap so nose-to-mouth spacing matches Image 2.
5. Make the mouth slightly wider with Image 2's flatter gentler upper-lip shape instead of sharp Cupid's-bow model lips.
6. Replace the short stubble with Image 2's fuller, longer, softly rounded black beard extending deeper below the chin with natural soft cheek sides and a fuller blended soul patch.
7. Tighten the bottom crop slightly so wide naked shirtless shoulders are not visible. Keep natural RAW macro DSLR realism.
```

---

### Prompt C — Universal Text-Only Corrected Biometric Anchor (`gemini-3.1-flash-image` / Fallback)
```text
Ultra-photorealistic 1:1 macro close-up frontal studio portrait of Md Sadique Amin, a 24-year-old Indian male software engineer, plain neutral light-gray studio backdrop (#CCCCCC), even diffused softbox lighting. Balanced natural rounded-oval Indian male face (frontal width-to-height ratio ~0.85, IPD-to-width ~0.52, natural healthy soft cheek fullness, NO gaunt hollow cheeks or elongated sharp model chin). Compact-to-medium forehead with dense jet-black wavy textured hair (#2B2932) at modest ~2.5-3 cm natural volume (relaxed slight wave, tapered sides—no tall pompadour). Thick natural dark charcoal eyebrows with gentle rounded arch and ~2 cm center gap. Natural bichromatic light olive-hazel eyes (#8C6E4B amber-hazel inner ring, #6B7767 olive-sage outer iris, #222624 dark limbal ring, clear sclera, square studio catchlight, +3.5 deg tilt) looking straight into camera. Medium-width straight Indian nasal bridge descending to a softly rounded natural tip (eye-to-nose ~0.73 IPD) above a compact philtrum (~0.43 IPD). Wide relaxed natural mouth (~0.85 IPD) with gentle flatter upper-lip curve and naturally full muted rose lips (#AE776F) in a calm warm closed expression. Full natural Dec 2026 rounded U-shaped black beard extending 25-30 mm visibly below the chin (~1.25 IPD below mouth) with natural 6-8 mm tapered cheeks, blended dark soul patch, and natural mustache. Light-fair clear neutral warm wheatish skin (#E9B9A0 illuminated brightly like diffused softbox daylight, clean unblemished clarity with subtle fine adult pores, zero muddy tan), tiny completely flat 1.5mm pinhead brown beauty spot ('til', flush with skin, zero raised bump) low on viewer-left neck base, ~4% top headroom above hair crown, subtle minimal dark collar edge at bottom border. Shot on 105mm macro lens, f/4, unretouched RAW studio photography.
```
