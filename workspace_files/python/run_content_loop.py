import sys
import subprocess
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent.parent / "engines" / "md_sadique_amin_autonomous_content_loop.py"
if not TARGET.exists():
    print(f"[-] Target loop engine not found at: {TARGET}")
    sys.exit(1)

subprocess.run([sys.executable, str(TARGET)] + sys.argv[1:], cwd=str(TARGET.parent.parent))
