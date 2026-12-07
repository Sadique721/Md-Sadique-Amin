# -*- coding: utf-8 -*-
"""
6-Stage Enterprise Saga Pipeline Coordinator
============================================
Coordinates Discovery -> Localization -> Biometric Identity Gate -> Synthesis Spec ->
Transactional Outbox -> Telemetry with correlation IDs and circuit-breaker safety.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from core.container import ServiceContainer, service_container
from core.contracts import BiometricGateResult, ContentPipelineRequest, PublishReceipt
from core.event_bus import DomainEvent

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PERMANENT_AVATAR = PROJECT_ROOT / "final_photos" / "sadique_profile_permanent.jpg"


class EnterpriseSagaOrchestrator:
    """Executes structured pipeline stages through injected service abstractions."""

    def __init__(self, container: Optional[ServiceContainer] = None) -> None:
        self.container = container or service_container

    def execute_plan_and_verify(self, req: ContentPipelineRequest) -> Dict[str, Any]:
        cid = req.correlation_id or uuid.uuid4().hex[:12]
        bus = self.container.event_bus

        # Stage 1: Topic Harvest / Bilingual Plan
        plan = self.container.breakers["topic_harvest"].call(
            self.container.topic_harvester.build_bilingual_plan,
            req.topic,
            req.niche,
            req.language,
        )
        bus.publish(
            DomainEvent(
                event_type="pipeline.plan_created",
                correlation_id=cid,
                payload={"topic": req.topic, "niche": req.niche, "language": req.language},
            )
        )

        # Stage 2: Biometric Identity & Permanent SHA-256 Lock Gate
        raw_bio = self.container.breakers["biometrics"].call(
            self.container.biometric_gate.verify_image,
            str(PERMANENT_AVATAR),
        )
        bio_res = BiometricGateResult(
            passed=bool(raw_bio.get("passed")),
            backend=str(raw_bio.get("backend", "")),
            sface_cosine=float(raw_bio.get("sface_cosine", 0.0)),
            calibrated_score=float(raw_bio.get("calibrated_score", 0.0)),
            anchor_sha256_valid=bool(raw_bio.get("anchor_sha256_valid")),
            image_path=str(PERMANENT_AVATAR),
            details=raw_bio,
        )
        bus.publish(
            DomainEvent(
                event_type="pipeline.biometric_checked",
                correlation_id=cid,
                payload={"passed": bio_res.passed, "cosine": bio_res.sface_cosine},
            )
        )
        if not bio_res.passed:
            return {"status": "BLOCKED_BIOMETRIC_GATE", "correlation_id": cid, "biometrics": raw_bio}

        # Stage 3: Synthesis Parameters (MoneyPrinter Localized)
        mp_plan = self.container.moneyprinter_engine.build_video_params(
            subject=req.topic,
            language=req.language,
            aspect=req.aspect,
        )
        bus.publish(
            DomainEvent(
                event_type="pipeline.synthesis_prepared",
                correlation_id=cid,
                payload={"aspect": req.aspect, "voice": mp_plan["voice_name"]},
            )
        )

        # Stage 4: Transactional Publish / Outbox Dispatch (unless dry_run)
        caption = f"{plan['script']} #AIGenerated #VirtualCreator #MdSadiqueAmin"
        if req.dry_run:
            receipt = PublishReceipt(
                job_id=f"DRY-{cid}",
                mode="dry_run_validated",
                success=True,
                platforms=list(req.target_platforms),
            )
        else:
            pub_raw = self.container.breakers["postiz_publish"].call(
                self.container.publisher.publish_or_queue,
                caption,
                str(PERMANENT_AVATAR),
                list(req.target_platforms),
                "now",
            )
            receipt = PublishReceipt(
                job_id=str(pub_raw.get("job_id", "")),
                mode=str(pub_raw.get("mode", "unknown")),
                success=bool(pub_raw.get("success")),
                platforms=list(req.target_platforms),
                error=pub_raw.get("error"),
            )

        bus.publish(
            DomainEvent(
                event_type="pipeline.completed",
                correlation_id=cid,
                payload={"job_id": receipt.job_id, "mode": receipt.mode},
            )
        )
        return {
            "status": "COMPLETED",
            "correlation_id": cid,
            "plan": {"topic": plan["topic"], "voice_id": plan["voice_id"], "script": plan["script"]},
            "biometrics": {"passed": bio_res.passed, "sface_cosine": bio_res.sface_cosine, "sha256_ok": bio_res.anchor_sha256_valid},
            "publish": {"job_id": receipt.job_id, "mode": receipt.mode, "platforms": receipt.platforms},
        }


saga_orchestrator = EnterpriseSagaOrchestrator()
