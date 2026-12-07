# -*- coding: utf-8 -*-
"""
Enterprise FastAPI Control Plane & Studio Server for Md Sadique Amin
====================================================================
Serves Stitch Launchpad UI, untouched permanent official avatar bytes,
biometric SFace verification endpoint, 24h analytics, and Postiz outbox telemetry.
Run: uvicorn integrations.enterprise_api_server:app --host 127.0.0.1 --port 8090
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engines.analytics_reporter import collect_24h_metrics
from integrations.biometric_enterprise_gate import PERMANENT_AVATAR_PATH, enterprise_biometric_gate
from integrations.enterprise_hub import collect_enterprise_status
from integrations.postiz_enterprise_publisher import postiz_enterprise_publisher
from integrations.publora_enterprise_adapter import publora_enterprise_adapter
from core.container import service_container
from core.event_bus import domain_event_bus

app = FastAPI(
    title="Md Sadique Amin Enterprise AI & Biometric Studio API",
    version="5.2.0",
)


class BiometricVerifyRequest(BaseModel):
    image_path: str


@app.get("/health")
def health() -> Dict[str, object]:
    return {
        "status": "ok",
        "project": "Md Sadique Amin Standalone Enterprise Ecosystem",
        "permanent_avatar_exists": PERMANENT_AVATAR_PATH.exists(),
    }


@app.get("/", response_class=HTMLResponse)
def launchpad() -> HTMLResponse:
    html_path = PROJECT_ROOT / "web_launchpad.html"
    if not html_path.exists():
        raise HTTPException(status_code=404, detail="web_launchpad.html not found")
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/studio", response_class=HTMLResponse)
def studio_3d() -> HTMLResponse:
    idx_path = PROJECT_ROOT / "index.html"
    if not idx_path.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return HTMLResponse(idx_path.read_text(encoding="utf-8"))


@app.get("/avatar.jpg")
def serve_permanent_avatar() -> FileResponse:
    if not PERMANENT_AVATAR_PATH.exists():
        raise HTTPException(status_code=404, detail="Permanent avatar missing")
    return FileResponse(str(PERMANENT_AVATAR_PATH), media_type="image/jpeg")


@app.get("/favicon.ico")
def serve_favicon() -> FileResponse:
    ico = PROJECT_ROOT / "favicon.ico"
    if not ico.exists():
        raise HTTPException(status_code=404, detail="favicon.ico not found")
    return FileResponse(str(ico), media_type="image/x-icon")


@app.get("/api/enterprise/status")
def enterprise_status() -> Dict[str, object]:
    return collect_enterprise_status()


@app.get("/api/analytics/summary")
def analytics_summary() -> Dict[str, object]:
    return collect_24h_metrics()


@app.post("/api/biometrics/verify")
def verify_biometric(req: BiometricVerifyRequest) -> Dict[str, object]:
    candidate = Path(req.image_path)
    if not candidate.is_absolute():
        candidate = (PROJECT_ROOT / candidate).resolve()
    return enterprise_biometric_gate.verify_image(candidate)


@app.get("/api/postiz/outbox")
def postiz_outbox() -> Dict[str, object]:
    return {
        "outbox_stats": postiz_enterprise_publisher.outbox_stats(),
        "providers_count": len(postiz_enterprise_publisher.list_provider_modules()),
        "base_url": postiz_enterprise_publisher.base_url,
        "live_connected": postiz_enterprise_publisher.is_connected(timeout=1.0),
    }


@app.get("/api/architecture/health")
def architecture_health() -> Dict[str, object]:
    return {
        "architecture": service_container.summary(),
        "recent_events": domain_event_bus.recent_events(limit=15),
    }


@app.get("/api/publora/status")
def publora_status(live: bool = False) -> Dict[str, object]:
    return publora_enterprise_adapter.diagnostics(live_probe=live)
