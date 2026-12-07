# -*- coding: utf-8 -*-
"""
Unit Tests for Enterprise System Design Layer (`core/`)
Verifies CircuitBreaker, TokenBucketRateLimiter, DomainEventBus,
Dependency Inversion Protocols, ServiceContainer, and SagaPipelineOrchestrator.
"""

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (
    ContentPipelineRequest,
    IBiometricGate,
    IPublisherAdapter,
    ITopicHarvester,
    IVideoSynthesizer,
)
from core.event_bus import DomainEvent, DomainEventBus
from core.resilience import (
    CircuitBreaker,
    CircuitBreakerOpenError,
    CircuitState,
    TokenBucketRateLimiter,
)


class FakeClock:
    def __init__(self, initial: float = 0.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, sec: float) -> None:
        self.now += sec


class TestSystemDesignCore(unittest.TestCase):
    def test_01_circuit_breaker_lifecycle(self):
        clk = FakeClock(100.0)
        cb = CircuitBreaker("test_service", failure_threshold=2, recovery_timeout_sec=10.0, clock=clk)
        self.assertEqual(cb.state, CircuitState.CLOSED)

        def fail_fn():
            raise ConnectionError("upstream down")

        with self.assertRaises(ConnectionError):
            cb.call(fail_fn)
        self.assertEqual(cb.state, CircuitState.CLOSED)

        with self.assertRaises(ConnectionError):
            cb.call(fail_fn)
        self.assertEqual(cb.state, CircuitState.OPEN)

        with self.assertRaises(CircuitBreakerOpenError):
            cb.call(lambda: "ok")

        clk.advance(10.5)
        self.assertEqual(cb.state, CircuitState.HALF_OPEN)
        self.assertEqual(cb.call(lambda: "recovered"), "recovered")
        self.assertEqual(cb.state, CircuitState.CLOSED)

    def test_02_token_bucket_rate_limiter(self):
        clk = FakeClock(0.0)
        limiter = TokenBucketRateLimiter(rate_per_sec=1.0, capacity=2, clock=clk)
        self.assertTrue(limiter.acquire())
        self.assertTrue(limiter.acquire())
        self.assertFalse(limiter.acquire())
        clk.advance(1.1)
        self.assertTrue(limiter.acquire())

    def test_03_domain_event_bus_pub_sub_and_audit_jsonl(self):
        with tempfile.TemporaryDirectory() as td:
            log_file = Path(td) / "events.jsonl"
            bus = DomainEventBus(audit_log_path=log_file)
            received = []
            bus.subscribe("pipeline.test", lambda ev: received.append(ev.payload["msg"]))
            bus.publish(DomainEvent(event_type="pipeline.test", payload={"msg": "hello"}))
            self.assertEqual(received, ["hello"])
            self.assertTrue(log_file.exists())
            self.assertIn("pipeline.test", log_file.read_text(encoding="utf-8"))

    def test_04_service_container_protocol_bindings(self):
        from core.container import service_container

        self.assertIsInstance(service_container.biometric_gate, IBiometricGate)
        self.assertIsInstance(service_container.topic_harvester, ITopicHarvester)
        self.assertIsInstance(service_container.moneyprinter_engine, IVideoSynthesizer)
        self.assertIsInstance(service_container.shortgpt_engine, IVideoSynthesizer)
        self.assertIsInstance(service_container.publisher, IPublisherAdapter)
        self.assertIsInstance(service_container.publora_publisher, IPublisherAdapter)

    def test_05_saga_pipeline_dry_run_and_architecture_cli(self):
        from core.saga_orchestrator import saga_orchestrator

        res = saga_orchestrator.execute_plan_and_verify(
            ContentPipelineRequest(
                topic="Clean Architecture & System Design Verification",
                niche="tech",
                language="hinglish",
                dry_run=True,
                correlation_id="TEST-SAGA-01",
            )
        )
        self.assertEqual(res["status"], "COMPLETED")
        self.assertTrue(res["biometrics"]["passed"])
        self.assertTrue(res["biometrics"]["sha256_ok"])
        self.assertEqual(res["publish"]["mode"], "dry_run_validated")
        self.assertTrue(res["plan"]["script"].startswith("Hello everyone!"))


if __name__ == "__main__":
    unittest.main()
