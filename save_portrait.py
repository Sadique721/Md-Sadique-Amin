import shutil
import os

src_white = r"C:\Users\MD SADIQUE AMIN\.gemini\antigravity-ide\brain\4af000c0-4856-4dc9-a77e-7bb0bd74f401\amin_authentic_master_portrait_white_shirt_1791106115448.jpg"
dst_dir = r"D:\current using file\Mine\Md Sadique Amin\final photos"
os.makedirs(dst_dir, exist_ok=True)
dst_white = os.path.join(dst_dir, "amin_authentic_master_portrait_white_shirt.jpg")

shutil.copy2(src_white, dst_white)
print("Successfully saved white shirt portrait to:", dst_white)
