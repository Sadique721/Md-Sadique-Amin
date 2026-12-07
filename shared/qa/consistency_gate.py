# -*- coding: utf-8 -*-
"""
Md Sadique Amin Unified Biometric & Persona Consistency Gate
Replaces missing legacy character.consistency_gate module across schedulers.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from shared.qa.face_gate import face_gate
from integrations.biometric_enterprise_gate import PERMANENT_AVATAR_PATH, PERMANENT_SHA256, compute_sha256


class ConsistencyGate:
    REQUIRED_GREETING = "hello everyone"
    FORBIDDEN_WORDS = ("namaste",)
    REQUIRED_HASHTAGS = ("#AIGenerated", "#VirtualCreator")

    def run_all_gates(self, image_path: str, script_text: str, caption_text: str) -> Tuple[bool, Dict[str, object]]:
        details: Dict[str, object] = {}

        # 1. Permanent portrait SHA-256 lock verification
        if PERMANENT_AVATAR_PATH.exists():
            perm_hash = compute_sha256(PERMANENT_AVATAR_PATH)
            details["permanent_avatar_sha256_ok"] = perm_hash == PERMANENT_SHA256
        else:
            details["permanent_avatar_sha256_ok"] = False

        # 2. YuNet/SFace biometric verification on target visual asset
        bio = face_gate.verify_detailed(image_path)
        details["biometric_ok"] = bool(bio.get("passed"))
        details["biometric_backend"] = bio.get("backend")
        details["sface_cosine"] = bio.get("sface_cosine", 0.0)
        details["calibrated_score"] = bio.get("calibrated_score", 0.0)

        # 3. Voice/script brand compliance
        script_lower = (script_text or "").strip().lower()
        has_hello = self.REQUIRED_GREETING in script_lower
        has_forbidden = any(w in script_lower for w in self.FORBIDDEN_WORDS)
        details["greeting_ok"] = has_hello
        details["zero_namaste_ok"] = not has_forbidden

        # 4. Disclosure hashtags compliance
        caption_val = caption_text or ""
        missing_tags = [tag for tag in self.REQUIRED_HASHTAGS if tag.lower() not in caption_val.lower()]
        details["hashtags_ok"] = len(missing_tags) == 0
        details["missing_hashtags"] = missing_tags

        passed = (
            details["permanent_avatar_sha256_ok"]
            and details["biometric_ok"]
            and details["greeting_ok"]
            and details["zero_namaste_ok"]
            and details["hashtags_ok"]
        )
        return passed, details


consistency_gate = ConsistencyGate()
