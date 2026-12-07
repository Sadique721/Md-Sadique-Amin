# -*- coding: utf-8 -*-
"""
Md Sadique Amin Ground-Truth Reference Suite Indexer
Scans final_face_references/ & final_photos/ and emits manifest.json.
"""

import os
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REFS_DIR = os.path.join(PROJECT_ROOT, "final_face_references")
OUT_MANIFEST = os.path.join(REFS_DIR, "manifest.json")


def build_manifest():
    files = sorted(f for f in os.listdir(REFS_DIR) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    data = {
        "subject": "Md Sadique Amin",
        "biometric_spec": "workspace_files/json/final_face_biometrics_2026.json",
        "reference_count": len(files),
        "files": [os.path.join(REFS_DIR, f) for f in files],
    }
    with open(OUT_MANIFEST, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=2)
    return data


if __name__ == "__main__":
    print(json.dumps(build_manifest(), indent=2))
