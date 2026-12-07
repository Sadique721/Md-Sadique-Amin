import os
from pathlib import Path

def find_gemini_details():
    candidates = [
        Path(os.path.expanduser("~")) / ".gemini",
        Path("D:/current using file/Md Sadique Amin"),
        Path("D:/"),
        Path(os.path.expanduser("~")),
    ]
    
    print("Searching for face or profile related files in .gemini and related folders...")
    gemini_path = Path(os.path.expanduser("~")) / ".gemini"
    if gemini_path.exists():
        print(f"Scanning {gemini_path}:")
        try:
            for root, dirs, files in os.walk(gemini_path):
                # Don't recurse too deep into node_modules or cache if any
                dirs[:] = [d for d in dirs if d not in ['.git', 'cache', 'node_modules', 'venv', '.venv']]
                for f in files:
                    lower_f = f.lower()
                    if any(k in lower_f for k in ['face', 'photo', 'profile', 'image', 'sadique', 'amin', 'model', 'onnx', 'xml', 'pt', 'pth', 'embedding', 'detail']):
                        print("Found file:", os.path.join(root, f))
        except Exception as e:
            print("Error scanning .gemini:", e)
    else:
        print(f"{gemini_path} does not exist.")

if __name__ == "__main__":
    find_gemini_details()
