# -*- coding: utf-8 -*-
"""
Md Sadique Amin Dynamic Menswear Wardrobe, Setting & Visual Composition Engine
===============================================================================
Anti-repetition 30-day menswear & studio environment synthesizer tailored exclusively
for Md Sadique Amin (24-year-old Indian male Software Engineer & Tech Creator).
Matches exact 32-field packager & production_ledger_db schema.
"""

import os
import sys
import random
import hashlib
from typing import Dict, Any

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from engines.production_ledger_db import ledger_db

GARMENTS = {
    "FORMAL": [
        "tailored blazer over crisp matte white tee",
        "structured bandhgala jacket over tailored trousers",
        "crisp button-down oxford shirt with rolled cuffs",
        "classic navy single-breasted suit with monochrome pocket square"
    ],
    "INDO_WESTERN": [
        "short khadi Nehru jacket over crisp white cotton shirt",
        "structured Mandarin-collar linen shirt over slim chinos",
        "handloom textured cotton overshirt with tailored trousers",
        "minimalist black placket kurta with straight trousers"
    ],
    "TRADITIONAL": [
        "embroidered chikankari kurta with fitted pajama",
        "deep midnight-blue raw silk kurta with antique buttons",
        "warm sand handloom cotton kurta",
        "classic festive trimmed cotton kurta"
    ],
    "SMART_CASUAL": [
        "tailored overshirt layered over fitted dark crewneck",
        "fine-knit mock-neck pullover",
        "breathable linen polo shirt",
        "minimalist denim overshirt over charcoal tee"
    ],
    "ATHLEISURE": [
        "technical zip-neck athletic jacket",
        "minimalist moisture-wicking performance tee",
        "structured track jacket with subtle piping",
        "breathable activewear hoodie"
    ]
}

COLORS = [
    "midnight-navy", "ivory-white", "charcoal-grey", "olive-green", "matte-black",
    "slate-blue", "warm-sand", "deep-burgundy", "steel-grey", "graphite"
]

FABRICS = [
    "pure linen", "Egyptian cotton", "structured wool-blend", "breathable pima cotton",
    "khadi cotton", "fine merino knit", "twill weave"
]

PATTERNS = [
    "clean monochrome solid", "subtle tonal micro-check", "fine pinstripes",
    "minimalist placket weave", "tone-on-tone knit texture"
]

ACCESSORIES = [
    "matte titanium chronograph watch", "minimalist brushed steel bracelet",
    "modern matte-black spectacles", "sleek obsidian ring", "clean leather strap timepiece"
]

