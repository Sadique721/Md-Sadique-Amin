# -*- coding: utf-8 -*-
"""
Core Enterprise System Design Package for Md Sadique Amin
=========================================================
Provides clean Dependency Inversion contracts, Circuit Breaker / Rate Limiter
resilience primitives, Thread-Safe Domain Event Bus, DI Container, and
6-Stage Saga Pipeline Orchestrator without removing any legacy entrypoints.
"""

from core.contracts import (
    BiometricGateResult,
    ContentPipelineRequest,
    PublishReceipt,
    RenderArtifact,
)
from core.event_bus import DomainEvent, DomainEventBus, domain_event_bus
from core.resilience import CircuitBreaker, CircuitBreakerOpenError, TokenBucketRateLimiter

_LAZY_CONTAINER = {"ServiceContainer", "service_container"}
_LAZY_SAGA = {"EnterpriseSagaOrchestrator", "saga_orchestrator"}


def __getattr__(name: str):
    if name in _LAZY_CONTAINER:
        from core import container

        return getattr(container, name)
    if name in _LAZY_SAGA:
        from core import saga_orchestrator as saga_mod

        return getattr(saga_mod, name)
    raise AttributeError(f"module 'core' has no attribute {name!r}")

__all__ = [
    "BiometricGateResult",
    "ContentPipelineRequest",
    "PublishReceipt",
    "RenderArtifact",
    "ServiceContainer",
    "service_container",
    "DomainEvent",
    "DomainEventBus",
    "domain_event_bus",
    "CircuitBreaker",
    "CircuitBreakerOpenError",
    "TokenBucketRateLimiter",
    "EnterpriseSagaOrchestrator",
    "saga_orchestrator",
]
