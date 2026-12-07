import os
import sys
import json
import time
import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

BASE_DIR = Path(r"D:\current using file\Mine\Md Sadique Amin")
MODELS_DIR = BASE_DIR / "models"
YUNET_PATH = str(MODELS_DIR / "face_detection_yunet_2023mar.onnx")
SFACE_PATH = str(MODELS_DIR / "face_recognition_sface_2021dec.onnx")

PHOTOS_DIR = BASE_DIR / "my_single_photos"
AMIN_IMAGES_DIR = BASE_DIR / "amin-images"
OUTPUT_JSON = BASE_DIR / "workspace_files" / "json" / "biometrics_database.json"

detector = cv2.FaceDetectorYN.create(YUNET_PATH, "", (320, 320), 0.65, 0.3, 5000)
recognizer = cv2.FaceRecognizerSF.create(SFACE_PATH, "")

# 3D Canonical Head Model Points for PnP Pose Estimation
# Coordinate system: X right, Y down, Z forward
CANONICAL_3D_POINTS = np.array([
    [0.0, 0.0, 0.0],          # Nose tip
    [-43.3, -32.7, -26.0],    # Right eye center
    [43.3, -32.7, -26.0],     # Left eye center
    [-28.9, 31.4, -24.1],     # Right mouth corner
    [28.9, 31.4, -24.1]       # Left mouth corner
], dtype=np.float64)

def safe_imread(path_str):
    try:
        data = np.fromfile(path_str, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_COLOR)
        if img is not None:
            return img
    except Exception:
        pass
    try:
        with Image.open(path_str) as pil_img:
            rgb = pil_img.convert("RGB")
            return cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)
    except Exception:
        return None

def rgb_to_hex(r, g, b):
    return f"#{int(r):02X}{int(g):02X}{int(b):02X}"

def compute_ita(l_val, b_val):
    """Individual Typology Angle for dermatological skin tone classification."""
    try:
        rad = math.atan2(l_val - 50.0, b_val)
        return rad * (180.0 / math.pi)
    except Exception:
        return 0.0

def fitzpatrick_type(ita):
    if ita > 55: return "Type I (Very Light / Pale)"
    if ita > 41: return "Type II (Light / Fair)"
    if ita > 28: return "Type III (Intermediate / Medium Wheatish)"
    if ita > 10: return "Type IV (Tan / Olive / Moderate Brown)"
    if ita > -30: return "Type V (Brown / Rich South Asian Deep Wheatish)"
    return "Type VI (Dark / Deep)"

def estimate_head_pose(landmarks_2d, img_w, img_h):
    focal_length = img_w
    center = (img_w / 2.0, img_h / 2.0)
    cam_matrix = np.array([
        [focal_length, 0, center[0]],
        [0, focal_length, center[1]],
        [0, 0, 1]
    ], dtype=np.float64)
    dist_coeffs = np.zeros((4, 1), dtype=np.float64)
    
    # 2D points: Nose tip, Right Eye, Left Eye, Right Mouth, Left Mouth
    pts_2d = np.array([
        landmarks_2d[2], # nose
        landmarks_2d[0], # right eye
        landmarks_2d[1], # left eye
        landmarks_2d[3], # right mouth
        landmarks_2d[4]  # left mouth
    ], dtype=np.float64)
    
    success, rvec, tvec = cv2.solvePnP(
        CANONICAL_3D_POINTS, pts_2d, cam_matrix, dist_coeffs, flags=cv2.SOLVEPNP_EPNP
    )
    if not success:
        success, rvec, tvec = cv2.solvePnP(
            CANONICAL_3D_POINTS, pts_2d, cam_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
        )
        
    rmat, _ = cv2.Rodrigues(rvec)
    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)
    pitch, yaw, roll = angles[0], angles[1], angles[2]
    return float(pitch), float(yaw), float(roll)

