# -*- coding: utf-8 -*-
"""
Md Sadique Amin Topic & Appearance Engine
Tailored to Md Sadique Amin (24yo Indian male Software Engineer, Dec 2026 biometric anchor).
"""

import re
import sys
import json
import urllib.request
import xml.etree.ElementTree as ET

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

SADIQUE_BASE = (
    "Md Sadique Amin, a 24-year-old Indian male software engineer, "
    "balanced natural rounded-oval face with healthy soft cheek fullness (frontal fWHR 0.85, IPD/W 0.52, compact ~0.43 IPD philtrum), "
    "natural medium-width nose with softly rounded tip, wide relaxed lips, "
    "light-fair neutral warm wheatish skin (#C09B8E) with realistic skin micropores, "
    "bichromatic light olive-hazel eyes (#8C6E4B inner ring, #6B7767 outer iris, #222624 limbal ring), "
    "compact ~2.5-3 cm dense jet-black textured wavy hair (#2B2932), "
    "full rounded Dec 2026 beard extending 25-30 mm below chin with natural soft faded cheeks, and subtle small viewer-left lower-neck mole"
)

APPEARANCE_MAP = {
    "tech": {
        "label": "IT / Software Engineering & AI",
        "outfit": "tailored charcoal blazer over matte white crewneck tee, titanium chronograph watch",
        "hair": "structured jet-black wavy textured quiff with tapered sides",
        "grooming": "Dec 2026 crisp 20-30mm tapered chin beard, faded 3-5mm cheeks, natural skin pores",
        "background": "modern glass tech studio with dual code monitors running Java & Python AI dashboards",
        "mood": "focused, articulate, technical authority",
        "color_tone": "cool cyan key rim balanced with warm neutral fill",
        "emoji": "💻",
    },
    "festival": {
        "label": "Festival / Indian Culture",
        "outfit": "embroidered ivory Lucknowi chikankari kurta with subtle tailored Mandarin collar",
        "hair": "structured dark wavy pompadour cleanly styled",
        "grooming": "neatly shaped Dec 2026 beard and mustache, crisp natural skin detail",
        "background": "warm festive sandstone courtyard with soft golden evening lanterns",
        "mood": "warm, welcoming, culturally grounded",
        "color_tone": "warm golden hour amber",
        "emoji": "🎊",
    },
    "personal": {
        "label": "Career / Engineering Lifestyle",
        "outfit": "olive linen overshirt over dark tee with matte black eyeglasses",
        "hair": "textured dark wavy quiff",
        "grooming": "neatly trimmed Dec 2026 tapered beard",
        "background": "minimalist glass coffee workspace with warm pendant bulbs",
        "mood": "authentic, calm, insightful",
        "color_tone": "natural warm indoor contrast",
        "emoji": "☕",
    },
    "finance": {
        "label": "Finance / Tech Business",
        "outfit": "navy single-breasted suit jacket with crisp shirt",
        "hair": "neatly styled dark wavy quiff",
        "grooming": "sharp lined cheeks and tapered chin beard",
        "background": "modern high-rise glass corporate studio",
        "mood": "sharp, composed, analytical",
        "color_tone": "clean neutral 5600K lighting",
        "emoji": "📈",
    },
}

KEYWORD_RULES = [
    ("tech", ["ai", "java", "spring", "python", "cloud", "nvidia", "google", "chip", "software", "model", "llm"]),
    ("finance", ["market", "rbi", "economy", "startup", "funding", "stock", "bank"]),
    ("festival", ["diwali", "eid", "holi", "festival", "india", "culture", "heritage"]),
]

RSS_FEEDS = {
    "tech": "https://news.google.com/rss/search?q=Artificial+Intelligence+Software+Engineering+India&hl=en-IN&gl=IN&ceid=IN:en",
    "finance": "https://news.google.com/rss/search?q=India+Tech+Startups+Economy&hl=en-IN&gl=IN&ceid=IN:en",
}

DAILY_CATEGORY_PLAN = ["tech", "finance", "personal", "festival", "tech"]


def _default_for_category(cat: str):
    return APPEARANCE_MAP.get(cat, APPEARANCE_MAP["tech"])


def classify_topic(topic_text: str) -> str:
    low = (topic_text or "").lower()
    for cat, kws in KEYWORD_RULES:
        if any(k in low for k in kws):
            return cat
    return "tech"


def fetch_all_trends(limit_per_feed: int = 5):
    results = []
    for section, url in RSS_FEEDS.items():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "SadiqueTechHub/1.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                root = ET.fromstring(r.read())
                for item in root.findall(".//item")[:limit_per_feed]:
                    title = (item.findtext("title") or "").strip()
                    if title:
                        results.append({"topic": title, "category": section, "source": section})
        except Exception:
            pass
    return results


def generate_youtube_create_image_prompt(topic_entry):
    a = topic_entry.get("appearance") or _default_for_category(topic_entry.get("category", "tech"))
    prompt = (
        f"Photorealistic 4K vertical studio portrait of {SADIQUE_BASE}, "
        f"wearing {a['outfit']}, {a['hair']}, {a['grooming']}, "
        f"in {a['background']}, mood: {a['mood']}, lighting: {a['color_tone']}, "
        f"9:16 vertical, sharp iris focus, unretouched RAW photography"
    )
    return prompt[:847] + "..." if len(prompt) > 850 else prompt


def generate_script_and_caption(topic_entry):
    topic = topic_entry.get("topic", "AI Engineering")
    cat = topic_entry.get("category", "tech")
    emoji = topic_entry.get("appearance", _default_for_category(cat))["emoji"]
    script = (
        f"Hello everyone! Main hoon Md Sadique Amin. "
        f"Aaj hum analyze karte hain {topic} ko engineering perspective se. "
        f"Yeh update software developers aur tech community ke liye kaafi insightful hai. "
        f"Aapke kya thoughts hain? Comments mein zaroor share karein!"
    )
    caption = (
        f"{emoji} {topic}\n\n"
        f"Engineering deep dive from Md Sadique Amin.\n\n"
        f"#MdSadiqueAmin #SoftwareEngineer #AI #TechIndia #{cat.capitalize()} #Shorts"
    )
    return script, caption


def generate_youtube_create_video_prompt(topic_entry, script):
    a = topic_entry.get("appearance") or _default_for_category(topic_entry.get("category", "tech"))
    prompt = (
        f"Talking head video of {SADIQUE_BASE}, {a['outfit']}, {a['hair']}, "
        f"in {a['background']}, natural lip sync and natural blink cadence, 9:16 vertical 30fps"
    )
    return prompt[:847] + "..." if len(prompt) > 850 else prompt


def select_10_daily_topics():
    trends = fetch_all_trends(limit_per_feed=5)
    if not trends:
        trends = [{"topic": "Java Spring Boot & Agentic AI Architecture in 2026", "category": "tech"}]
    out = []
    for i in range(10):
        t = trends[i % len(trends)]
        cat = classify_topic(t["topic"])
        out.append({"topic": t["topic"], "category": cat, "appearance": _default_for_category(cat)})
    return out
