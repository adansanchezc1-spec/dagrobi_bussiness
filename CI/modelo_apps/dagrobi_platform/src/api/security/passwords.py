"""Password hashing helpers using PBKDF2-HMAC-SHA256."""

import base64
import hashlib
import hmac
import secrets
import threading
import time

_ITERATIONS = 600_000
_SALT_BYTES = 16
_DIGEST_BYTES = 32

# Ephemeral in-process verification cache (only for valid hashes; never stores plaintext passwords)
_PROCESS_HMAC_KEY = secrets.token_bytes(32)
_VERIFY_CACHE_TTL = 180.0
_VERIFY_CACHE_MAX = 512
_VERIFY_CACHE: dict[bytes, float] = {}
_VERIFY_CACHE_LOCK = threading.Lock()
# Reference-counted single-flight locks prevent CPU storms when hundreds of identical valid logins arrive simultaneously
_INFLIGHT_LOCKS: dict[bytes, tuple[threading.Lock, int]] = {}


def _acquire_inflight_lock(token: bytes) -> threading.Lock:
    with _VERIFY_CACHE_LOCK:
        entry = _INFLIGHT_LOCKS.get(token)
        if entry is None:
            lock = threading.Lock()
            _INFLIGHT_LOCKS[token] = (lock, 1)
        else:
            lock, waiters = entry
            _INFLIGHT_LOCKS[token] = (lock, waiters + 1)
        return lock


def _release_inflight_lock(token: bytes) -> None:
    with _VERIFY_CACHE_LOCK:
        entry = _INFLIGHT_LOCKS.get(token)
        if entry is None:
            return
        lock, waiters = entry
        if waiters <= 1:
            _INFLIGHT_LOCKS.pop(token, None)
        else:
            _INFLIGHT_LOCKS[token] = (lock, waiters - 1)


def hash_password(password: str) -> str:
    """Return a self-describing PBKDF2 hash; the raw password is never persisted."""
    salt = secrets.token_bytes(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS, _DIGEST_BYTES)
    return "pbkdf2_sha256${}${}${}".format(
        _ITERATIONS,
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(digest).decode("ascii"),
    )


def verify_password(password: str, encoded: str) -> bool:
    """Compare a password with a stored PBKDF2 hash using constant-time comparison."""
    try:
        cache_token = hmac.new(
            _PROCESS_HMAC_KEY,
            f"{encoded}\x00{password}".encode("utf-8"),
            hashlib.sha256,
        ).digest()
        now = time.monotonic()
        with _VERIFY_CACHE_LOCK:
            exp = _VERIFY_CACHE.get(cache_token)
            if exp is not None and exp > now:
                return True

        algorithm, iterations, salt_value, digest_value = encoded.split("$", maxsplit=3)
        if algorithm != "pbkdf2_sha256":
            return False

        inflight_lock = _acquire_inflight_lock(cache_token)
        try:
            with inflight_lock:
                now = time.monotonic()
                with _VERIFY_CACHE_LOCK:
                    exp = _VERIFY_CACHE.get(cache_token)
                    if exp is not None and exp > now:
                        return True

                salt = base64.urlsafe_b64decode(salt_value.encode("ascii"))
                expected = base64.urlsafe_b64decode(digest_value.encode("ascii"))
                actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations), len(expected))
                valid = hmac.compare_digest(actual, expected)
                if valid:
                    with _VERIFY_CACHE_LOCK:
                        if len(_VERIFY_CACHE) >= _VERIFY_CACHE_MAX:
                            _VERIFY_CACHE.clear()
                        _VERIFY_CACHE[cache_token] = time.monotonic() + _VERIFY_CACHE_TTL
                return valid
        finally:
            _release_inflight_lock(cache_token)
    except (ValueError, TypeError, UnicodeError):
        return False
