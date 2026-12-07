# -*- coding: utf-8 -*-
"""Md Sadique Amin Standalone Ecosystem CLI."""
import argparse
import os
from pathlib import Path
from engines.daily_master_face_engine import DailyMasterFaceEngine

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Md Sadique Amin Standalone Studio CLI")
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=["status", "face", "verify", "enterprise", "localize", "api", "architecture", "publora"],
    )
    args = parser.parse_args()

    if args.command == "status":
        print(f"Workspace : {ROOT}")
        print(f"Specs     : {(ROOT / 'workspace_files' / 'json' / 'final_face_biometrics_2026.json').exists()}")
        print(f"Avatar    : {(ROOT / 'final_photos' / 'sadique_profile_permanent.jpg').exists()}")
        print(f"Refs      : {len(list((ROOT / 'final_face_references').glob('*.jpg')))} files")
        print(f"DB        : {(ROOT / 'data' / 'md_sadique_amin_production_ledger.db').exists()}")
        print(f"Clones    : {len([p for p in (ROOT / 'third_party').iterdir() if p.is_dir()]) if (ROOT / 'third_party').exists() else 0} upstream repos")
    elif args.command == "face":
        eng = DailyMasterFaceEngine()
        print("Daily clean anchor prepared:", eng.ensure_today_master_face())
    elif args.command == "verify":
        import subprocess, sys
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=str(ROOT))
    elif args.command == "enterprise":
        from integrations.enterprise_hub import main as enterprise_main
        enterprise_main()
    elif args.command == "localize":
        from integrations.moneyprinter_enterprise import moneyprinter_enterprise
        import json
        print(json.dumps(moneyprinter_enterprise.diagnostics(), indent=2, ensure_ascii=False))
    elif args.command == "api":
        import uvicorn
        uvicorn.run("integrations.enterprise_api_server:app", host="127.0.0.1", port=8090, reload=False)
    elif args.command == "architecture":
        import json
        from core.container import service_container
        from core.contracts import ContentPipelineRequest
        from core.saga_orchestrator import saga_orchestrator
        dry = saga_orchestrator.execute_plan_and_verify(
            ContentPipelineRequest(topic="Enterprise System Design Health Probe", dry_run=True)
        )
        print(json.dumps({"container": service_container.summary(), "saga_probe": dry}, indent=2))
    elif args.command == "publora":
        import json
        from integrations.publora_enterprise_adapter import publora_enterprise_adapter
        print(json.dumps(publora_enterprise_adapter.diagnostics(live_probe=True), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
