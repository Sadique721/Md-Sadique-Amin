import os
import sys
import time
import json
import csv
import shutil
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

BASE_DIR = Path(r"D:\current using file\Mine\Md Sadique Amin")
MODELS_DIR = BASE_DIR / "models"
YUNET_PATH = str(MODELS_DIR / "face_detection_yunet_2023mar.onnx")
SFACE_PATH = str(MODELS_DIR / "face_recognition_sface_2021dec.onnx")

DESTINATION_DIR = BASE_DIR / "my_single_photos"
LOG_JSON_PATH = BASE_DIR / "workspace_files" / "json" / "moved_photos_manifest.json"
LOG_CSV_PATH = BASE_DIR / "workspace_files" / "csv" / "moved_photos_manifest.csv"
PROGRESS_LOG_PATH = BASE_DIR / "workspace_files" / "log" / "scan_progress.log"

# Reference photos of Md Sadique Amin
REFERENCE_PATHS = [
    str(BASE_DIR / "amin-images" / "amin-profile-main.webp"),
    str(BASE_DIR / "amin-images" / "amin-profile-photo-1.jpeg"),
    str(Path(os.path.expanduser("~")) / ".gemini" / "antigravity-ide" / "scratch" / "Portfolio" / "assets" / "images" / "profile.webp"),
    str(Path(os.path.expanduser("~")) / ".gemini" / "antigravity-ide" / "scratch" / "TransitOps" / "frontend" / "public" / "profile.jpg"),
]

