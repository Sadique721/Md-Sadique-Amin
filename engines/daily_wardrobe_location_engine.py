# -*- coding: utf-8 -*-
"""
Md Sadique Amin Master Menswear Wardrobe, Location & Festival Engine
====================================================================
Identity lock: 2026 weighted biometric master (fWHR 0.7423, #C09B8E skin,
bichromatic olive-hazel irises #8C6E4B/#6B7767, black wavy quiff #2B2932,
Dec 2026 tapered chin beard 20-30mm + faded cheeks 3-5mm, subtle lower-neck mole).
"""

import os
import sys
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from shared.calendar.festivals import festival_for

MODERN_FABRICS = [
    "Egyptian breathable cotton", "French pure linen", "structured merino wool",
    "fine Japanese twill", "handloom khadi cotton", "textured waffle knit",
    "technical stretch weave", "raw tussar silk"
]

MODERN_COLORS = [
    ("midnight royal navy", (0.95, 0.98, 1.05)),
    ("charcoal graphite", (0.97, 0.97, 1.00)),
    ("crisp ivory white", (1.03, 1.02, 0.99)),
    ("deep olive sage", (0.98, 1.03, 0.98)),
    ("matte obsidian black", (0.98, 0.98, 1.02)),
    ("slate cobalt", (0.95, 0.98, 1.04)),
    ("warm desert sand", (1.04, 1.02, 0.97)),
    ("deep burgundy", (1.03, 0.98, 0.99)),
]

MODERN_OUTFIT_STYLES = [
    "tailored single-breasted blazer over crisp matte white crewneck tee and tapered chinos",
    "structured Mandarin-collar linen button-down shirt with rolled cuffs and minimalist wristwatch",
    "contemporary khadi Nehru vest layered over crisp white oxford shirt",
    "fine-knit mock-neck sweater in minimalist architectural cut",
    "sleek matte technical overshirt layered over dark fitted crew neck",
    "classic festive embroidered kurta with clean collar placket",
    "tailored double-knit zip polo with structured collar",
    "smart minimalist monochrome suit jacket over fitted dark knit"
]

DIVERSE_LOCATIONS = [
    {
        "name": "Software Engineering & AI Lab (Ahmedabad)",
        "type": "technology",
        "place": "Minimalist glass engineering studio with dual ultrawide IDE monitors and cool rim light",
        "plate": "wfh_nook_day.jpg",
        "topic": "Java Microservices, Spring Boot & Agentic AI Systems",
        "temp": (0.98, 1.00, 1.04)
    },
    {
        "name": "Skyline Developer Terrace Lounge",
        "type": "skyline",
        "place": "Panoramic twilight city terrace with subtle glass reflections",
        "plate": "terrace_sunset.jpg",
        "topic": "Future of Distributed Computing & Career Engineering",
        "temp": (1.02, 0.99, 1.03)
    },
    {
        "name": "Minimalist Architecture Cafe Studio",
        "type": "lifestyle",
        "place": "Sunlit modern timber-and-glass coffee bar with warm morning key light",
        "plate": "cafe_indiranagar.jpg",
        "topic": "Founder Discipline & Deep Focus Work",
        "temp": (1.03, 1.01, 0.97)
    },
    {
        "name": "Heritage Courtyard Studio",
        "type": "cultural",
        "place": "Clean sandstone archway courtyard with warm natural golden hour illumination",
        "plate": "balcony_evening.jpg",
        "topic": "Indian Heritage, Tech Innovation & Cultural Roots",
        "temp": (1.04, 1.01, 0.96)
    }
]

MODERN_HAIR_STYLES = [
    "dense jet-black wavy textured quiff (4-5 cm front lift, tapered sides) with Dec 2026 groomed beard",
    "clean volume brushed-back wavy pompadour with crisp tapered temples and groomed chin beard",
]

SHOT_ARCHETYPES = [
    "Macro Close-Up Biometric Studio Portrait",
    "Medium Shot Engineering Studio Presenter",
    "Three-Quarter Editorial Portrait",
    "Natural Window-Lit Workstation Selfie"
]


def get_unique_daily_slots(date_obj=None):
    d = date_obj or datetime.now()
    fest = festival_for(d.date() if hasattr(d, "date") else d)
    slots = []
    for idx in range(1, 11):
        loc = DIVERSE_LOCATIONS[(d.toordinal() + idx) % len(DIVERSE_LOCATIONS)]
        col_name, col_rgb = MODERN_COLORS[(d.day + idx) % len(MODERN_COLORS)]
        fabric = MODERN_FABRICS[(d.month + idx) % len(MODERN_FABRICS)]
        outfit = MODERN_OUTFIT_STYLES[(d.toordinal() + idx * 3) % len(MODERN_OUTFIT_STYLES)]
        shot = SHOT_ARCHETYPES[idx % len(SHOT_ARCHETYPES)]
        hair = MODERN_HAIR_STYLES[idx % len(MODERN_HAIR_STYLES)]
        fest_note = f" | Special Theme: {fest['name']}" if fest else ""
        slots.append({
            "slot": idx,
            "location": loc["name"],
            "topic": loc["topic"] + fest_note,
            "wardrobe": f"{col_name} {fabric} — {outfit}",
            "hair": hair,
            "shot": shot,
            "prompt": (
                f"Photorealistic portrait of Md Sadique Amin, 24yo Indian male software engineer, "
                f"wearing {col_name} {fabric} {outfit}, {hair}, {loc['place']}, {shot}, 8K RAW DSLR"
            )
        })
    return slots
