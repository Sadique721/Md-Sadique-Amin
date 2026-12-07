# -*- coding: utf-8 -*-
"""
Md Sadique Amin Biometric Identity Gate
Upgraded to delegate to enterprise YuNet + SFace 128-D + InstantID 5-point gate
anchored permanently on final_photos/sadique_profile_permanent.jpg.
"""

import os
from integrations.biometric_enterprise_gate import BiometricEnterpriseGate

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PERMANENT_IMG = os.path.join(ROOT_DIR, "final_photos", "sadique_profile_permanent.jpg")
ANCHOR_IMG = (
    PERMANENT_IMG
    if os.path.exists(PERMANENT_IMG)
    else os.path.join(ROOT_DIR, "shared", "identity", "face_anchor_permanent.jpg")
)


class FaceGate:
    def __init__(self, threshold=0.70, sface_threshold=0.363):
        self.threshold = threshold
        self.sface_threshold = sface_threshold
        self.anchor_path = ANCHOR_IMG
        self._enterprise = BiometricEnterpriseGate(
            anchor_path=self.anchor_path,
            sface_threshold=self.sface_threshold,
        )

    def verify_detailed(self, image_path, target_character="sadique"):
        return self._enterprise.verify_image(image_path)

    def compute_similarity(self, image_path, target_character="sadique"):
        if not os.path.exists(image_path):
            return 0.0
        report = self._enterprise.verify_image(image_path)
        return float(report.get("calibrated_score", 0.0))

    def ok(self, image_path, target_character="sadique"):
        if not os.path.exists(image_path):
            return False
        report = self._enterprise.verify_image(image_path)
        return bool(report.get("passed")) and float(report.get("calibrated_score", 0.0)) >= self.threshold


face_gate = FaceGate()