# Excluded directory names (case-insensitive)
EXCLUDE_DIR_NAMES = {
    # System
    "windows", "$recycle.bin", "system volume information", "recovery", "perflogs", "msocache",
    # Program installations
    "program files", "program files (x86)", "programdata", "androidsdk", "platform-tools", "applications",
    # Build / virtual environments / packages
    "node_modules", ".git", "venv", ".venv", "env", "site-packages", "__pycache__", ".gradle", ".m2",
    "build", "dist", "target", "out", "bin", "obj", "packages", ".cache", ".idea", ".vscode",
    "cacheddata", "code cache",
    # Destination & model directories
    "my_single_photos", "models"
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def log_msg(msg: str):
    print(msg, flush=True)
    try:
        with open(PROGRESS_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def safe_imread(path_str: str):
    """Robust image loader handling Windows Unicode paths and WebP/JPG/PNG."""
    try:
        # np.fromfile works with unicode paths on Windows
        data = np.fromfile(path_str, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is not None:
            return img
    except Exception:
        pass
        
    # Fallback to PIL
    try:
        with Image.open(path_str) as pil_img:
            rgb = pil_img.convert("RGB")
            return cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)
    except Exception:
        return None

def is_excluded_dir(dir_path: str) -> bool:
    norm = dir_path.lower().replace("/", "\\")
    
    if norm.startswith("c:\\windows") or norm.startswith("c:\\program files") or norm.startswith("c:\\programdata"):
        return True
        
    if "\\appdata\\local\\temp" in norm or "\\appdata\\local\\microsoft" in norm or "\\appdata\\local\\packages" in norm:
        return True
    if "\\appdata\\local\\google\\chrome" in norm:
        return True
        
    parts = norm.split("\\")
    for p in parts:
        if p in EXCLUDE_DIR_NAMES:
            return True
            
    # Protect reference images folder and destination folder
    if norm == str(BASE_DIR / "amin-images").lower():
        return True
    if norm == str(DESTINATION_DIR).lower():
        return True
        
    return False

def init_models():
    detector = cv2.FaceDetectorYN.create(YUNET_PATH, "", (320, 320), 0.70, 0.3, 5000)
    recognizer = cv2.FaceRecognizerSF.create(SFACE_PATH, "")
    return detector, recognizer

def extract_reference_embeddings(detector, recognizer):
    ref_embeddings = []
    log_msg("--- Extracting Reference Embeddings for Md Sadique Amin ---")
    for ref_path in REFERENCE_PATHS:
        if not os.path.exists(ref_path):
            continue
        img = safe_imread(ref_path)
        if img is None:
            continue
        h, w, _ = img.shape
        detector.setInputSize((w, h))
        _, faces = detector.detect(img)
        if faces is not None and len(faces) >= 1:
            best_face = max(faces, key=lambda f: f[-1])
            aligned = recognizer.alignCrop(img, best_face)
            feat = recognizer.feature(aligned)
            ref_embeddings.append(feat)
            log_msg(f"[OK] Reference loaded: {os.path.basename(ref_path)} (Score: {best_face[-1]:.3f})")
            
    log_msg(f"Total reference embeddings extracted: {len(ref_embeddings)}")
    if not ref_embeddings:
        raise RuntimeError("No reference face embeddings available!")
    return ref_embeddings

def check_single_photo_match(img_path, detector, recognizer, ref_embeddings, threshold=0.36):
    try:
        fsize = os.path.getsize(img_path)
        if fsize < 15 * 1024:  # Skip tiny icons / thumbnails < 15KB
            return False, 0, 0, "Too small"
            
        img = safe_imread(img_path)
        if img is None:
            return False, 0, 0, "Unreadable"
            
        h, w, _ = img.shape
        if h < 120 or w < 120:
            return False, 0, 0, "Low resolution"
            
        # Downscale large images for faster face detection
        max_dim = 1600
        scale = 1.0
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            img_detect = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        else:
            img_detect = img

        dh, dw, _ = img_detect.shape
        detector.setInputSize((dw, dh))
        _, faces = detector.detect(img_detect)
        
        if faces is None or len(faces) == 0:
            return False, 0, 0, "No face"
            
        valid_faces = [f for f in faces if f[-1] >= 0.70]
        
        # User constraint: ONLY photos where Sadique Amin is SINGLE (strictly 1 face)
        if len(valid_faces) != 1:
            return False, len(valid_faces), 0, f"Face count: {len(valid_faces)}"
            
        face = valid_faces[0]
        if scale != 1.0:
            face_orig = face.copy()
            face_orig[0:4] = face_orig[0:4] / scale
            face_orig[4:14] = face_orig[4:14] / scale
        else:
            face_orig = face

        aligned = recognizer.alignCrop(img, face_orig)
        feat = recognizer.feature(aligned)
        
        best_sim = -1.0
        for ref_feat in ref_embeddings:
            sim = recognizer.match(ref_feat, feat, cv2.FaceRecognizerSF_FR_COSINE)
            if sim > best_sim:
                best_sim = sim
                
        if best_sim >= threshold:
            return True, 1, best_sim, f"Single face match (sim: {best_sim:.3f})"
        else:
            return False, 1, best_sim, f"Not Sadique Amin (sim: {best_sim:.3f})"
            
    except Exception as e:
        return False, 0, 0, f"Error: {e}"

def get_unique_target_path(target_dir: Path, filename: str) -> Path:
    dest = target_dir / filename
    if not dest.exists():
        return dest
    name = dest.stem
    ext = dest.suffix
    counter = 1
    while True:
        candidate = target_dir / f"{name}_{counter}{ext}"
        if not candidate.exists():
            return candidate
        counter += 1

def run():
    log_msg("=" * 65)
    log_msg("MD SADIQUE AMIN - SINGLE PHOTO DISCOVERY & CUT ENGINE")
    log_msg(f"Target Destination: {DESTINATION_DIR}")
    log_msg("Mode: DIRECT CUT (MOVE)")
    log_msg("=" * 65)
    
    DESTINATION_DIR.mkdir(parents=True, exist_ok=True)
    detector, recognizer = init_models()
    ref_embeddings = extract_reference_embeddings(detector, recognizer)
    
    # Priority root directories covering both D: and C:
    scan_roots = [
        # D Drive personal folders
        r"D:\sdcard",
        r"D:\My_Self_Details",
        r"D:\cetificates",
        r"D:\New folder",
        r"D:\Projects",
        r"D:\KTPL",
        r"D:\root",
        r"D:\msa_agent_build",
        r"D:\Temp",
        r"D:\old_brains",
        
        # C Drive user directories
        r"C:\Users\MD SADIQUE AMIN\Pictures",
        r"C:\Users\MD SADIQUE AMIN\Desktop",
        r"C:\Users\MD SADIQUE AMIN\Downloads",
        r"C:\Users\MD SADIQUE AMIN\Documents",
        r"C:\Users\MD SADIQUE AMIN\OneDrive",
        r"C:\Users\MD SADIQUE AMIN\SADIQUE",
        r"C:\Users\MD SADIQUE AMIN\AMIN",
        r"C:\Users\MD SADIQUE AMIN\blobs",
        r"C:\Users\MD SADIQUE AMIN\JarvisAI",
        r"C:\Users\MD SADIQUE AMIN\.gemini",
        r"C:\Desktop",
        r"C:\tmp",
        r"C:\INTER-CONNECT"
    ]
    
    total_images_checked = 0
    total_matches = 0
    manifest_records = []
    start_time = time.time()
    
    for root_dir in scan_roots:
        if not os.path.exists(root_dir):
            continue
            
        log_msg(f"\n--- Scanning directory: {root_dir} ---")
        
        for dirpath, dirnames, filenames in os.walk(root_dir, topdown=True):
            dirnames[:] = [d for d in dirnames if not is_excluded_dir(os.path.join(dirpath, d))]
            
            if is_excluded_dir(dirpath):
                continue
                
            for fname in filenames:
                ext = Path(fname).suffix.lower()
                if ext not in IMAGE_EXTENSIONS:
                    continue
                    
                full_path = os.path.join(dirpath, fname)
                total_images_checked += 1
                
                is_match, face_count, sim, reason = check_single_photo_match(
                    full_path, detector, recognizer, ref_embeddings, threshold=0.36
                )
                
                if total_images_checked % 100 == 0:
                    log_msg(f"Progress: Evaluated {total_images_checked} images | Matches found & moved: {total_matches}")
                    
                if is_match:
                    total_matches += 1
                    fsize = os.path.getsize(full_path)
                    target_path = get_unique_target_path(DESTINATION_DIR, fname)
                    
                    log_msg(f"[MATCH #{total_matches}] Sim: {sim:.3f} | {full_path}")
                    
                    record = {
                        "original_path": full_path,
                        "destination_path": str(target_path),
                        "filename": fname,
                        "file_size_bytes": fsize,
                        "similarity_score": round(float(sim), 4),
                        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                    }
                    
                    try:
                        shutil.move(full_path, target_path)
                        log_msg(f"   >>> CUT & MOVED TO: {target_path}")
                        manifest_records.append(record)
                        
                        # Incrementally save manifest
                        with open(LOG_JSON_PATH, "w", encoding="utf-8") as jf:
                            json.dump(manifest_records, jf, indent=2, ensure_ascii=False)
                    except Exception as e:
                        log_msg(f"   >>> ERROR moving {full_path}: {e}")
                        
    elapsed = time.time() - start_time
    log_msg("\n" + "=" * 65)
    log_msg("PROCESSING COMPLETE")
    log_msg(f"Total candidate images evaluated: {total_images_checked}")
    log_msg(f"Total single photos of Sadique Amin moved: {total_matches}")
    log_msg(f"Time taken: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
    log_msg("=" * 65)
    
    if manifest_records:
        with open(LOG_CSV_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(manifest_records[0].keys()))
            writer.writeheader()
            writer.writerows(manifest_records)
        log_msg(f"Manifest written to: {LOG_CSV_PATH}")

if __name__ == "__main__":
    run()
