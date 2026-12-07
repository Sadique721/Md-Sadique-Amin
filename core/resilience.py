# -*- coding: utf-8 -*-
"""
Enterprise Resilience Primitives: Circuit Breaker, Token Bucket & Backoff
=========================================================================
Protects upstream external calls (Postiz REST, Meta Graph API, RSS harvesters,
Gemini synthesis, ADB device calls) against cascading failures and rate limits.
"""

from __future__ import annotations

import random
import threading
import time
from enum import Enum
from typing import Callable, Optional, TypeVar

T = TypeVar("T")


class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitBreakerOpenError(RuntimeError):
    """Raised immediately when an upstream circuit breaker is in OPEN state."""


class CircuitBreaker:
    """Thread-safe three-state circuit breaker (CLOSED -> OPEN -> HALF_OPEN)."""

    def __init__(
        self,
        name: str,
        failure_threshold: int = 3,
        recovery_timeout_sec: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.name = name
        self.failure_threshold = max(1, failure_threshold)
        self.recovery_timeout_sec = max(0.1, recovery_timeout_sec)
        self._clock = clock
        self._lock = threading.Lock()
        self._state = CircuitState.CLOSED
        self._failures = 0
        self._opened_at = 0.0

    @property
    def state(self) -> CircuitState:
        with self._lock:
            if self._state == CircuitState.OPEN:
                if (self._clock() - self._opened_at) >= self.recovery_timeout_sec:
                    self._state = CircuitState.HALF_OPEN
            return self._state

    def record_success(self) -> None:
        with self._lock:
            self._failures = 0
            self._state = CircuitState.CLOSED

    def record_failure(self) -> None:
        with self._lock:
            self._failures += 1
            if self._failures >= self.failure_threshold:
                self._state = CircuitState.OPEN
                self._opened_at = self._clock()

    def call(self, fn: Callable[..., T], *args, **kwargs) -> T:
        current = self.state
        if current == CircuitState.OPEN:
            raise CircuitBreakerOpenError(f"Circuit '{self.name}' is OPEN; failing fast.")
        try:
            result = fn(*args, **kwargs)
            self.record_success()
            return result
        except Exception:
            self.record_failure()
            raise


class TokenBucketRateLimiter:
    """Thread-safe token bucket limiter for API burst & quota protection."""

    def __init__(self, rate_per_sec: float, capacity: int, clock: Callable[[], float] = time.monotonic) -> None:
        self.rate_per_sec = max(0.01, rate_per_sec)
        self.capacity = max(1, capacity)
        self._clock = clock
        self._tokens = float(self.capacity)
        self._last = self._clock()
        self._lock = threading.Lock()

    def acquire(self, tokens: int = 1) -> bool:
        with self._lock:
            now = self._clock()
            elapsed = max(0.0, now - self._last)
            self._last = now
            self._tokens = min(float(self.capacity), self._tokens + elapsed * self.rate_per_sec)
            if self._tokens >= tokens:
                self._tokens -= tokens
                return True
            return False


def retry_with_backoff(
    fn: Callable[[], T],
    max_attempts: int = 3,
    base_delay_sec: float = 0.25,
    jitter: bool = True,
) -> T:
    """Execute callable with bounded exponential backoff + jitter."""
    last_exc: Optional[Exception] = None
    for attempt in range(1, max(1, max_attempts) + 1):
        try:
            return fn()
        except Exception as exc:
            last_exc = exc
            if attempt >= max_attempts:
                break
            delay = base_delay_sec * (2 ** (attempt - 1))
            if jitter:
                delay += random.uniform(0.0, base_delay_sec * 0.25)
            time.sleep(delay)
    raise last_exc  # type: ignore[misc]
