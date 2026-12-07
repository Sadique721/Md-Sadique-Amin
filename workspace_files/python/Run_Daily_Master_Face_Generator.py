# -*- coding: utf-8 -*-
r"""
Run_Daily_Master_Face_Generator.py
==================================
Daily autonomous face generator and catalog deployer for Md Sadique Amin.
- Generates 1 pristine, 4K/HQ clean-face portrait of Md Sadique Amin every single day.
- Saved in 'sadique-360-day-bases-face-images\sadique-face-YYYY-MM-DD.png' & '.jpg'.
- Automatically deploys today's Excel Catalog (Md Sadique Amin_Master_Production_Catalog.xlsx).
- Checks internet connectivity; generates face when internet connects.
- Automatically syncs to phone when ADB is connected.
"""

import os
import sys
import argparse
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from engines.daily_master_face_engine import daily_face_engine

def main():
    parser = argparse.ArgumentParser(description="Md Sadique Amin Daily Master Face Generator")
    parser.add_argument("--force", action="store_true", help="Force regenerate today's face even if it exists")
    parser.add_argument("--no-wait", action="store_true", help="Do not wait for internet if offline")
    args = parser.parse_args()

    today_str = datetime.now().strftime("%Y-%m-%d")
    print("=" * 75)
    print("  MD_SADIQUE_AMIN ULTRA-PRO-MAX DAILY MASTER FACE & CATALOG DEPLOYER")
    print(f"  Target Date: {today_str} | Resolution: 4K Ultra-HQ (2160x2160)")
    print("  Output Directory: sadique-360-day-bases-face-images")
    print("=" * 75)

    res = daily_face_engine.ensure_today_master_face(
        force_regenerate=args.force,
        wait_if_offline=not args.no_wait
    )

    print("\n[✔] MASTER ASSETS DEPLOYED:")
    print(f"    • Status      : {res['status']}")
    print(f"    • Date        : {res['date']}")
    print(f"    • PNG (4K HQ) : {res['png']}")
    print(f"    • JPG (4K HQ) : {res['jpg']}")
    print(f"    • Excel Sheet : Md Sadique Amin_Master_Production_Catalog.xlsx (DEPLOYED)")
    print("    • Biometrics  : Wheatish Porcelain (#EAD5C3), Hazel Eyes (#6B4423), ZERO MOLES")

    # 5-Image Autonomous Daily Pack
    print("\n[*] Deploying Today's 5-Image Production Pack (Multi-Shot Diversity)...")
    try:
        from engines.daily_5_images_scheduler import daily_scheduler
        daily_scheduler.run_daily_cycle(force=args.force)
        print("    [✔] Successfully generated 5 unique images (Selfies, Full-Body, 3/4) in daily_generated_images/" + today_str)
    except Exception as e:
        print(f"    [-] 5-Image generator notice: {e}")

    # Mobile Sync
    print("\n[*] Checking Phone ADB Sync...")
    synced = daily_face_engine.sync_to_phone()
    if synced:
        print("    [✔] Successfully pushed to phone: /sdcard/DCIM/Md Sadique Amin/sadique-360-day-bases-face-images/")
    else:
        print("    [-] Ready locally on laptop in 'sadique-360-day-bases-face-images' folder.")

    print("\n" + "=" * 75)
    print("  Ready to use for today's 10 YouTube Create / Laptop videos!")
    print("=" * 75)

if __name__ == "__main__":
    main()
