"""Pruebas unitarias de seguridad multi-tenant, RBAC, caché aislado y gateway BI (Fase 1)."""

from __future__ import annotations

from typing import Annotated, Any

import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from src.api.cache import SharedCache
from src.api.dependencies import require_platform_admin, require_role
from src.api.routers.bi_session_router import router as bi_session_router
from src.api.security.bi_session import BI_SESSION_COOKIE_NAME, BiSessionStore, bi_session_store
from src.api.security.jwt_handler import create_access_token, decode_access_token
from src.api.security.rbac import Principal, admin_license_metadata, resolve_principal
from src.bi_empresarial.adapters import db as bi_db
from src.bi_empresarial.adapters.cache import TenantScopedCache
from src.bi_empresarial.adapters.db import apply_rls_context, bi_database_url, get_bi_tenant_session
from src.bi_empresarial.domain.tenancy import TenantContext, TenantIsolationError

_SECRET = "f" * 48
_WRITE_ROLE_DEP = Depends(require_role("owner", "analyst"))
_ADMIN_ROLE_DEP = Depends(require_platform_admin)


def _gateway_test_app() -> FastAPI:
    api = FastAPI()
    api.include_router(bi_session_router, prefix="/api/v1")
    return api


@pytest.fixture(autouse=True)
def _clean_bi_sessions(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", _SECRET)
    monkeypatch.setenv("JWT_TTL_MINUTES", "60")
    bi_session_store.clear_memory()


def test_jwt_backward_compatibility_and_multitenant_claims() -> None:
    legacy_style_token, ttl = create_access_token(15, "usuario@agro.co")
    assert ttl == 3600
    claims = decode_access_token(legacy_style_token)
    assert claims["sub"] == "15"
    assert claims["tid"] == 15
    assert claims["roles"] == ["owner"]
    assert claims["aud"] == "dagrobi-api"

    mt_token, _ = create_access_token(
        15,
        "analista@agro.co",
        user_id=99,
        tenant_id=204,
        roles=["analyst"],
        audience="dagrobi-api",
    )
    mt_claims = decode_access_token(mt_token, expected_audience="dagrobi-api")
    assert mt_claims["tid"] == 204
    assert mt_claims["uid"] == 99
    assert mt_claims["roles"] == ["analyst"]

    with pytest.raises(HTTPException) as wrong_aud:
        decode_access_token(mt_token, expected_audience="other-audience")
    assert wrong_aud.value.status_code == 401


def test_legacy_token_without_tid_or_roles_resolves_principal() -> None:
    principal = resolve_principal({"sub": "77", "email": "dueno@finca.co"})
    assert principal.tenant_id == 77
    assert principal.user_id is None
    assert principal.roles == frozenset({"owner"})
    assert principal.is_platform_admin is False

    ctx = TenantContext.from_principal(principal)
    assert ctx.tenant_id == 77
    assert ctx.roles == ("owner",)

    synthetic = resolve_principal({"sub": "demo-account", "email": "demo@finca.co"})
    assert synthetic.tenant_id == 0
    with pytest.raises(TenantIsolationError):
        TenantContext.from_principal(synthetic)


def test_platform_admin_uses_env_not_hardcoded_email(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PLATFORM_ADMIN_EMAILS", raising=False)
    non_admin = resolve_principal({"sub": "1", "email": "statsfirmco@gmail.com"})
    assert non_admin.is_platform_admin is False

    monkeypatch.setenv("PLATFORM_ADMIN_EMAILS", "admin.nuevo@dagrobi.co, otro@dagrobi.co")
    admin_p = resolve_principal({"sub": "1", "email": "ADMIN.NUEVO@dagrobi.co"})
    assert admin_p.is_platform_admin is True
    assert "platform_admin" in admin_p.roles

    meta = admin_license_metadata("admin.nuevo@dagrobi.co")
    assert meta["mode"] == "admin"
    assert meta["billing_email"] == "admin.nuevo@dagrobi.co"


def test_require_role_and_platform_admin_dependencies(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PLATFORM_ADMIN_EMAILS", "root@dagrobi.co")
    mini = FastAPI()

    @mini.get("/write-kpis")
    def _write_kpis(p: Annotated[Principal, _WRITE_ROLE_DEP]) -> dict[str, Any]:
        return {"tenant_id": p.tenant_id, "roles": sorted(p.roles)}

    @mini.get("/platform-only")
    def _platform_only(p: Annotated[Principal, _ADMIN_ROLE_DEP]) -> dict[str, Any]:
        return {"admin": p.email}

    client = TestClient(mini)
    viewer_tok, _ = create_access_token(10, "viewer@empresa.co", user_id=2, roles=["viewer"])
    analyst_tok, _ = create_access_token(10, "analyst@empresa.co", user_id=3, roles=["analyst"])
    admin_tok, _ = create_access_token(1, "root@dagrobi.co", user_id=1, roles=["owner"])

    assert (
        client.get("/write-kpis", headers={"Authorization": f"Bearer {viewer_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/write-kpis", headers={"Authorization": f"Bearer {analyst_tok}"}).status_code
        == 200
    )
    assert (
        client.get("/platform-only", headers={"Authorization": f"Bearer {analyst_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/platform-only", headers={"Authorization": f"Bearer {admin_tok}"}).status_code
        == 200
    )


def test_tenant_scoped_cache_prevents_cross_tenant_leakage() -> None:
    backend = SharedCache(redis_url="", l1_max_entries=64, l1_cap_seconds=60)
    scoped = TenantScopedCache(backend)
    calls = {"t1": 0, "t10": 0}

    def _compute_t1() -> dict[str, int]:
        calls["t1"] += 1
        return {"ebitda": 100 + calls["t1"]}

    def _compute_t10() -> dict[str, int]:
        calls["t10"] += 1
        return {"ebitda": 999}

    val1 = scoped.get_or_compute(
        tenant_id=1,
        sub_namespace="kpis",
        key="ebitda:2026-11",
        ttl_seconds=60,
        compute_fn=_compute_t1,
    )
    val10 = scoped.get_or_compute(
        tenant_id=10,
        sub_namespace="kpis",
        key="ebitda:2026-11",
        ttl_seconds=60,
        compute_fn=_compute_t10,
    )
    assert val1 == {"ebitda": 101}
    assert val10 == {"ebitda": 999}

    # Invalidating tenant 1 must NOT evict tenant 10 despite prefix ("bi:t1" vs "bi:t10").
    scoped.invalidate_tenant(1)
    val1_after = scoped.get_or_compute(
        tenant_id=1,
        sub_namespace="kpis",
        key="ebitda:2026-11",
        ttl_seconds=60,
        compute_fn=_compute_t1,
    )
    val10_after = scoped.get_or_compute(
        tenant_id=10,
        sub_namespace="kpis",
        key="ebitda:2026-11",
        ttl_seconds=60,
        compute_fn=_compute_t10,
    )
    assert val1_after == {"ebitda": 102}
    assert val10_after == {"ebitda": 999}
    assert calls == {"t1": 2, "t10": 1}

    scoped.invalidate_namespace(tenant_id=1, sub_namespace="kpis")
    val1_ns = scoped.get_or_compute(
        tenant_id=1,
        sub_namespace="kpis",
        key="ebitda:2026-11",
        ttl_seconds=60,
        compute_fn=_compute_t1,
    )
    assert val1_ns == {"ebitda": 103}

    with pytest.raises(TenantIsolationError):
        scoped.scoped_namespace(0, "kpis")
    with pytest.raises(TenantIsolationError):
        scoped.scoped_namespace(True, "kpis")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        scoped.scoped_namespace(1, "   ")


def test_bi_session_cookie_introspect_and_revoke_flow(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CORS_ORIGINS", "https://app.dagrobi.co")
    monkeypatch.setenv("BI_COOKIE_SECURE", "false")
    client = TestClient(_gateway_test_app())

    assert client.post("/api/v1/bi/session").status_code == 401
    assert client.get("/api/v1/bi/session/introspect").status_code == 401

    synthetic_tok, _ = create_access_token(
        1, "demo@empresa.co", tenant_id=0, roles=["viewer"]
    )
    assert (
        client.post(
            "/api/v1/bi/session",
            headers={"Authorization": f"Bearer {synthetic_tok}"},
        ).status_code
        == 403
    )

    user_tok, _ = create_access_token(
        42, "analista@cliente.co", user_id=7, tenant_id=42, roles=["analyst"]
    )

    bad_origin = client.post(
        "/api/v1/bi/session",
        headers={"Authorization": f"Bearer {user_tok}", "Origin": "https://evil.example"},
    )
    assert bad_origin.status_code == 403

    created = client.post(
        "/api/v1/bi/session",
        headers={"Authorization": f"Bearer {user_tok}", "Origin": "https://app.dagrobi.co"},
    )
    assert created.status_code == 200
    body = created.json()
    assert body["status"] == "active"
    assert body["tenant_id"] == 42
    assert body["roles"] == ["analyst"]
    set_cookie = created.headers.get("set-cookie", "")
    assert f"{BI_SESSION_COOKIE_NAME}=" in set_cookie
    assert "HttpOnly" in set_cookie
    assert "SameSite=strict" in set_cookie or "SameSite=Strict" in set_cookie
    assert "Path=/bi" in set_cookie

    cookie_val = client.cookies.get(BI_SESSION_COOKIE_NAME)
    assert cookie_val

    intro = client.get(
        "/api/v1/bi/session/introspect",
        cookies={BI_SESSION_COOKIE_NAME: cookie_val},
    )
    assert intro.status_code == 200
    assert intro.headers["X-BI-Tenant"] == "42"
    assert intro.headers["X-BI-User"] == "7"
    assert intro.headers["X-BI-Email"] == "analista@cliente.co"
    assert intro.headers["X-BI-Roles"] == "analyst"
    assert intro.headers["Cache-Control"] == "no-store"

    revoked = client.delete(
        "/api/v1/bi/session", cookies={BI_SESSION_COOKIE_NAME: cookie_val}
    )
    assert revoked.status_code == 204
    after_revoke = client.get(
        "/api/v1/bi/session/introspect", cookies={BI_SESSION_COOKIE_NAME: cookie_val}
    )
    assert after_revoke.status_code == 401


def test_bi_session_store_handles_invalid_and_expired_tokens(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("BI_SESSION_TTL_SECONDS", "invalid")
    store = BiSessionStore(redis_url="")
    assert store.introspect("short") is None
    assert store.introspect("nonexistent-opaque-token-1234567890") is None

    principal = resolve_principal({"sub": "9", "tid": 9, "email": "u@t.co"})
    tok, ttl = store.create_session(principal)
    assert ttl == 900
    data = store.introspect(tok)
    assert data is not None
    assert data.tenant_id == 9

    # Force expiration in memory store.
    tok_hash = store._hash_token(tok)
    store._memory[tok_hash] = (0.0, store._memory[tok_hash][1])
    assert store.introspect(tok) is None


def test_bi_db_url_and_rls_context_helper(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BI_DATABASE_URL", "postgresql+psycopg://bi_app:secret@pg:5432/db")
    assert bi_database_url() == "postgresql+psycopg://bi_app:secret@pg:5432/db"

    with pytest.raises(TenantIsolationError):
        apply_rls_context(object(), 0)

    calls: list[tuple[str, dict[str, Any]]] = []
    lifecycle = {"rolled_back": False, "closed": False}

    class _FakeSession:
        def execute(self, stmt: Any, params: dict[str, Any]) -> None:
            calls.append((str(stmt), params))

        def rollback(self) -> None:
            lifecycle["rolled_back"] = True

        def close(self) -> None:
            lifecycle["closed"] = True

    monkeypatch.setattr(bi_db, "text", lambda sql: sql)
    monkeypatch.setattr(bi_db, "BiSessionLocal", _FakeSession)

    apply_rls_context(_FakeSession(), 12, user_id=5)
    assert len(calls) == 2
    assert calls[0][1] == {"tid": "12"}
    assert calls[1][1] == {"uid": "5"}

    bad_principal = resolve_principal({"sub": "demo", "email": "x@y.co"})
    with pytest.raises(HTTPException) as exc_info:
        next(get_bi_tenant_session(bad_principal))
    assert exc_info.value.status_code == 403

    good_principal = resolve_principal({"sub": "15", "tid": 15, "uid": 3, "email": "a@b.co"})
    gen = get_bi_tenant_session(good_principal)
    sess, ctx = next(gen)
    assert isinstance(sess, _FakeSession)
    assert ctx.tenant_id == 15
    assert ctx.user_id == 3
    with pytest.raises(RuntimeError):
        gen.throw(RuntimeError("boom"))
    assert lifecycle["rolled_back"] is True
    assert lifecycle["closed"] is True


def test_main_app_mounts_bi_session_and_auth_routes() -> None:
    pytest.importorskip("sqlalchemy")
    from src.api.main import app

    paths = {route.path for route in app.routes}
    assert "/api/v1/bi/session" in paths
    assert "/api/v1/bi/session/introspect" in paths
    assert "/api/v1/bi/specs" in paths
    assert "/api/v1/auth/tenants" in paths
