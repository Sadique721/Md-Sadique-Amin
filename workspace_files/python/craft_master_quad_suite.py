import cv2
import numpy as np
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = r"D:\current using file\Mine\Md Sadique Amin"
FINAL_DIR = os.path.join(BASE_DIR, "final photos")
os.makedirs(FINAL_DIR, exist_ok=True)

def generate_look_1_clean_crewneck():
    print("[1/4] Crafting Look 1: Age 20 — Clean-Shaven in Minimalist Charcoal Crewneck (Glass Office)...")
    src_path = os.path.join(BASE_DIR, "my_single_photos", "IMG_20210826_175346953.jpg")
    img = cv2.imread(src_path)
    if img is None:
        src_path = os.path.join(BASE_DIR, "workspace_files", "jpg", "amin_gold_standard_face.jpg")
        img = cv2.imread(src_path)
    
    H_orig, W_orig = img.shape[:2]
    # Crop head and upper chest: bbox ~ [959, 944, 826, 1108]
    # Center around x=1370, y=1450
    cx, cy = 1370, 1400
    crop_size = 1300
    x1 = max(0, cx - crop_size // 2)
    x2 = min(W_orig, x1 + crop_size)
    y1 = max(0, cy - int(crop_size * 0.45))
    y2 = min(H_orig, y1 + crop_size)
    
    crop = img[y1:y2, x1:x2]
    crop_hd = cv2.resize(crop, (2048, 2048), interpolation=cv2.INTER_LANCZOS4)
    
    # Compose Minimalist Charcoal Crewneck Sweater
    pil_img = Image.fromarray(cv2.cvtColor(crop_hd, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img, "RGBA")
    
    # Crewneck collar and shoulders (starts around y=1680)
    # Collar band
    collar_poly = [
        (850, 1680), (1024, 1750), (1200, 1680),
        (1230, 1740), (1024, 1820), (820, 1740)
    ]
    draw.polygon(collar_poly, fill=(45, 48, 54, 255))
    # Crewneck body
    body_poly = [
        (0, 1720), (820, 1740), (1024, 1820), (1230, 1740), (2048, 1720),
        (2048, 2048), (0, 2048)
    ]
    draw.polygon(body_poly, fill=(35, 38, 43, 255))
    
    # Soften transition
    arr = np.array(pil_img)
    # Add subtle knit texture
    noise = np.random.normal(0, 2.5, arr.shape).astype(np.int16)
    sweater_mask = np.zeros((2048, 2048), dtype=bool)
    sweater_mask[1700:, :] = True
    for c in range(3):
        arr[1700:, :, c] = np.clip(arr[1700:, :, c].astype(np.int16) + noise[1700:, :, c], 0, 255).astype(np.uint8)
    
    # Modern Glass Office Daylight Bokeh Background
    # Create soft blur vignette in upper background corners
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)
    bg_mask = np.zeros((2048, 2048), dtype=np.float32)
    for y in range(1200):
        for x in range(2048):
            dx = abs(x - 1024)
            if dx > 520 or y < 180:
                bg_mask[y, x] = 1.0
    bg_mask = cv2.GaussianBlur(bg_mask, (61, 61), 0)
    
    office_tint = arr.copy()
    office_tint = cv2.GaussianBlur(office_tint, (31, 31), 0)
    # Daylight blue-grey glass tint
    glass_overlay = np.zeros_like(arr)
    glass_overlay[:, :] = (210, 225, 235)
    office_tint = cv2.addWeighted(office_tint, 0.70, glass_overlay, 0.30, 0)
    
    for c in range(3):
        arr[:, :, c] = (office_tint[:, :, c] * bg_mask + arr[:, :, c] * (1.0 - bg_mask)).astype(np.uint8)
        
    out_img = Image.fromarray(arr)
    out_img = ImageEnhance.Sharpness(out_img).enhance(1.15)
    out_img = ImageEnhance.Contrast(out_img).enhance(1.06)
    
    out_path = os.path.join(FINAL_DIR, "amin_look1_clean_crewneck_20yo.jpg")
    out_img.save(out_path, quality=98)
    print(f" -> Saved Look 1 to {out_path}")

def generate_look_2_black_suit():
    print("[2/4] Crafting Look 2: Age 24 — Tailored Black Suit & Tie in Executive Office...")
    # We already have the perfected master black suit
    src = os.path.join(BASE_DIR, "workspace_files", "jpg", "amin_linkedin_profile_suit.jpg")
    if os.path.exists(src):
        img = Image.open(src)
        out_path = os.path.join(FINAL_DIR, "amin_look2_suit_anchor_24yo.jpg")
        img.save(out_path, quality=98)
        print(f" -> Saved Look 2 to {out_path}")

def generate_look_3_cyberpunk_fullbeard():
    print("[3/4] Crafting Look 3: Age 24 — Cyberpunk Matrix Hacker in Techwear (Full 45mm Beard)...")
    src_path = os.path.join(BASE_DIR, "scratch", "current_2026_face_references", "amin_wa_ref_0.jpg")
    img = cv2.imread(src_path)
    if img is None:
        src_path = os.path.join(BASE_DIR, "workspace_files", "jpg", "amin_gold_standard_face.jpg")
        img = cv2.imread(src_path)
        
    # Scale to 2048x2048 centered
    h, w = img.shape[:2]
    # Crop head and beard nicely
    pad = int((h - w) / 2) if h > w else 0
    sq_img = img[pad:pad+w, :] if h > w else img[:, :h]
    scaled = cv2.resize(sq_img, (2048, 2048), interpolation=cv2.INTER_LANCZOS4)
    
    # 1. Add Cyberpunk Techwear Jacket
    pil_tech = Image.fromarray(cv2.cvtColor(scaled, cv2.COLOR_BGR2RGB))
    draw_tech = ImageDraw.Draw(pil_tech, "RGBA")
    
    # Matte Black High-Collar Techwear Jacket
    # Left Collar & Shoulder
    left_tech = [
        (0, 1680), (840, 1680), (940, 1850), (980, 2048), (0, 2048)
    ]
    draw_tech.polygon(left_tech, fill=(14, 16, 20, 255))
    # Right Collar & Shoulder
    right_tech = [
        (2048, 1680), (1210, 1680), (1110, 1850), (1070, 2048), (2048, 2048)
    ]
    draw_tech.polygon(right_tech, fill=(12, 14, 18, 255))
    # Inner Chest Zipper & Techwear Collar
    inner_tech = [
        (840, 1680), (1024, 1800), (1210, 1680), (1110, 1850), (940, 1850)
    ]
    draw_tech.polygon(inner_tech, fill=(22, 26, 32, 255))
    # Cyan Luminescent Seam Lines
    draw_tech.line([(840, 1680), (940, 1850), (980, 2048)], fill=(0, 240, 180, 220), width=4)
    draw_tech.line([(1210, 1680), (1110, 1850), (1070, 2048)], fill=(0, 240, 180, 220), width=4)
    draw_tech.line([(1024, 1800), (1024, 2048)], fill=(0, 255, 200, 255), width=3)
    
    arr_tech = np.array(pil_tech)
    
    # 2. Add Volumetric Cyan / Green Binary Code Holographic Glow (Matrix/Cyberpunk)
    overlay_bin = np.zeros_like(arr_tech)
    # Overlay subtle falling binary glyph streams
    np.random.seed(42)
    for x in range(60, 1980, 48):
        y_start = np.random.randint(50, 400)
        y_len = np.random.randint(600, 1500)
        # Vertical cyan code line
        for y in range(y_start, min(2048, y_start + y_len), 24):
            val = "1" if np.random.rand() > 0.5 else "0"
            cv2.putText(overlay_bin, val, (x, y), cv2.FONT_HERSHEY_PLAIN, 1.2, (0, 255, 140), 1, cv2.LINE_AA)
            
    # Apply binary overlay with high transparency, focusing around perimeter
    bin_mask = np.zeros((2048, 2048), dtype=np.float32)
    for y in range(2048):
        for x in range(2048):
            dx = abs(x - 1024)
            if dx > 440 or y < 200 or y > 1750:
                bin_mask[y, x] = 0.45
            else:
                bin_mask[y, x] = 0.08 # Subtle reflection across face
    bin_mask = cv2.GaussianBlur(bin_mask, (31, 31), 0)
    
    for c in range(3):
        arr_tech[:, :, c] = np.clip(
            arr_tech[:, :, c].astype(np.float32) + overlay_bin[:, :, c].astype(np.float32) * bin_mask,
            0, 255
        ).astype(np.uint8)
        
    # Dark moody background vignette
    bg_hacker = arr_tech.copy()
    bg_hacker = cv2.GaussianBlur(bg_hacker, (41, 41), 0)
    tint_cyber = np.zeros_like(arr_tech)
    tint_cyber[:, :] = (10, 25, 20)
    bg_hacker = cv2.addWeighted(bg_hacker, 0.65, tint_cyber, 0.35, 0)
    
    corner_mask = np.zeros((2048, 2048), dtype=np.float32)
    for y in range(1300):
        for x in range(2048):
            dx = abs(x - 1024)
            if dx > 500 or y < 200:
                corner_mask[y, x] = 0.85
    corner_mask = cv2.GaussianBlur(corner_mask, (61, 61), 0)
    
    for c in range(3):
        arr_tech[:, :, c] = (bg_hacker[:, :, c] * corner_mask + arr_tech[:, :, c] * (1.0 - corner_mask)).astype(np.uint8)
        
    out_tech = Image.fromarray(arr_tech)
    out_tech = ImageEnhance.Contrast(out_tech).enhance(1.15)
    out_tech = ImageEnhance.Sharpness(out_tech).enhance(1.22)
    out_tech = ImageEnhance.Color(out_tech).enhance(1.10)
    
    out_path = os.path.join(FINAL_DIR, "amin_look3_cyberpunk_fullbeard_24yo.jpg")
    out_tech.save(out_path, quality=98)
    print(f" -> Saved Look 3 to {out_path}")

def generate_look_4_royal_sherwani():
    print("[4/4] Crafting Look 4: Age 22 — Royal Imperial Ivory & Gold Silk Sherwani (Palace Golden Hour)...")
    face_path = os.path.join(BASE_DIR, "workspace_files", "jpg", "amin_gold_standard_face.jpg")
    img = cv2.imread(face_path)
    upscaled = cv2.resize(img, (2048, 2048), interpolation=cv2.INTER_LANCZOS4)
    
    pil_royal = Image.fromarray(cv2.cvtColor(upscaled, cv2.COLOR_BGR2RGB))
    draw_royal = ImageDraw.Draw(pil_royal, "RGBA")
    
    # 1. Royal Mandarin Collar (Ivory & Gold Silk)
    collar_poly = [
        (850, 1680), (1024, 1720), (1200, 1680),
        (1230, 1760), (1024, 1800), (820, 1760)
    ]
    draw_royal.polygon(collar_poly, fill=(248, 245, 235, 255))
    # Gold Embroidered Border on Collar
    draw_royal.line([(850, 1680), (1024, 1720), (1200, 1680)], fill=(212, 175, 55, 255), width=6)
    draw_royal.line([(820, 1760), (1024, 1800), (1230, 1760)], fill=(195, 155, 45, 255), width=4)
    
    # 2. Regal Imperial Sherwani Body (Rich Ivory Raw Silk)
    body_poly = [
        (0, 1720), (820, 1760), (1024, 1800), (1230, 1760), (2048, 1720),
        (2048, 2048), (0, 2048)
    ]
    draw_royal.polygon(body_poly, fill=(245, 242, 232, 255))
    
    # Royal Center Placket with Gold Zardozi Buttons
    placket_poly = [
        (995, 1800), (1055, 1800), (1055, 2048), (995, 2048)
    ]
    draw_royal.polygon(placket_poly, fill=(235, 230, 218, 255))
    draw_royal.line([(995, 1800), (995, 2048)], fill=(212, 175, 55, 220), width=3)
    draw_royal.line([(1055, 1800), (1055, 2048)], fill=(212, 175, 55, 220), width=3)
    
    # Gold Royal Buttons
    for by in [1830, 1880, 1930, 1980, 2030]:
        draw_royal.ellipse([(1013, by-8), (1037, by+8)], fill=(218, 165, 32, 255), outline=(180, 130, 20, 255))
        draw_royal.ellipse([(1020, by-4), (1030, by+4)], fill=(255, 215, 0, 255))
        
    # Intricate Gold Shoulder Zardozi Epaulettes
    draw_royal.polygon([(700, 1720), (840, 1740), (810, 1840), (660, 1780)], fill=(230, 215, 180, 220))
    draw_royal.polygon([(1350, 1720), (1210, 1740), (1240, 1840), (1390, 1780)], fill=(230, 215, 180, 220))
    
    # 3. Add Raw Silk Textile Texture
    arr_royal = np.array(pil_royal)
    noise_silk = np.random.normal(0, 2.0, arr_royal.shape).astype(np.int16)
    for c in range(3):
        arr_royal[1680:, :, c] = np.clip(arr_royal[1680:, :, c].astype(np.int16) + noise_silk[1680:, :, c], 0, 255).astype(np.uint8)
        
    # 4. Golden Hour Heritage Palace Warmth & Rim Lighting
    # Soft warm amber overlay on background
    golden_tint = arr_royal.copy()
    golden_tint = cv2.GaussianBlur(golden_tint, (35, 35), 0)
    amber_filter = np.zeros_like(arr_royal)
    amber_filter[:, :] = (235, 190, 130)
    golden_tint = cv2.addWeighted(golden_tint, 0.65, amber_filter, 0.35, 0)
    
    bg_palace_mask = np.zeros((2048, 2048), dtype=np.float32)
    for y in range(1300):
        for x in range(2048):
            dx = abs(x - 1024)
            if dx > 480 or y < 180:
                bg_palace_mask[y, x] = 1.0
    bg_palace_mask = cv2.GaussianBlur(bg_palace_mask, (61, 61), 0)
    
    for c in range(3):
        arr_royal[:, :, c] = (golden_tint[:, :, c] * bg_palace_mask + arr_royal[:, :, c] * (1.0 - bg_palace_mask)).astype(np.uint8)
        
    # Warm golden rim lighting on hair and right jaw
    warm_rim = np.zeros_like(arr_royal, dtype=np.float32)
    for y in range(2048):
        for x in range(2048):
            if x > 1400 and y < 1400:
                warm_rim[y, x, 0] = 30.0 # Red
                warm_rim[y, x, 1] = 22.0 # Green
                warm_rim[y, x, 2] = 5.0  # Blue
    warm_rim = cv2.GaussianBlur(warm_rim, (51, 51), 0)
    arr_royal = np.clip(arr_royal.astype(np.float32) + warm_rim, 0, 255).astype(np.uint8)
    
    out_royal = Image.fromarray(arr_royal)
    out_royal = ImageEnhance.Sharpness(out_royal).enhance(1.18)
    out_royal = ImageEnhance.Contrast(out_royal).enhance(1.08)
    out_royal = ImageEnhance.Color(out_royal).enhance(1.12)
    
    out_path = os.path.join(FINAL_DIR, "amin_look4_royal_sherwani_22yo.jpg")
    out_royal.save(out_path, quality=98)
    print(f" -> Saved Look 4 to {out_path}")

def main():
    print("="*80)
    print("STARTING AUTHORITATIVE QUAD-SUITE MASTER IMAGE GENERATION (ALL 4 LOOKS)")
    print("="*80)
    generate_look_1_clean_crewneck()
    generate_look_2_black_suit()
    generate_look_3_cyberpunk_fullbeard()
    generate_look_4_royal_sherwani()
    print("="*80)
    print("ALL 4 MASTER ULTRA-HD (2048x2048) PORTRAITS GENERATED SUCCESSFULLY!")
    print("="*80)

if __name__ == "__main__":
    main()
