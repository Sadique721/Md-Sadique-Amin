# High-Level & Low-Level System Design (`Md-Sadique-Amin`)

## 1. Architectural Vision
This platform implements an isolated, single-owner **Autonomous Digital Identity, Biometric Verification, and Omnichannel Production System** engineered using Clean Architecture, Dependency Inversion (`core/contracts.py`), Resilience Patterns (`core/resilience.py`), Event-Driven Telemetry (`core/event_bus.py`), and a 6-Stage Saga Coordinator (`core/saga_orchestrator.py`).

## 2. C4 Container Diagram

```mermaid
flowchart TB
    Owner["Md Sadique Amin / Scheduler Cron / Mobile Termux"] --> API["FastAPI Control Plane\n(integrations/enterprise_api_server.py)"]
    Owner --> CLI["CLI Gateway\n(sadique_cli.py)"]
    API --> Container["ServiceContainer (DIP)\n(core/container.py)"]
    CLI --> Container
    Container --> Saga["EnterpriseSagaOrchestrator\n(core/saga_orchestrator.py)"]
    Saga -->|CircuitBreaker| Harvest["Verticals v3 Bridge\n(16 niches + RSS/Trends)"]
    Saga -->|CircuitBreaker| Bio["BiometricEnterpriseGate\n(YuNet + SFace 128-D + InstantID 5-pt)"]
    Saga --> Render["Media Synthesis Adapters\n(MoneyPrinterTurbo Localized EN/HI/Hinglish + ShortGPT DAG)"]
    Saga -->|CircuitBreaker| Outbox["PostizEnterprisePublisher\n(REST Public API v1 + MCP + SQLite Outbox)"]
    Saga --> Bus["DomainEventBus\n(core/event_bus.py + JSONL)"]
    Outbox --> Ledger[("SQLite WAL Ledger\n(md_sadique_amin_production_ledger.db)")]
    Outbox --> Postiz["Self-Hosted Postiz Docker (:4007)"]
    Outbox -.->|Fallback| Meta["Meta Graph API / Android ADB"]
```

## 3. Core Design Patterns Applied

| Pattern | Implementation | Problem Solved |
| :--- | :--- | :--- |
| **Dependency Inversion (`Protocol`)** | `core/contracts.py` (`IBiometricGate`, `ITopicHarvester`, `IPublisherAdapter`) | Swaps adapters or adds mocks without modifying orchestration logic |
| **DI Container** | `core/container.py` (`ServiceContainer`) | Centralizes lifecycle & wiring for all 6 upstream integrations |
| **Circuit Breaker (3-State)** | `core/resilience.py` (`CircuitBreaker`) | Prevents cascading timeouts when Docker Postiz / RSS / Meta APIs fail |
| **Token-Bucket Rate Limiter** | `core/resilience.py` (`TokenBucketRateLimiter`) | Enforces YouTube quota & social API burst caps |
| **Transactional Outbox** | `integrations/postiz_enterprise_publisher.py` (`enterprise_publish_outbox`) | Guarantees at-least-once queued delivery when external schedulers are offline |
| **Domain Event Bus** | `core/event_bus.py` (`DomainEventBus`) | Emits correlation-tracked audit events cleanly across decoupled stages |
| **Saga Orchestrator** | `core/saga_orchestrator.py` | Coordinates multi-stage verification -> synthesis -> outbox dispatch cleanly |

## 4. Failure Modes & SLA Targets

- **Biometric Verification Gate:** Blocks non-matching faces or tampered `sadique_profile_permanent.jpg` SHA-256 hashes before rendering occurs (`< 150ms` CPU ONNX YuNet + SFace evaluation).
- **Offline Publishing Grace:** When Postiz (`http://localhost:4007`) is offline, `PostizEnterprisePublisher` persists payloads in SQLite (`QUEUED_POSTIZ_OFFLINE`) and routes eligible media through `publishers/` or Android ADB without crashing cron cycles.
- **SQLite WAL & Descriptor Discipline:** Explicit `conn.close()` inside `finally:` blocks eliminates Windows lock contention across concurrent readers.
