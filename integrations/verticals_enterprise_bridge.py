# -*- coding: utf-8 -*-
"""
Enterprise Verticals v3 Bridge (Image 1: rushindrasinha/youtube-shorts-pipeline)
================================================================================
Connects local isolated editable `engines/youtube_shorts_pipeline` + upstream
`third_party/youtube-shorts-pipeline` niche YAML profiles, topic discovery,
retry backoff, captions, and thumbnail workflows to Md Sadique Amin's locked
permanent official portrait and bilingual studio identity.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, List

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOCAL_PIPELINE_DIR = PROJECT_ROOT / "engines" / "youtube_shorts_pipeline"
UPSTREAM_PIPELINE_DIR = PROJECT_ROOT / "third_party" / "youtube-shorts-pipeline"
NICHES_DIR = LOCAL_PIPELINE_DIR / "niches"
PERMANENT_AVATAR = PROJECT_ROOT / "final_photos" / "sadique_profile_permanent.jpg"
DEFAULT_THUMBNAIL = PROJECT_ROOT / "assets" / "thumbnails" / "sadique_youtube_studio_thumbnail_16x9.jpg"


class VerticalsEnterpriseBridge:
    """Enterprise orchestrator wrapper over Verticals v3 (youtube-shorts-pipeline)."""

    def __init__(self) -> None:
        self.local_dir = LOCAL_PIPELINE_DIR
        self.upstream_dir = UPSTREAM_PIPELINE_DIR

    def list_niches(self) -> List[str]:
        if not NICHES_DIR.exists():
            return []
        return sorted(p.stem for p in NICHES_DIR.glob("*.yaml"))

    def load_niche_profile(self, niche_name: str = "tech") -> Dict[str, Any]:
        candidate = NICHES_DIR / f"{niche_name}.yaml"
        if not candidate.exists():
            candidate = NICHES_DIR / "general.yaml"
        if not candidate.exists():
            return {"niche": niche_name, "error": "Niche profile not found"}
        data = yaml.safe_load(candidate.read_text(encoding="utf-8")) or {}
        return {
            "niche": niche_name,
            "path": str(candidate),
            "voice_hints": data.get("voice", {}),
            "captions_style": data.get("captions", {}),
            "discovery": data.get("discovery", {}),
            "tone": data.get("tone", {}),
        }

    def harvest_topics(self, limit: int = 5) -> List[Dict[str, str]]:
        """Harvest trending topics with RSS + fallback resilience using project engines."""
        topics: List[Dict[str, str]] = []
        try:
            from verticals.topics.rss import RSSSource

            rss = RSSSource()
            for item in (rss.fetch() or [])[:limit]:
                title = getattr(item, "title", None) or (item.get("title") if isinstance(item, dict) else str(item))
                topics.append({"title": str(title), "source": "verticals.topics.rss"})
        except Exception:
            pass

        if not topics:
            try:
                from engines.google_news_rss_engine import GoogleNewsRSSEngine

                gnews = GoogleNewsRSSEngine()
                for item in gnews.fetch_topics(limit=limit):
                    topics.append({"title": item.get("title", ""), "source": "google_news_rss_engine"})
            except Exception:
                topics = [
                    {"title": "Autonomous AI Engineering Workflows in India 2026", "source": "evergreen_fallback"}
                ]
        return topics[:limit]

    def build_bilingual_plan(self, topic: str, niche: str = "tech", language: str = "hinglish") -> Dict[str, Any]:
        """Generate Verticals v3 compatible production spec locked to permanent avatar & zero-Namaste."""
        profile = self.load_niche_profile(niche)
        if language == "en":
            script = (
                f"Hello everyone! Today we break down {topic}. "
                "Follow for daily hands-on AI & software engineering insights with Md Sadique Amin."
            )
            voice = "en-IN-PrabhatNeural"
        elif language == "hi":
            script = (
                f"Hello everyone! मैं हूँ Md Sadique Amin और आज का विषय है: {topic}। "
                "टेक्नोलॉजी और AI सिस्टम आर्किटेक्चर की ताज़ा जानकारी के लिए चैनल को फॉलो करें!"
            )
            voice = "hi-IN-MadhurNeural"
        else:
            script = (
                f"Hello everyone! Main hoon Md Sadique Amin aur aaj hum baat karenge {topic} ke baare mein. "
                "Real AI engineering aur enterprise automation updates ke liye follow zaroor karein!"
            )
            voice = "hi-IN-MadhurNeural"

        return {
            "topic": topic,
            "niche": niche,
            "language": language,
            "voice_id": voice,
            "script": script,
            "primary_avatar": str(PERMANENT_AVATAR),
            "thumbnail_16x9": str(DEFAULT_THUMBNAIL),
            "niche_profile": profile,
        }

    def diagnostics(self) -> Dict[str, Any]:
        import verticals

        loaded_from = Path(verticals.__file__).resolve()
        isolated_to_workspace = str(PROJECT_ROOT).lower() in str(loaded_from).lower()
        return {
            "upstream_cloned": self.upstream_dir.exists(),
            "local_pipeline_exists": self.local_dir.exists(),
            "verticals_module_path": str(loaded_from),
            "isolated_to_workspace": isolated_to_workspace,
            "available_niches": self.list_niches(),
            "permanent_avatar_exists": PERMANENT_AVATAR.exists(),
        }


verticals_bridge = VerticalsEnterpriseBridge()
