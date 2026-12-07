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
from core.container import ServiceContainer, service_container
from core.event_bus import DomainEvent, DomainEventBus, domain_event_bus
from core.resilience import CircuitBreaker, CircuitBreakerOpenError, TokenBucketRateLimiter
from core.saga_orchestrator import EnterpriseSagaOrchestrator, saga_orchestrator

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
