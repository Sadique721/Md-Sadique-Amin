# -*- coding: utf-8 -*-
"""
Lightweight Dependency Injection Service Container
================================================
Wires concrete upstream integration modules behind clean core.contracts
interfaces so subsystems remain modular, swappable, and testable.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from core.contracts import (
    IBiometricGate,
    IPublisherAdapter,
    ITopicHarvester,
    IVideoSynthesizer,
)
from core.event_bus import DomainEventBus, domain_event_bus
from core.resilience import CircuitBreaker


@dataclass
class ServiceContainer:
    biometric_gate: IBiometricGate
    topic_harvester: ITopicHarvester
    moneyprinter_engine: IVideoSynthesizer
    shortgpt_engine: IVideoSynthesizer
    publisher: IPublisherAdapter
    event_bus: DomainEventBus
    breakers: Dict[str, CircuitBreaker]
    publora_publisher: IPublisherAdapter | None = None

    def summary(self) -> Dict[str, object]:
        bindings = {
            "IBiometricGate": type(self.biometric_gate).__name__,
            "ITopicHarvester": type(self.topic_harvester).__name__,
            "IVideoSynthesizer.primary": type(self.moneyprinter_engine).__name__,
            "IVideoSynthesizer.secondary": type(self.shortgpt_engine).__name__,
            "IPublisherAdapter": type(self.publisher).__name__,
        }
        if self.publora_publisher is not None:
            bindings["IPublisherAdapter.publora"] = type(self.publora_publisher).__name__
        return {
            "container": "ServiceContainer(DIP)",
            "bindings": bindings,
            "circuit_breakers": {k: v.state.value for k, v in self.breakers.items()},
        }


def build_default_container() -> ServiceContainer:
    from integrations.biometric_enterprise_gate import enterprise_biometric_gate
    from integrations.moneyprinter_enterprise import moneyprinter_enterprise
    from integrations.postiz_enterprise_publisher import postiz_enterprise_publisher
    from integrations.publora_enterprise_adapter import publora_enterprise_adapter
    from integrations.shortgpt_enterprise import shortgpt_enterprise
    from integrations.verticals_enterprise_bridge import verticals_bridge

    return ServiceContainer(
        biometric_gate=enterprise_biometric_gate,
        topic_harvester=verticals_bridge,
        moneyprinter_engine=moneyprinter_enterprise,
        shortgpt_engine=shortgpt_enterprise,
        publisher=postiz_enterprise_publisher,
        publora_publisher=publora_enterprise_adapter,
        event_bus=domain_event_bus,
        breakers={
            "biometrics": CircuitBreaker("biometrics", failure_threshold=3, recovery_timeout_sec=15.0),
            "topic_harvest": CircuitBreaker("topic_harvest", failure_threshold=3, recovery_timeout_sec=30.0),
            "postiz_publish": CircuitBreaker("postiz_publish", failure_threshold=3, recovery_timeout_sec=60.0),
            "publora_api": publora_enterprise_adapter.breaker,
        },
    )


service_container = build_default_container()