def sample_patch_color(img, cx, cy, radius=8):
    h, w, _ = img.shape
    x1 = max(0, int(cx - radius))
    x2 = min(w, int(cx + radius))
    y1 = max(0, int(cy - radius))
    y2 = min(h, int(cy + radius))
    if x2 <= x1 or y2 <= y1:
        return None
    patch = img[y1:y2, x1:x2]
    mean_bgr = np.mean(patch, axis=(0, 1))
    b, g, r = mean_bgr[0], mean_bgr[1], mean_bgr[2]
    
    # Convert patch to HSV
    patch_hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    mean_hsv = np.mean(patch_hsv, axis=(0, 1))
    
    # Convert patch to CIELAB
    patch_lab = cv2.cvtColor(patch, cv2.COLOR_BGR2LAB)
    mean_lab = np.mean(patch_lab, axis=(0, 1))
    # In OpenCV LAB: L in [0, 255] -> map to [0, 100], a,b in [0, 255] -> map to [-128, 127]
    l_star = mean_lab[0] * 100.0 / 255.0
    a_star = mean_lab[1] - 128.0
    b_star = mean_lab[2] - 128.0
    
    return {
        "rgb": [round(float(r), 1), round(float(g), 1), round(float(b), 1)],
        "hex": rgb_to_hex(r, g, b),
        "hsv": [round(float(mean_hsv[0]), 1), round(float(mean_hsv[1]), 1), round(float(mean_hsv[2]), 1)],
        "lab": [round(float(l_star), 2), round(float(a_star), 2), round(float(b_star), 2)]
    }

def analyze_facial_hair(img, bbox, landmarks):
    x, y, w, h = bbox
    # Lower face region from below nose tip to chin
    nose_y = landmarks[2][1]
    y_start = max(0, int(nose_y))
    y_end = min(img.shape[0], int(y + h))
    x_start = max(0, int(x + 0.1 * w))
    x_end = min(img.shape[1], int(x + 0.9 * w))
    
    if y_end <= y_start or x_end <= x_start:
        return {"beard_density_score": 0.0, "beard_classification": "UNKNOWN"}
        
    lower_face = img[y_start:y_end, x_start:x_end]
    gray_lower = cv2.cvtColor(lower_face, cv2.COLOR_BGR2GRAY)
    
    # Upper forehead reference for skin smoothness baseline
    forehead_y1 = max(0, int(y - 0.1 * h))
    forehead_y2 = min(img.shape[0], int(y + 0.2 * h))
    forehead = img[forehead_y1:forehead_y2, x_start:x_end]
    if forehead.size > 0:
        gray_forehead = cv2.cvtColor(forehead, cv2.COLOR_BGR2GRAY)
        forehead_var = cv2.Laplacian(gray_forehead, cv2.CV_64F).var()
    else:
        forehead_var = 10.0
        
    lower_var = cv2.Laplacian(gray_lower, cv2.CV_64F).var()
    
    # Darkness and saturation in lower face
    hsv_lower = cv2.cvtColor(lower_face, cv2.COLOR_BGR2HSV)
    val_lower = np.mean(hsv_lower[:, :, 2])
    
    # Texture ratio
    texture_ratio = lower_var / max(1.0, forehead_var)
    density_metric = min(1.0, max(0.0, (texture_ratio - 1.0) / 4.0 + (140.0 - val_lower) / 200.0))
    
    if density_metric > 0.60:
        classification = "TRIMMED_FULL_BEARD"
    elif density_metric > 0.35:
        classification = "SHORT_BOXED_BEARD_OR_HEAVY_STUBBLE"
    elif density_metric > 0.20:
        classification = "LIGHT_STUBBLE"
    else:
        classification = "CLEAN_SHAVEN_OR_MINIMAL"
        
    return {
        "beard_density_score": round(float(density_metric), 3),
        "texture_variance_lower": round(float(lower_var), 2),
        "beard_classification": classification
    }

