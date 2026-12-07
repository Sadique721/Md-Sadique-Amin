import os
import shutil
import json
from pathlib import Path
from collections import Counter

BASE_DIR = Path(r"D:\current using file\Mine\Md Sadique Amin")
PHOTOS_DIR = BASE_DIR / "my_single_photos"
DETAILS_DIR = BASE_DIR / "amin-details-images"
MANIFEST_PATH = BASE_DIR / "workspace_files" / "json" / "moved_photos_manifest.json"
OUTPUT_LOG = BASE_DIR / "workspace_files" / "json" / "amin_details_images_manifest.json"

DETAILS_DIR.mkdir(parents=True, exist_ok=True)

manifest_data = []
if MANIFEST_PATH.exists():
    try:
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            manifest_data = json.load(f)
    except Exception:
        manifest_data = []

dest_map = {Path(r["destination_path"]).name: r for r in manifest_data}

files = list(PHOTOS_DIR.iterdir())
print(f"Total files currently in my_single_photos: {len(files)}")

moved_to_details = []
kept_in_single = []

for f in files:
    r = dest_map.get(f.name)
    orig = r["original_path"].lower() if r else ""
    name = f.name.lower()
    
    is_non_single_amin = False
    reason = ""
    
    # 1. Cache Thumbnails
    if ".thumbnails" in orig or (name.isdigit() and f.suffix in [".jpg", ".jpeg"]):
        is_non_single_amin = True
        reason = "Thumbnail Cache (.thumbnails)"
        
    # 2. Browser Test Recordings
    elif "jetski_recording" in orig or name.startswith("17866"):
        is_non_single_amin = True
        reason = "Automated Browser Recording Frame"
        
    # 3. Screenshots
    elif "screenshots" in orig or name.startswith("screenshot"):
        is_non_single_amin = True
        reason = "Screenshot (Phone/Desktop)"
        
    # 4. Press ID Cards & Badges
    elif "press_id_card" in orig or "press_id" in name or "i card" in name:
        is_non_single_amin = True
        reason = "Press / ID Card Graphic"
        
    # 5. IDE / Agent Scratch & Temporary Media
    elif ".gemini" in orig or ".tempmediastorage" in orig or "click_feedback" in orig or "brain" in orig:
        is_non_single_amin = True
        reason = "IDE Agent Temp Media / Click Feedback"
        
    # 6. Document & PDF Scans
    elif "adobe scan" in orig or "certificate" in orig:
        is_non_single_amin = True
        reason = "Document / Certificate Scan"
        
    # 7. Other people / Friends
    elif "friends" in orig or name == "hussain.jpeg":
        is_non_single_amin = True
        reason = "Friend / Other Person Photo"
        
    # 8. Web Development / Project Assets
    elif "chefe" in name or "chefe" in orig:
        is_non_single_amin = True
        reason = "Web Development Stock Asset (Chef)"
    elif "ceo" in name or "agrotech" in orig:
        is_non_single_amin = True
        reason = "Project Template Asset (CEO Stock)"
        
    if is_non_single_amin:
        target_path = DETAILS_DIR / f.name
        # Collision handling in details folder
        if target_path.exists():
            stem = target_path.stem
            ext = target_path.suffix
            c = 1
            while target_path.exists():
                target_path = DETAILS_DIR / f"{stem}_{c}{ext}"
                c += 1
                
        shutil.move(str(f), str(target_path))
        moved_to_details.append({
            "filename": f.name,
            "moved_to": str(target_path),
            "reason": reason,
            "original_origin": orig
        })
    else:
        kept_in_single.append({
            "filename": f.name,
            "original_origin": orig
        })

print(f"\n=======================================================")
print(f"SEPARATION SUMMARY:")
print(f"Total files moved to amin-details-images: {len(moved_to_details)}")
print(f"Total genuine single photos kept in my_single_photos: {len(kept_in_single)}")
print(f"=======================================================")

reason_counts = Counter(r["reason"] for r in moved_to_details)
print("\nBreakdown of files moved to amin-details-images:")
for r, c in reason_counts.most_common():
    print(f"  {c:4d} : {r}")

with open(OUTPUT_LOG, "w", encoding="utf-8") as out_f:
    json.dump({
        "total_moved_to_details": len(moved_to_details),
        "total_kept_in_single": len(kept_in_single),
        "moved_files": moved_to_details,
        "kept_files": kept_in_single
    }, out_f, indent=2, ensure_ascii=False)

print(f"\nAudit manifest saved to: {OUTPUT_LOG}")
