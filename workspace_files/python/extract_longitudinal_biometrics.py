import cv2
import numpy as np
import os
import glob
import json
from pathlib import Path

BASE_DIR = Path(r"D:\current using file\Mine\Md Sadique Amin")
MODELS_DIR = BASE_DIR / "models"
YUNET_PATH = MODELS_DIR / "face_detection_yunet_2023mar.onnx"
SFACE_PATH = MODELS_DIR / "face_recognition_sface_2021dec.onnx"

def get_yunet_detector():
    return cv2.FaceDetectorYN.create(
        model=str(YUNET_PATH),
        config="",
        input_size=(640, 640),
        score_threshold=0.6,
        nms_threshold=0.3,
        top_k=1000
    )

def get_sface_recognizer():
    return cv2.FaceRecognizerSF.create(
        model=str(SFACE_PATH),
        config=""
    )

def analyze_cohort_photos():
    detector = get_yunet_detector()
    recognizer = get_sface_recognizer()

    cohort_sources = {
        "age_18_19_year_2021": glob.glob(r"D:\My_Self_Details\mobile_material\DCIM\Camera\IMG_2021*.jpg")[:40],
        "age_20_year_2022": (glob.glob(str(BASE_DIR / "my_single_photos" / "*2022*.webp")) + glob.glob(str(BASE_DIR / "my_single_photos" / "*2022*.jpg")))[:40],
        "age_21_22_year_2023": (glob.glob(str(BASE_DIR / "my_single_photos" / "*2023*.jpg")) + glob.glob(str(BASE_DIR / "my_single_photos" / "*2023*.webp")))[:40],
        "age_24_year_2026": (glob.glob(str(BASE_DIR / "scratch" / "current_2026_face_references" / "*.jpg")) + glob.glob(str(BASE_DIR / "scratch" / "whatsapp_analysis" / "*.jpg")))[:40]
    }

    cohort_results = {}

    for cohort_name, file_list in cohort_sources.items():
        print(f"--> Processing cohort: {cohort_name} ({len(file_list)} candidate images)...", flush=True)
        records = []
        for img_path in file_list:
            if len(records) >= 15:
                break
            try:
                img = cv2.imread(img_path)
                if img is None:
                    continue
                orig_h, orig_w = img.shape[:2]
                scale = 640.0 / max(orig_h, orig_w)
                if scale < 1.0:
                    new_w, new_h = int(orig_w * scale), int(orig_h * scale)
                    resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
                else:
                    resized = img
                    new_w, new_h = orig_w, orig_h
                    scale = 1.0

                detector.setInputSize((new_w, new_h))
                _, faces = detector.detect(resized)
                if faces is None or len(faces) == 0:
                    continue

                face = faces[0]
                conf = float(face[-1])
                if conf < 0.70:
                    continue

                # Scale back to original
                bbox = [int(face[0] / scale), int(face[1] / scale), int(face[2] / scale), int(face[3] / scale)]
                bx, by, bw, bh = bbox
                if bw < 50 or bh < 50:
                    continue

                lm = (face[4:14].reshape((5, 2)) / scale).astype(int)
                re_pt, le_pt, nose_pt, rm_pt, lm_pt = lm

                # Geometric ratios
                ipd = np.linalg.norm(re_pt - le_pt)
                mouth_w = np.linalg.norm(rm_pt - lm_pt)
                fwhr = bw / float(bh) if bh > 0 else 0.75
                ipd_ratio = ipd / float(bw) if bw > 0 else 0.45
                mouth_ratio = mouth_w / float(bw) if bw > 0 else 0.35

                # Forehead skin color
                fh_y1 = max(0, by + int(0.12 * bh))
                fh_y2 = min(orig_h, by + int(0.24 * bh))
                fh_x1 = max(0, bx + int(0.35 * bw))
                fh_x2 = min(orig_w, bx + int(0.65 * bw))
                fh_crop = img[fh_y1:fh_y2, fh_x1:fh_x2]
                
                skin_bgr = [140, 140, 140]
                ita = 26.0
                if fh_crop.size > 0:
                    skin_bgr = np.mean(fh_crop, axis=(0, 1)).tolist()
                    b, g, r = skin_bgr
                    lab = cv2.cvtColor(np.uint8([[[int(b), int(g), int(r)]]]), cv2.COLOR_BGR2LAB)[0][0]
                    L, a, b_val = float(lab[0]) * 100 / 255.0, float(lab[1]) - 128.0, float(lab[2]) - 128.0
                    ita = (np.arctan((L - 50.0) / max(0.1, b_val)) * 180.0 / np.pi) if b_val != 0 else 25.0

                # Beard region
                bd_y1 = max(0, by + int(0.70 * bh))
                bd_y2 = min(orig_h, by + int(0.98 * bh))
                bd_x1 = max(0, bx + int(0.20 * bw))
                bd_x2 = min(orig_w, bx + int(0.80 * bw))
                bd_crop = img[bd_y1:bd_y2, bd_x1:bd_x2]
                bd_var = 0.0
                bd_lum = 128.0
                if bd_crop.size > 0:
                    bd_gray = cv2.cvtColor(bd_crop, cv2.COLOR_BGR2GRAY)
                    bd_var = float(cv2.Laplacian(bd_gray, cv2.CV_64F).var())
                    bd_lum = float(np.mean(bd_gray))

                records.append({
                    "fn": os.path.basename(img_path),
                    "confidence": conf,
                    "fwhr": fwhr,
                    "ipd_ratio": ipd_ratio,
                    "mouth_ratio": mouth_ratio,
                    "skin_rgb": [int(skin_bgr[2]), int(skin_bgr[1]), int(skin_bgr[0])],
                    "ita": ita,
                    "beard_texture_variance": bd_var,
                    "beard_mean_luminance": bd_lum
                })
                print(f"   [+] {os.path.basename(img_path)}: fWHR={fwhr:.3f}, ITA={ita:.1f}°, BeardVar={bd_var:.1f}", flush=True)
            except Exception as e:
                continue

        print(f"Extracted {len(records)} records for {cohort_name}", flush=True)
        if records:
            fwhrs = [r["fwhr"] for r in records]
            ipds = [r["ipd_ratio"] for r in records]
            mws = [r["mouth_ratio"] for r in records]
            itas = [r["ita"] for r in records]
            bd_vars = [r["beard_texture_variance"] for r in records]
            bd_lums = [r["beard_mean_luminance"] for r in records]

            cohort_results[cohort_name] = {
                "sample_count": len(records),
                "fwhr_mean": float(np.mean(fwhrs)),
                "fwhr_std": float(np.std(fwhrs)),
                "ipd_ratio_mean": float(np.mean(ipds)),
                "ipd_ratio_std": float(np.std(ipds)),
                "mouth_ratio_mean": float(np.mean(mws)),
                "mouth_ratio_std": float(np.std(mws)),
                "ita_mean": float(np.mean(itas)),
                "beard_texture_variance_mean": float(np.mean(bd_vars)),
                "beard_luminance_mean": float(np.mean(bd_lums)),
                "samples": records[:5]
            }

    out_file = BASE_DIR / "workspace_files" / "json" / "longitudinal_age_biometrics.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(cohort_results, f, indent=2)
    print(f"--> Successfully saved longitudinal biometrics to {out_file}", flush=True)

if __name__ == "__main__":
    analyze_cohort_photos()
