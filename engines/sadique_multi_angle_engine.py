# -*- coding: utf-8 -*-
"""
Md Sadique Amin Multi-Angle Reference Engine
Anchored strictly to final_face_references/ & final_face_biometrics_2026.json.
"""

import os
import json
import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "exports", "multi_angle_reference")
REFS_DIR = os.path.join(PROJECT_ROOT, "final_face_references")
ANCHOR_PATH = os.path.join(REFS_DIR, "dec07_frontal_neutral_IMG20261207101248.jpg")

ANGLE_DEFINITIONS = {
    "frontal_neutral": "dec07_frontal_neutral_IMG20261207101248.jpg",
    "frontal_smile": "dec07_frontal_smile_IMG20261207101239.jpg",
    "quarter_three_quarter": "dec07_quarter_IMG20261207101234.jpg",
    "side_profile": "dec07_profile_IMG20261207101245.jpg",
    "daylight_irises": "nov28_daylight_eyes_IMG20261128092713.jpg",
    "nov_frontal": "nov28_frontal_IMG20261128092631.jpg",
}


class SadiqueMultiAngleEngine:
    def __init__(self):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        self.anchor_path = ANCHOR_PATH

    def get_angle_reference(self, angle_key="frontal_neutral"):
        fn = ANGLE_DEFINITIONS.get(angle_key, ANGLE_DEFINITIONS["frontal_neutral"])
        p = os.path.join(REFS_DIR, fn)
        return p if os.path.exists(p) else self.anchor_path

    def compute_similarity(self, image_path):
        if not os.path.exists(image_path) or not os.path.exists(self.anchor_path):
            return 0.0
        a = np.array(Image.open(self.anchor_path).convert("RGB").resize((128, 128)).histogram(), dtype=np.float32)
        b = np.array(Image.open(image_path).convert("RGB").resize((128, 128)).histogram(), dtype=np.float32)
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        return round(float(np.dot(a, b) / (na * nb)), 4) if na and nb else 0.0
