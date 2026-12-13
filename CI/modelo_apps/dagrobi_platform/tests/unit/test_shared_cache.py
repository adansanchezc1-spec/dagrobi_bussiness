"""Pruebas unitarias para el caché compartido multinivel L1 + Redis L2 (`src/api/cache.py`).

Fase PDCO: CONTROL -> OPERATIONS | Active Skill: 04-testing | Estándar: ISO/IEC 25010
"""

from __future__ import annotations

import threading
import time
from typing import Any

from src.api.cache import SharedCache


class _FakeRedis:
    """Stub en memoria que emula las operaciones usadas de `redis.Redis`."""

    def __init__(self, fail_mode: bool = False) -> None:
        self.store: dict[str, bytes] = {}
        self.fail_mode = fail_mode

    def get(self, key: str) -> bytes | None:
        if self.fail_mode:
            raise ConnectionError("Redis offline")
        return self.store.get(key)

    def set(self, key: str, value: bytes, ex: int | None = None) -> bool:
        if self.fail_mode:
            raise ConnectionError("Redis offline")
        self.store[key] = value
        return True

    def ping(self) -> bool:
        if self.fail_mode:
            raise ConnectionError("Redis offline")
        return True

    def scan_iter(self, match: str = "*", count: int = 100) -> list[str]:
        prefix = match.rstrip("*")
        return [k for k in self.store if k.startswith(prefix)]

    def delete(self, *keys: str) -> int:
        deleted = 0
        for k in keys:
            if k in self.store:
                del self.store[k]
                deleted += 1
        return deleted


def test_shared_cache_single_flight_coalesces_concurrent_requests() -> None:
    cache = SharedCache(redis_url="", l1_max_entries=32)
    calls = 0
    calls_lock = threading.Lock()

    def slow_compute() -> dict[str, Any]:
        nonlocal calls
        with calls_lock:
            calls += 1
        time.sleep(0.05)
        return {"rows": [1, 2, 3], "ok": True}

    results: list[dict[str, Any]] = []
    threads = [
        threading.Thread(target=lambda: results.append(cache.get_or_compute("dash", "d1:all", 60.0, slow_compute)))
        for _ in range(10)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert calls == 1
    assert len(results) == 10
    assert all(r["ok"] is True for r in results)


def test_shared_cache_compresses_large_payloads_and_shares_across_workers() -> None:
    fake_redis = _FakeRedis()
    worker_1 = SharedCache(redis_url="", l1_max_entries=32)
    worker_2 = SharedCache(redis_url="", l1_max_entries=32)
    worker_1._redis_client = fake_redis
    worker_2._redis_client = fake_redis

    # Payload grande similar a Dashboard D6 (~15 KB repetitivos -> se comprime con zlib)
    large_payload = {"dashboard": "d6", "series": [{"municipio": f"MUN-{i}", "precio": 4500.0 + i} for i in range(400)]}

    w1_res = worker_1.get_or_compute("dash_views", "read:d6:all", 180.0, lambda: large_payload)
    assert w1_res == large_payload
    assert len(fake_redis.store) == 1
    stored_blob = next(iter(fake_redis.store.values()))
    assert stored_blob.startswith(b"ZL1:")
    assert len(stored_blob) < 4000  # Alta compresión zlib

    # Worker 2 nunca ejecuta compute_fn: lee directo desde Redis L2
    w2_called = False

    def should_not_run() -> dict[str, Any]:
        nonlocal w2_called
        w2_called = True
        return {}

    w2_res = worker_2.get_or_compute("dash_views", "read:d6:all", 180.0, should_not_run)
    assert w2_called is False
    assert w2_res == large_payload
    assert worker_2.status()["backend"] == "redis-l2+memory-l1"


def test_shared_cache_circuit_breaker_degrades_gracefully_when_redis_fails() -> None:
    broken_redis = _FakeRedis(fail_mode=True)
    cache = SharedCache(redis_url="", l1_max_entries=32)
    cache._redis_client = broken_redis

    res1 = cache.get_or_compute("dbx_sql", "SELECT 1", 60.0, lambda: [{"v": 1}])
    assert res1 == [{"v": 1}]
    # Segunda llamada sirve desde L1 sin romper ni volver a golpear Redis durante el cooldown
    res2 = cache.get_or_compute("dbx_sql", "SELECT 1", 60.0, lambda: [{"v": 999}])
    assert res2 == [{"v": 1}]
    assert cache.status()["backend"] == "memory-l1"
