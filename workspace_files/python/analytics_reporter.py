import sys
import subprocess
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent.parent / "engines" / "analytics_reporter.py"
if not TARGET.exists():
    print(f"[-] Target engine not found at: {TARGET}")
    sys.exit(1)

subprocess.run([sys.executable, str(TARGET)] + sys.argv[1:], cwd=str(TARGET.parent.parent))
