# -*- coding: utf-8 -*-
"""
Thread-Safe Domain Event Bus & Structured JSONL Audit Sink
==========================================================
Decouples pipeline stage observers, metrics collectors, and Postiz outbox
listeners via typed DomainEvents tagged with correlation IDs.
"""

from __future__ import annotations

import json
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EVENT_LOG = PROJECT_ROOT / "logs" / "domain_events.jsonl"


@dataclass(frozen=True)
class DomainEvent:
    event_type: str
    payload: Dict[str, Any]
    correlation_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source: str = "core.saga"


EventHandler = Callable[[DomainEvent], None]


class DomainEventBus:
    """In-process pub/sub event bus with optional JSONL durable audit sink."""

    def __init__(self, audit_log_path: Optional[Path] = DEFAULT_EVENT_LOG) -> None:
        self._lock = threading.RLock()
        self._subscribers: Dict[str, List[EventHandler]] = {}
        self._history: List[DomainEvent] = []
        self._audit_log_path = audit_log_path

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        with self._lock:
            self._subscribers.setdefault(event_type, []).append(handler)

    def publish(self, event: DomainEvent) -> None:
        with self._lock:
            self._history.append(event)
            handlers = list(self._subscribers.get(event.event_type, [])) + list(
                self._subscribers.get("*", [])
            )
            if self._audit_log_path is not None:
                try:
                    self._audit_log_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(self._audit_log_path, "a", encoding="utf-8") as f:
                        f.write(json.dumps(asdict(event), ensure_ascii=False) + "\n")
                except Exception:
                    pass

        for h in handlers:
            try:
                h(event)
            except Exception:
                pass

    def recent_events(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return [asdict(e) for e in self._history[-limit:]]


domain_event_bus = DomainEventBus()
