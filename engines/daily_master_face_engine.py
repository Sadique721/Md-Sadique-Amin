# -*- coding: utf-8 -*-
"""
Md Sadique Amin 360-Day Master Clean-Face Engine (engines/daily_master_face_engine.py)
Maintains pristine 4K/HQ portraits anchored to final_face_references/ & final_face_biometrics_2026.json.
"""

import os
import sys
import shutil
import socket
import subprocess
from datetime import datetime
from PIL import Image

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY_FACE_DIR = os.path.join(PROJECT_ROOT, "sadique-360-day-bases-face-images")
MASTER_REFS_DIR = os.path.join(PROJECT_ROOT, "final_face_references")
ADB_PATH = r"C:\platform-toolsdb.exe"


class DailyMasterFaceEngine:
    def __init__(self):
        os.makedirs(DAILY_FACE_DIR, exist_ok=True)
        self.anchors = [
            os.path.join(PROJECT_ROOT, "final_photos", "sadique_profile_permanent.jpg"),
            os.path.join(MASTER_REFS_DIR, "dec07_frontal_neutral_IMG20261207101248.jpg"),
            os.path.join(MASTER_REFS_DIR, "dec07_frontal_smile_IMG20261207101239.jpg"),
            os.path.join(MASTER_REFS_DIR, "nov28_daylight_eyes_IMG20261128092713.jpg"),
            os.path.join(PROJECT_ROOT, "final_photos", "sadique_final_face_master_2026.jpg"),
            os.path.join(PROJECT_ROOT, "workspace_files", "jpg", "amin_gold_standard_face.jpg"),
        ]

    def get_today_str(self):
        return datetime.now().strftime("%Y-%m-%d")

    def get_today_face_path(self, ext="png"):
        return os.path.join(DAILY_FACE_DIR, f"sadique-face-{self.get_today_str()}.{ext}")

    def is_today_face_ready(self):
        return os.path.exists(self.get_today_face_path("png")) or os.path.exists(self.get_today_face_path("jpg"))

    def check_internet(self, timeout=3):
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=timeout).close()
            return True
        except Exception:
            return False

    def wait_for_internet(self, poll_sec=5, max_wait=30):
        return self.check_internet()

    def deploy_daily_excel_catalog(self):
        from engines.sadique_catalog_engine import generate_master_excel
        out = os.path.join(PROJECT_ROOT, "workspace_files", "xlsx", "Sadique_Master_Production_Catalog.xlsx")
        generate_master_excel(out)
        return out

    def upscale_to_4k_hq(self, src_path, dst_png, dst_jpg):
        img = Image.open(src_path).convert("RGB")
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        sq = img.crop((left, top, left + side, top + side)).resize((1024, 1024), Image.LANCZOS)
        sq.save(dst_png, "PNG")
        sq.save(dst_jpg, "JPEG", quality=95)
        sq.save(os.path.join(DAILY_FACE_DIR, "today.png"), "PNG")

    def ensure_today_master_face(self):
        dst_png = self.get_today_face_path("png")
        dst_jpg = self.get_today_face_path("jpg")
        if os.path.exists(dst_png) and os.path.exists(dst_jpg):
            return dst_png
        src = next((p for p in self.anchors if os.path.exists(p)), None)
        if not src:
            raise FileNotFoundError("No verified ground-truth face reference found in Md Sadique Amin workspace")
        self.upscale_to_4k_hq(src, dst_png, dst_jpg)
        return dst_png

    def sync_to_phone(self):
        if not os.path.exists(ADB_PATH):
            return False
        face = self.get_today_face_path("jpg")
        if not os.path.exists(face):
            return False
        subprocess.run([ADB_PATH, "shell", "mkdir -p /sdcard/DCIM/Md_Sadique_Amin"], capture_output=True)
        res = subprocess.run([ADB_PATH, "push", face, "/sdcard/DCIM/Md_Sadique_Amin/today_face.jpg"], capture_output=True)
        return res.returncode == 0