BACKGROUND_POOLS = {
    "TECH": [
        {
            "location_type": "Software Engineering Studio",
            "environment": "Indoor",
            "architecture": "Minimalist industrial loft with dark acoustic paneling",
            "props": "Dual curved monitors displaying Java Spring Boot & Python AI pipelines, mechanical keyboard",
            "lighting": "Cool cyan edge light balanced with warm desk key light",
            "depth": "Clean soft bokeh over dual-monitor engineering desk"
        },
        {
            "location_type": "AI Architecture Podcast Corner",
            "environment": "Indoor",
            "architecture": "Dark slate acoustic wall with subtle warm LED strips",
            "props": "Dynamic condenser broadcast microphone on boom arm, laptop stand",
            "lighting": "Cinematic key light at 45 degrees with crisp rim highlight",
            "depth": "Shallow editorial bokeh in background"
        }
    ],
    "CIVIC_NATIONAL": [
        {
            "location_type": "Modern Civic Briefing Studio",
            "environment": "Indoor",
            "architecture": "Clean neutral studio with soft frosted architectural glass",
            "props": "Minimalist glass lectern and subtle ambient screen glow",
            "lighting": "Even 5600K broadcast key light",
            "depth": "Smooth softly out-of-focus studio background"
        }
    ],
    "SPORTS": [
        {
            "location_type": "Outdoor Fitness Track & Park",
            "environment": "Outdoor",
            "architecture": "Modern landscaped athletic walkway with morning foliage",
            "props": "Clean running track perimeter",
            "lighting": "Crisp morning daylight with natural catchlights",
            "depth": "Deep natural park bokeh"
        }
    ],
    "BUSINESS": [
        {
            "location_type": "Modern Tech Executive Lounge",
            "environment": "Indoor",
            "architecture": "Contemporary oak-and-glass skyline office",
            "props": "Laptop workstation, espresso cup, financial analytics display",
            "lighting": "Soft natural window sidelight",
            "depth": "Skyline glass background bokeh"
        }
    ],
    "CULTURE": [
        {
            "location_type": "Heritage Sandstone Courtyard",
            "environment": "Outdoor Courtyard",
            "architecture": "Classical Indian sandstone arches with warm stone colonnade",
            "props": "Minimalist carved planters and warm ambient lanterns",
            "lighting": "Soft golden-hour sunlight with natural catchlights",
            "depth": "Architectural perspective bokeh"
        }
    ],
    "SPACE": [
        {
            "location_type": "Aerospace Data Command Bay",
            "environment": "Indoor",
            "architecture": "Minimalist observatory control gallery",
            "props": "Live telemetry trajectory screens",
            "lighting": "Deep cobalt accent light with crisp key fill",
            "depth": "Soft ambient command-room bokeh"
        }
    ],
    "WELLNESS": [
        {
            "location_type": "Sunlit Minimalist Study",
            "environment": "Indoor",
            "architecture": "Warm timber study overlooking green garden terrace",
            "props": "Clean oak desk, houseplant, morning sunlight",
            "lighting": "Soft warm daylight",
            "depth": "Garden foliage bokeh"
        }
    ],
    "ENTERTAINMENT": [
        {
            "location_type": "Creator Production Lounge",
            "environment": "Indoor",
            "architecture": "Modern dark charcoal studio with practical warm neon strips",
            "props": "Creator desk setup with studio camera rig",
            "lighting": "Balanced studio softbox key light",
            "depth": "Creamy studio background bokeh"
        }
    ]
}

SHOT_SIZES = ["Medium close-up", "Medium shot", "Waist-up portrait"]
CAMERA_ANGLES = ["Direct eye-level", "Slight low angle showing poise", "Subtle three-quarter eye-level"]
CAMERA_MOVEMENTS = ["Slow fluid push-in", "Gentle smooth lateral drift", "Static locked-off telephoto framing"]


