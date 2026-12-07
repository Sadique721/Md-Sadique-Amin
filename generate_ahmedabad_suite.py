import os
import shutil
import json
from pathlib import Path

BASE_DIR = Path(r"D:\current using file\Mine\Md Sadique Amin")
AHMEDABAD_DIR = BASE_DIR / "ahmedabad_portraits"
SINGLE_DIR = BASE_DIR / "my_single_photos"
REF_DIR = BASE_DIR / "scratch" / "current_2026_face_references"

AHMEDABAD_DIR.mkdir(parents=True, exist_ok=True)
SINGLE_DIR.mkdir(parents=True, exist_ok=True)

# Master Landmark Configurations for Md Sadique Amin Signature Suite
LANDMARK_SPECS = [
    {
        "id": "09",
        "name": "amin_adalaj_stepwell",
        "filename": "09_amin_adalaj_stepwell_true_face.jpg",
        "location": "Adalaj Stepwell (Rani Rudabai Stepwell), Ahmedabad",
        "prompt": (
            "A crisp, ultra-high-definition professional portrait of 24-year-old Indian software engineer "
            "Md Sadique Amin, maintaining 100% exact facial likeness, bone structure, and facial geometry "
            "from the reference images (amin_wa_ref_1, amin_wa_ref_0, and 08_amin_true_face_structure_fixed_atal_bridge). "
            "Face structure: authentic lean masculine oval-rectangular face shape with sculpted cheekbones and defined jawline "
            "tapering naturally to the chin (not bloated, not round). Realistic eye color: deep warm dark espresso brown / obsidian black "
            "irises with sharp dark limbal rings and bright clear whites, natural almond eye shape with well-defined upwardly arched black eyebrows. "
            "Straight nasal bridge with rounded tip, defined philtrum, and natural masculine lips. Neatly groomed 2-3mm short boxed black beard "
            "and trimmed mustache. Dense, voluminous jet-black textured quiff hair with clean tapered sides. Fair, radiant, glowing warm "
            "wheatish complexion (gora rang) with clean, bright portrait lighting. Wearing his signature outfit: tailored dark navy-blue textured "
            "blazer jacket over a fitted black crew-neck t-shirt, charcoal trousers, and a stainless steel wristwatch on his left wrist. "
            "Confidently standing inside the historic, architectural wonder Adalaj Stepwell (Rani Rudabai Stepwell) near Ahmedabad, with multi-level "
            "ornate carved sandstone pillars, intricate geometric Solanki arches, and warm natural sunlight filtering down through the open shafts "
            "into the tranquil heritage stepwell. 85mm prime portrait photography, f/2.0 shallow depth of field, sharp focus on eyes and face, photorealistic 8k UHD."
        )
    },
    {
        "id": "10",
        "name": "amin_sabarmati_ashram",
        "filename": "10_amin_sabarmati_ashram_true_face.jpg",
        "location": "Sabarmati Ashram (Hriday Kunj Heritage), Ahmedabad",
        "prompt": (
            "A crisp, ultra-high-definition professional portrait of 24-year-old Indian software engineer "
            "Md Sadique Amin, maintaining 100% exact facial likeness, bone structure, and facial geometry "
            "from the reference images. Face structure: authentic lean masculine oval-rectangular contour with sculpted cheekbones and defined angular jawline. "
            "Eyes: deep warm obsidian black / dark espresso brown irises with clean dark limbal ring and bright sclera, natural almond shape, arched black eyebrows. "
            "Facial hair: groomed 2-3mm short boxed black beard and trimmed mustache matching real WhatsApp photos. Hair: thick textured jet-black quiff. "
            "Skin: fair, glowing, radiant warm wheatish complexion under soft morning natural sunlight. "
            "Wearing the exact signature attire: tailored dark navy-blue textured blazer jacket over a fitted black crew-neck t-shirt, charcoal trousers, and stainless steel wristwatch. "
            "Standing serenely in the peaceful heritage courtyard of Sabarmati Ashram (Hriday Kunj) along the riverfront, with historic whitewashed verandas, "
            "terracotta tiled roofs, tranquil green neem trees, and gentle golden morning daylight. 85mm portrait lens, f/2.0 aperture, photorealistic 8k UHD."
        )
    },
    {
        "id": "11",
        "name": "amin_sidi_saiyyed_mosque",
        "filename": "11_amin_sidi_saiyyed_jali_true_face.jpg",
        "location": "Sidi Saiyyed Mosque (The Tree of Life Jali), Ahmedabad",
        "prompt": (
            "A crisp, ultra-high-definition professional portrait of 24-year-old Indian software engineer "
            "Md Sadique Amin, maintaining 100% exact facial likeness, bone structure, and facial geometry "
            "from the reference images. Face structure: lean masculine oval-rectangular bone structure, sculpted cheekbones, defined tapered jawline. "
            "Eyes: authentic deep obsidian black / dark espresso brown irises, natural almond eye shape, arched black eyebrows. "
            "Beard: neatly trimmed 2-3mm short boxed black beard and mustache. Hair: dense jet-black brush-up quiff with clean tapered sides. "
            "Complexion: naturally fair, glowing, bright skin tone with clean daylight illumination, no dark shadows. "
            "Wearing his signature outfit: tailored dark navy-blue textured blazer over a black crew-neck t-shirt, charcoal trousers, and silver watch. "
            "Posing gracefully beside the world-famous iconic stone lattice screen 'Tree of Life' (Sidi Saiyyed Jali) in Ahmedabad, with intricate carved "
            "marble tracery window arches and soft warm sunlight creating delicate architectural silhouettes in the background. 85mm f/2.0 portrait photography, 8k UHD."
        )
    },
    {
        "id": "12",
        "name": "amin_kankaria_lakefront",
        "filename": "12_amin_kankaria_lakefront_true_face.jpg",
        "location": "Kankaria Lakefront & Nagina Wadi, Ahmedabad",
        "prompt": (
            "A crisp, ultra-high-definition professional portrait of 24-year-old Indian software engineer "
            "Md Sadique Amin, maintaining 100% exact facial likeness, bone structure, and facial geometry "
            "from the reference images. Face structure: authentic lean masculine oval-rectangular face shape with sculpted high cheekbones and defined jawline. "
            "Eyes: deep espresso brown / obsidian black irises, natural almond shape with positive canthal tilt, dark arched eyebrows. "
            "Beard: groomed 2-3mm short boxed black beard and mustache. Hair: voluminous textured black wavy quiff. "
            "Skin: fair, radiant, luminous warm wheatish complexion under bright open daytime sunlight. "
            "Wearing his signature outfit: tailored dark navy-blue textured blazer over a black crew-neck t-shirt, charcoal trousers, and stainless steel wristwatch. "
            "Standing confidently on the scenic paved pedestrian promenade of Kankaria Lakefront in Ahmedabad, with the sparkling circular lake, illuminated Nagina Wadi "
            "island garden palace in the soft background, palm trees, and clear blue sky. 85mm prime lens, f/2.0 aperture, photorealistic 8k UHD."
        )
    },
    {
        "id": "13",
        "name": "amin_narendra_modi_stadium",
        "filename": "13_amin_narendra_modi_stadium_true_face.jpg",
        "location": "Narendra Modi Stadium (Motera), Ahmedabad",
        "prompt": (
            "A crisp, ultra-high-definition professional portrait of 24-year-old Indian software engineer "
            "Md Sadique Amin, maintaining 100% exact facial likeness, bone structure, and facial geometry "
            "from the reference images. Face structure: lean masculine oval-rectangular face shape with sculpted cheekbones and defined jawline. "
            "Eyes: deep warm dark espresso brown / obsidian black irises, dark limbal ring, bright white sclera, natural almond eye shape. "
            "Beard: 2-3mm groomed short boxed black beard and trimmed mustache. Hair: thick textured black quiff with tapered sides. "
            "Skin: fair, glowing, radiant complexion under flattering evening blue-hour key lighting, zero dark muddy shadows. "
            "Wearing his signature outfit: tailored dark navy-blue textured blazer over a black crew-neck t-shirt, charcoal trousers, and silver wristwatch. "
            "Standing on the grand modern VIP concourse overlooking the illuminated Narendra Modi Stadium (Motera) in Ahmedabad, with glowing architectural canopy "
            "and twilight stadium lights softly blurred in cinematic background bokeh. 85mm portrait photography, f/1.8 shallow depth of field, 8k UHD."
        )
    }
]

def print_status():
    print("=" * 70)
    print("MD SADIQUE AMIN — AHMEDABAD LANDMARK MASTER PORTRAIT SUITE")
    print("=" * 70)
    existing_ahmedabad = [f.name for f in AHMEDABAD_DIR.iterdir()]
    print(f"Files currently in ahmedabad_portraits ({len(existing_ahmedabad)}):")
    for f in sorted(existing_ahmedabad):
        print(f"  - {f}")
    print("\nPlanned Suite Status:")
    for spec in LANDMARK_SPECS:
        status = "EXISTS" if (AHMEDABAD_DIR / spec["filename"]).exists() else "QUEUED (Pending Generation)"
        print(f"  [{spec['id']}] {spec['location']}: {status}")

if __name__ == "__main__":
    print_status()
