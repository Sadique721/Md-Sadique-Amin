# -*- coding: utf-8 -*-
"""
Unified Enterprise Hub for Md Sadique Amin
==========================================
Aggregates diagnostics and orchestration entrypoints across all 6 integrated
upstream repositories:
1. rushindrasinha/youtube-shorts-pipeline (Image 1 -> Verticals v3)
2. harry0703/MoneyPrinterTurbo (Image 2 -> Localized EN/HI/Hinglish Video Engine)
3. gitroomhq/postiz-app (Image 3 -> Unified Multi-Channel REST v1 + MCP Outbox)
4. RayVentura/ShortGPT (Modular JSON EditingEngine Step DAG)
5. deepinsight/insightface + 6. instantX-research/InstantID (YuNet + SFace + 5-pt Landmark Gate)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from integrations.biometric_enterprise_gate import enterprise_biometric_gate
from integrations.moneyprinter_enterprise import moneyprinter_enterprise
from integrations.postiz_enterprise_publisher import postiz_enterprise_publisher
from integrations.publora_enterprise_adapter import publora_enterprise_adapter
from integrations.shortgpt_enterprise import shortgpt_enterprise
from integrations.verticals_enterprise_bridge import verticals_bridge
from core.container import service_container


def collect_enterprise_status() -> Dict[str, Any]:
    return {
        "project": "Md Sadique Amin Standalone Enterprise Ecosystem",
        "system_design_architecture": service_container.summary(),
        "biometrics_insightface_instantid": enterprise_biometric_gate.diagnostics(),
        "verticals_v3_image1": verticals_bridge.diagnostics(),
        "moneyprinter_localized_image2": moneyprinter_enterprise.diagnostics(),
        "postiz_distribution_image3": postiz_enterprise_publisher.diagnostics(),
        "publora_cloud_companion": publora_enterprise_adapter.diagnostics(live_probe=False),
        "shortgpt_editing_engine": shortgpt_enterprise.diagnostics(),
    }


def main() -> None:
    report = collect_enterprise_status()
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
