import pytest
from fastapi import HTTPException

from src.api.security.jwt_handler import create_access_token, decode_access_token
from src.api.security.passwords import hash_password, verify_password


def test_password_storage_uses_pbkdf2_and_verifies_constant_input():
    encoded = hash_password("a-long-enterprise-password")
    assert encoded.startswith("pbkdf2_sha256$")
    assert verify_password("a-long-enterprise-password", encoded)
    assert not verify_password("incorrect-password", encoded)


def test_jwt_create_and_decode_roundtrip_and_tamper_rejection(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "dc52a099fb353533f4aa4fbeac69c5fa07b19c6e3c96f1b14343b3a2577e0abb")
    monkeypatch.setenv("JWT_TTL_MINUTES", "60")

    token, ttl = create_access_token(42, "statsfirmco@gmail.com")
    assert ttl == 3600
    claims = decode_access_token(token)
    assert claims["sub"] == "42"
    assert claims["email"] == "statsfirmco@gmail.com"
    assert claims["iss"] == "agrostats-api"

    with pytest.raises(HTTPException) as exc:
        decode_access_token(token + "tampered")
    assert exc.value.status_code == 401



