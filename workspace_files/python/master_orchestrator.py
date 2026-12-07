# -*- coding: utf-8 -*-
"""Md Sadique Amin Standalone Master Orchestrator."""
import sys
from pathlib import Path
_REPO_ROOT = str(Path(__file__).resolve().parent.parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from orchestrator.master_scheduler import *

if __name__ == "__main__":
    print("Md Sadique Amin Master Orchestrator ready (standalone workspace).")