class DynamicWardrobeEngine:
    """Intelligently generates and validates menswear wardrobe, setting and visual composition."""

    def __init__(self, db=None):
        self.db = db or ledger_db

    def generate_slot_look(self, slot_id: int, pillar: str, cycle_date: str, max_retries: int = 15) -> Dict[str, Any]:
        if "Technology" in pillar or "Developer" in pillar or "AI" in pillar:
            genre = random.choice(["FORMAL", "SMART_CASUAL"])
            bg_key = "TECH"
        elif "Cricket" in pillar or "Sports" in pillar:
            genre = "ATHLEISURE"
            bg_key = "SPORTS"
        elif "Economy" in pillar or "Startup" in pillar or "Finance" in pillar:
            genre = "FORMAL"
            bg_key = "BUSINESS"
        elif "Culture" in pillar or "Heritage" in pillar:
            genre = random.choice(["TRADITIONAL", "INDO_WESTERN"])
            bg_key = "CULTURE"
        elif "Bollywood" in pillar or "Entertainment" in pillar or "Comedy" in pillar or "TV" in pillar or "Bigg Boss" in pillar:
            genre = random.choice(["SMART_CASUAL", "INDO_WESTERN"])
            bg_key = "ENTERTAINMENT"
        elif "ISRO" in pillar or "Space" in pillar:
            genre = random.choice(["FORMAL", "INDO_WESTERN"])
            bg_key = "SPACE"
        elif "Health" in pillar or "Wellness" in pillar:
            genre = random.choice(["ATHLEISURE", "SMART_CASUAL"])
            bg_key = "WELLNESS"
        else:
            genre = random.choice(["INDO_WESTERN", "FORMAL", "SMART_CASUAL"])
            bg_key = "CIVIC_NATIONAL"

        for attempt in range(max_retries):
            garment = random.choice(GARMENTS[genre])
            color = random.choice(COLORS)
            fabric = random.choice(FABRICS)
            pattern = random.choice(PATTERNS)
            acc = random.choice(ACCESSORIES)

            w_desc = f"{color.replace('-', ' ').title()} {fabric} {garment} featuring {pattern}, complemented by {acc}"
            is_w_rep, _ = self.db.is_wardrobe_repeated(w_desc, pillar=pillar, window_days=30)
            if is_w_rep and attempt < max_retries - 1:
                continue

            bg_options = BACKGROUND_POOLS.get(bg_key, BACKGROUND_POOLS["TECH"])
            bg_base = random.choice(bg_options)
            s_desc = f"{bg_base['location_type']} in {bg_base['architecture']}, featuring {bg_base['props']}. {bg_base['lighting']} with {bg_base['depth']}"

            is_s_rep, _ = self.db.is_setting_repeated(s_desc, pillar=pillar, window_days=30)
            if is_s_rep and attempt < max_retries - 1:
                continue

            shot_size = random.choice(SHOT_SIZES)
            cam_angle = random.choice(CAMERA_ANGLES)
            cam_move = random.choice(CAMERA_MOVEMENTS)
            comp_desc = f"{shot_size} from {cam_angle.lower()} with {cam_move.lower()}, subject centered clearly in frame with shallow depth of field"

            return {
                "wardrobe": {
                    "category": genre,
                    "garment": garment,
                    "color": color,
                    "fabric": fabric,
                    "pattern": pattern,
                    "accessories": acc,
                    "full_description": w_desc,
                    "wardrobe_hash": hashlib.sha256(w_desc.encode("utf-8")).hexdigest(),
                },
                "background": {
                    "location_type": bg_base["location_type"],
                    "environment": bg_base["environment"],
                    "architecture": bg_base["architecture"],
                    "props": bg_base["props"],
                    "lighting": bg_base["lighting"],
                    "full_description": s_desc,
                    "setting_hash": hashlib.sha256(s_desc.encode("utf-8")).hexdigest(),
                },
                "visual_composition": {
                    "shot_size": shot_size,
                    "camera_angle": cam_angle,
                    "camera_movement": cam_move,
                    "full_description": comp_desc,
                    "comp_hash": hashlib.sha256(comp_desc.encode("utf-8")).hexdigest(),
                },
                "camera_direction": f"{cam_move} on subject",
            }

        fallback_w = f"Charcoal-grey wool-blend tailored blazer over white tee with matte titanium chronograph watch (#{random.randint(100, 999)})"
        fallback_s = f"Modern software engineering studio with balanced 5200K lighting (#{random.randint(100, 999)})"
        fallback_c = "Medium close-up eye-level portrait centered cleanly in vertical 9:16 frame"
        return {
            "wardrobe": {
                "category": genre,
                "garment": "tailored blazer",
                "color": "charcoal-grey",
                "fabric": "wool-blend",
                "pattern": "solid",
                "accessories": "matte titanium watch",
                "full_description": fallback_w,
                "wardrobe_hash": hashlib.sha256(fallback_w.encode("utf-8")).hexdigest(),
            },
            "background": {
                "location_type": "Studio",
                "environment": "Indoor",
                "architecture": "Minimalist studio",
                "props": "Developer monitors",
                "lighting": "Balanced 5200K softbox",
                "full_description": fallback_s,
                "setting_hash": hashlib.sha256(fallback_s.encode("utf-8")).hexdigest(),
            },
            "visual_composition": {
                "shot_size": "Medium close-up",
                "camera_angle": "Direct eye-level",
                "camera_movement": "Slow push-in",
                "full_description": fallback_c,
                "comp_hash": hashlib.sha256(fallback_c.encode("utf-8")).hexdigest(),
            },
            "camera_direction": "Slow push-in on subject",
        }


dynamic_wardrobe_engine = DynamicWardrobeEngine()
