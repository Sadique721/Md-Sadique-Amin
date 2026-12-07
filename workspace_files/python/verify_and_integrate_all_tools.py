"""Md Sadique Amin Standalone Toolchain & Project Integrity Audit."""
import importlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def run_system_audit():
    print("=" * 72)
    print("MD SADIQUE AMIN STANDALONE ECOSYSTEM: INTEGRITY & TOOLCHAIN AUDIT")
    print("=" * 72)
    for mod in ("cv2", "PIL", "numpy", "edge_tts", "imageio_ffmpeg", "openpyxl", "requests"):
        try:
            m = importlib.import_module(mod)
            print(f"  [OK] {mod:<16} {getattr(m, '__version__', 'installed')}")
        except ImportError:
            print(f"  [MISSING] {mod}")
    required = [
        "workspace_files/json/final_face_biometrics_2026.json",
        "workspace_files/md/MD_SADIQUE_AMIN_FINAL_FACE_MASTER_SPEC_2026.md",
        "workspace_files/json/accounts_config.json",
        "config/accounts_config.json",
        "secrets/meta_credentials.template.json",
        "data/md_sadique_amin_production_ledger.db",
        "workspace_files/db/md_sadique_amin_automation_records.db",
        "engines/production_ledger_db.py",
        "engines/daily_production_packager.py",
        "engines/topic_appearance_engine.py",
        "reports/daily_performance.xlsx",
    ]
    for rel in required:
        p = ROOT / rel
        print(f"  [{'OK' if p.exists() else 'MISS'}] {rel}")


if __name__ == "__main__":
    run_system_audit()