def process_all():
    print("=" * 65)
    print("MD SADIQUE AMIN - ULTRA PRO MAX BIOMETRIC DEEP SCANNER")
    print("=" * 65)
    
    image_paths = []
    # Include reference profile photos
    for ref_name in ["amin-profile-main.webp", "amin-profile-photo-1.jpeg"]:
        p = AMIN_IMAGES_DIR / ref_name
        if p.exists():
            image_paths.append((str(p), "REFERENCE_PORTRAIT"))
            
    # Include all 372 photos in my_single_photos
    for p in sorted(PHOTOS_DIR.iterdir()):
        if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp", ".bmp"]:
            image_paths.append((str(p), "PERSONAL_SINGLE_PHOTO"))
            
    print(f"Total photos queued for exhaustive analysis: {len(image_paths)}")
    
    records = []
    all_embeddings = []
    
    start_time = time.time()
    for idx, (img_path, category) in enumerate(image_paths):
        fname = os.path.basename(img_path)
        img = safe_imread(img_path)
        if img is None:
            continue
            
        ih, iw, _ = img.shape
        scale = 1.0
        if max(ih, iw) > 1600:
            scale = 1600 / max(ih, iw)
            img_detect = cv2.resize(img, (int(iw * scale), int(ih * scale)), interpolation=cv2.INTER_AREA)
        else:
            img_detect = img
            
        dh, dw, _ = img_detect.shape
        detector.setInputSize((dw, dh))
        _, faces = detector.detect(img_detect)
        
        if faces is None or len(faces) == 0:
            continue
            
        # Select primary face
        best_face = max(faces, key=lambda f: f[-1])
        if best_face[-1] < 0.65:
            continue
            
        # Unscale face box and landmarks
        face_scaled = best_face.copy()
        if scale != 1.0:
            face_scaled[0:4] /= scale
            face_scaled[4:14] /= scale
            
        bx, by, bw, bh = face_scaled[0:4]
        # Landmarks: Right Eye, Left Eye, Nose, Right Mouth, Left Mouth
        re = (float(face_scaled[4]), float(face_scaled[5]))
        le = (float(face_scaled[6]), float(face_scaled[7]))
        nose = (float(face_scaled[8]), float(face_scaled[9]))
        rm = (float(face_scaled[10]), float(face_scaled[11]))
        lm = (float(face_scaled[12]), float(face_scaled[13]))
        
        # 128D Embedding extraction
        aligned = recognizer.alignCrop(img, face_scaled)
        feat = recognizer.feature(aligned)
        feat_list = [round(float(x), 5) for x in feat.flatten()]
        all_embeddings.append(feat)
        
        # 3D Head Pose
        landmarks_5 = [re, le, nose, rm, lm]
        pitch, yaw, roll = estimate_head_pose(landmarks_5, iw, ih)
        
        # Determine 3D view orientation
        if abs(yaw) <= 12.0 and abs(pitch) <= 12.0:
            view_angle = "FRONTAL_0_DEG"
        elif 12.0 < yaw <= 35.0:
            view_angle = "QUARTER_RIGHT_25_DEG"
        elif yaw > 35.0:
            view_angle = "PROFILE_RIGHT_60_DEG"
        elif -35.0 <= yaw < -12.0:
            view_angle = "QUARTER_LEFT_25_DEG"
        elif yaw < -35.0:
            view_angle = "PROFILE_LEFT_60_DEG"
        elif pitch > 12.0:
            view_angle = "HIGH_ANGLE_DOWNWARD_PITCH"
        else:
            view_angle = "LOW_ANGLE_UPWARD_PITCH"
            
        # Geometric metrics
        ipd = math.hypot(le[0] - re[0], le[1] - re[1])
        mouth_width = math.hypot(lm[0] - rm[0], lm[1] - rm[1])
        eye_midpoint = ((re[0] + le[0]) / 2.0, (re[1] + le[1]) / 2.0)
        mouth_midpoint = ((rm[0] + lm[0]) / 2.0, (rm[1] + lm[1]) / 2.0)
        eye_to_mouth = math.hypot(mouth_midpoint[0] - eye_midpoint[0], mouth_midpoint[1] - eye_midpoint[1])
        eye_to_nose = math.hypot(nose[0] - eye_midpoint[0], nose[1] - eye_midpoint[1])
        nose_to_mouth = math.hypot(mouth_midpoint[0] - nose[0], mouth_midpoint[1] - nose[1])
        
        fwhr = float(bw) / max(1.0, float(bh))
        ipd_ratio = ipd / max(1.0, float(bw))
        mouth_ratio = mouth_width / max(1.0, float(bw))
        
        # Color sampling points
        # Forehead (above eye midpoint)
        forehead_pt = (eye_midpoint[0], max(0, eye_midpoint[1] - 0.35 * bh))
        forehead_color = sample_patch_color(img, forehead_pt[0], forehead_pt[1], radius=max(4, int(0.04 * bw)))
        
        # Right cheek & Left cheek
        r_cheek_pt = (max(0, re[0] - 0.25 * bw), (re[1] + rm[1]) / 2.0)
        l_cheek_pt = (min(iw, le[0] + 0.25 * bw), (le[1] + lm[1]) / 2.0)
        r_cheek_color = sample_patch_color(img, r_cheek_pt[0], r_cheek_pt[1], radius=max(4, int(0.03 * bw)))
        l_cheek_color = sample_patch_color(img, l_cheek_pt[0], l_cheek_pt[1], radius=max(4, int(0.03 * bw)))
        
        # Nose bridge color
        nose_color = sample_patch_color(img, nose[0], (eye_midpoint[1] + nose[1]) / 2.0, radius=max(3, int(0.02 * bw)))
        
        # Lip color
        lip_color = sample_patch_color(img, mouth_midpoint[0], mouth_midpoint[1], radius=max(3, int(0.025 * bw)))
        
        # Eye / Iris sample
        r_eye_color = sample_patch_color(img, re[0], re[1], radius=max(2, int(0.015 * bw)))
        
        # Hair sample (above forehead)
        hair_pt = (eye_midpoint[0], max(0, by - 0.1 * bh))
        hair_color = sample_patch_color(img, hair_pt[0], hair_pt[1], radius=max(4, int(0.03 * bw)))
        
        # Beard & Facial Hair
        beard_data = analyze_facial_hair(img, (bx, by, bw, bh), landmarks_5)
        
        # ITA & Skin classification
        ita = 0.0
        fitz = "Type IV (Tan / Olive / Moderate Brown)"
        if forehead_color and forehead_color["lab"]:
            ita = compute_ita(forehead_color["lab"][0], forehead_color["lab"][2])
            fitz = fitzpatrick_type(ita)
            
        record = {
            "filename": fname,
            "category": category,
            "image_dimensions": [iw, ih],
            "face_bounding_box": [round(float(bx), 1), round(float(by), 1), round(float(bw), 1), round(float(bh), 1)],
            "detection_confidence": round(float(best_face[-1]), 4),
            "view_angle_category": view_angle,
            "head_pose_euler": {
                "pitch_deg": round(pitch, 2),
                "yaw_deg": round(yaw, 2),
                "roll_deg": round(roll, 2)
            },
            "landmarks_5pt": {
                "right_eye": [round(re[0], 1), round(re[1], 1)],
                "left_eye": [round(le[0], 1), round(le[1], 1)],
                "nose_tip": [round(nose[0], 1), round(nose[1], 1)],
                "right_mouth_corner": [round(rm[0], 1), round(rm[1], 1)],
                "left_mouth_corner": [round(lm[0], 1), round(lm[1], 1)]
            },
            "geometric_ratios": {
                "fwhr_facial_width_to_height": round(fwhr, 4),
                "interpupillary_distance_px": round(ipd, 2),
                "ipd_to_face_width_ratio": round(ipd_ratio, 4),
                "mouth_width_px": round(mouth_width, 2),
                "mouth_to_face_width_ratio": round(mouth_ratio, 4),
                "eye_to_mouth_distance_px": round(eye_to_mouth, 2),
                "eye_to_nose_distance_px": round(eye_to_nose, 2),
                "nose_to_mouth_distance_px": round(nose_to_mouth, 2)
            },
            "colorimetry": {
                "forehead_skin": forehead_color,
                "right_cheek_skin": r_cheek_color,
                "left_cheek_skin": l_cheek_color,
                "nose_bridge": nose_color,
                "lip_vermilion": lip_color,
                "iris_pupil": r_eye_color,
                "hair": hair_color,
                "individual_typology_angle_ita": round(ita, 2),
                "fitzpatrick_scale": fitz
            },
            "facial_hair": beard_data,
            "embedding_128d": feat_list
        }
        records.append(record)
        
        if (idx + 1) % 50 == 0 or (idx + 1) == len(image_paths):
            print(f"Progress: Processed {idx + 1} / {len(image_paths)} images...")
            
    # Calculate global statistical aggregate
    print("\nComputing Population Biometric Aggregates across all photos...")
    all_fwhr = [r["geometric_ratios"]["fwhr_facial_width_to_height"] for r in records]
    all_ipd_ratio = [r["geometric_ratios"]["ipd_to_face_width_ratio"] for r in records]
    all_mouth_ratio = [r["geometric_ratios"]["mouth_to_face_width_ratio"] for r in records]
    all_ita = [r["colorimetry"]["individual_typology_angle_ita"] for r in records if r["colorimetry"]["forehead_skin"]]
    all_beard_scores = [r["facial_hair"]["beard_density_score"] for r in records]
    
    # Calculate Centroid Embedding
    all_feats_np = np.vstack(all_embeddings)
    centroid_feat = np.mean(all_feats_np, axis=0)
    centroid_norm = centroid_feat / np.linalg.norm(centroid_feat)
    centroid_list = [round(float(x), 6) for x in centroid_norm.flatten()]
    
    # View angles breakdown
    from collections import Counter
    view_counts = Counter(r["view_angle_category"] for r in records)
    beard_counts = Counter(r["facial_hair"]["beard_classification"] for r in records)
    fitz_counts = Counter(r["colorimetry"]["fitzpatrick_scale"] for r in records)
    
    # Average Skin Lab
    valid_forehead_labs = [r["colorimetry"]["forehead_skin"]["lab"] for r in records if r["colorimetry"]["forehead_skin"]]
    avg_l = float(np.mean([l[0] for l in valid_forehead_labs]))
    avg_a = float(np.mean([l[1] for l in valid_forehead_labs]))
    avg_b = float(np.mean([l[2] for l in valid_forehead_labs]))
    
    valid_lip_rgbs = [r["colorimetry"]["lip_vermilion"]["rgb"] for r in records if r["colorimetry"]["lip_vermilion"]]
    avg_lip_r = float(np.mean([c[0] for c in valid_lip_rgbs]))
    avg_lip_g = float(np.mean([c[1] for c in valid_lip_rgbs]))
    avg_lip_b = float(np.mean([c[2] for c in valid_lip_rgbs]))
    
    valid_hair_rgbs = [r["colorimetry"]["hair"]["rgb"] for r in records if r["colorimetry"]["hair"]]
    avg_hair_r = float(np.mean([c[0] for c in valid_hair_rgbs]))
    avg_hair_g = float(np.mean([c[1] for c in valid_hair_rgbs]))
    avg_hair_b = float(np.mean([c[2] for c in valid_hair_rgbs]))
    
    summary_data = {
        "metadata": {
            "subject_name": "Md Sadique Amin",
            "total_images_analyzed": len(records),
            "processing_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "ai_engineer_level": "Ultra Pro Max Multi-Spectral Deep Biometric Engineering v1000+"
        },
        "aggregate_biometric_statistics": {
            "facial_width_to_height_ratio_fwhr": {
                "mean": round(float(np.mean(all_fwhr)), 4),
                "std_dev": round(float(np.std(all_fwhr)), 4),
                "median": round(float(np.median(all_fwhr)), 4),
                "min": round(float(np.min(all_fwhr)), 4),
                "max": round(float(np.max(all_fwhr)), 4)
            },
            "interpupillary_to_face_width_ratio": {
                "mean": round(float(np.mean(all_ipd_ratio)), 4),
                "std_dev": round(float(np.std(all_ipd_ratio)), 4),
                "median": round(float(np.median(all_ipd_ratio)), 4)
            },
            "mouth_to_face_width_ratio": {
                "mean": round(float(np.mean(all_mouth_ratio)), 4),
                "std_dev": round(float(np.std(all_mouth_ratio)), 4),
                "median": round(float(np.median(all_mouth_ratio)), 4)
            },
            "individual_typology_angle_ita": {
                "mean": round(float(np.mean(all_ita)), 2),
                "std_dev": round(float(np.std(all_ita)), 2),
                "dominant_fitzpatrick_scale": fitz_counts.most_common(1)[0][0]
            },
            "average_color_coordinates": {
                "skin_forehead_cielab": [round(avg_l, 2), round(avg_a, 2), round(avg_b, 2)],
                "skin_forehead_dominant_hex": rgb_to_hex(
                    np.mean([r["colorimetry"]["forehead_skin"]["rgb"][0] for r in records if r["colorimetry"]["forehead_skin"]]),
                    np.mean([r["colorimetry"]["forehead_skin"]["rgb"][1] for r in records if r["colorimetry"]["forehead_skin"]]),
                    np.mean([r["colorimetry"]["forehead_skin"]["rgb"][2] for r in records if r["colorimetry"]["forehead_skin"]])
                ),
                "lip_vermilion_mean_rgb": [round(avg_lip_r, 1), round(avg_lip_g, 1), round(avg_lip_b, 1)],
                "lip_vermilion_hex": rgb_to_hex(avg_lip_r, avg_lip_g, avg_lip_b),
                "hair_eyebrow_beard_mean_rgb": [round(avg_hair_r, 1), round(avg_hair_g, 1), round(avg_hair_b, 1)],
                "hair_hex": rgb_to_hex(avg_hair_r, avg_hair_g, avg_hair_b)
            },
            "view_angles_distribution": dict(view_counts),
            "beard_states_distribution": dict(beard_counts),
            "fitzpatrick_distribution": dict(fitz_counts),
            "master_centroid_128d_embedding": centroid_list
        },
        "per_image_biometric_records": records
    }
    
    with open(OUTPUT_JSON, "w", encoding="utf-8") as jf:
        json.dump(summary_data, jf, indent=2, ensure_ascii=False)
        
    elapsed = time.time() - start_time
    print(f"\nCOMPLETED IN {elapsed:.2f} seconds!")
    print(f"Total valid face records analyzed: {len(records)}")
    print(f"Biometrics database successfully written to: {OUTPUT_JSON}")

if __name__ == "__main__":
    process_all()
