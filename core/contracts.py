# -*- coding: utf-8 -*-
"""
Domain Contracts, DTOs, and Dependency-Inversion Protocols (`typing.Protocol`)
===============================================================================
Decouples core pipeline orchestration from third-party integrations and adapters.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Protocol, runtime_checkable


@dataclass(frozen=True)
class ContentPipelineRequest:
    topic: str
    niche: str = "tech"
    language: str = "hinglish"
    aspect: str = "9:16"
    target_platforms: tuple[str, ...] = ("instagram", "facebook", "threads", "youtube")
    dry_run: bool = False
    correlation_id: str = ""
    requested_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class BiometricGateResult:
    passed: bool
    backend: str
    sface_cosine: float
    calibrated_score: float
    anchor_sha256_valid: bool
    image_path: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RenderArtifact:
    engine_name: str
    video_path: str
    locale: str
    aspect: str
    subtitle_path: Optional[str] = None
    audio_path: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PublishReceipt:
    job_id: str
    mode: str
    success: bool
    platforms: List[str] = field(default_factory=list)
    error: Optional[str] = None


@runtime_checkable
class IBiometricGate(Protocol):
    def verify_image(self, image_path: str) -> Dict[str, Any]: ...
    def diagnostics(self) -> Dict[str, Any]: ...


@runtime_checkable
class ITopicHarvester(Protocol):
    def harvest_topics(self, limit: int = 5) -> List[Dict[str, str]]: ...
    def build_bilingual_plan(self, topic: str, niche: str = "tech", language: str = "hinglish") -> Dict[str, Any]: ...


@runtime_checkable
class IVideoSynthesizer(Protocol):
    def diagnostics(self) -> Dict[str, Any]: ...


@runtime_checkable
class IPublisherAdapter(Protocol):
    def publish_or_queue(
        self,
        caption: str,
        media_path: Optional[str] = None,
        target_platforms: Optional[List[str]] = None,
        post_type: str = "now",
    ) -> Dict[str, Any]: ...

    def outbox_stats(self) -> Dict[str, int]: ...
