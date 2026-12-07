# ADR-002: Transactional Outbox & Postiz Public API v1 Multi-Channel Distribution

- **Status:** Accepted
- **Date:** 2026-12-07

## Context
`orchestrator/master_scheduler.py` originally attempted direct HTTP uploads against non-existent placeholder domains and threw `ModuleNotFoundError` on missing `character.consistency_gate`. Token expiry or transient API unavailability dropped scheduled content.

## Decision
1. Integrate `gitroomhq/postiz-app` Public API v1 contracts (`POST /public/v1/upload`, `POST /public/v1/posts`, `GET /public/v1/integrations`) via `integrations/postiz_enterprise_publisher.py`.
2. Wrap all dispatches in a persistent SQLite outbox table (`enterprise_publish_outbox` in `data/md_sadique_amin_production_ledger.db`) protected by a 3-state `CircuitBreaker`.
3. Repair missing consistency gating via `shared/qa/consistency_gate.py` combining permanent SHA-256 validation, SFace biometrics, mandatory `"Hello everyone!"` greeting, and required hashtags.

## Consequences
- Zero lost publish jobs during offline windows; seamless upgrade path when self-hosted Postiz Docker Compose (`scripts/start_postiz_enterprise.ps1`) is active.
