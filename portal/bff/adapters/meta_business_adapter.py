"""Meta Business Suite Adapter (Meta Graph API v21.0 — GoF Adapter Pattern + SRP).

Encapsulates Facebook Page insights/posts, linked Instagram Business Account,
Meta Ads campaigns, and optional WhatsApp Business Cloud API messaging.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Any

META_GRAPH_BASE = "https://graph.facebook.com/v21.0"


class MetaBusinessAdapter:
    """Encapsulates Meta Graph API v21.0 calls for DagroBI & StatsolBI."""

    def __init__(
        self,
        *,
        access_token: str,
        page_id: str,
        ig_business_id: str = "",
        ad_account_id: str = "",
        whatsapp_phone_id: str = "",
    ) -> None:
        self._token = access_token.strip()
        self._page_id = page_id.strip()
        self._ig_id = ig_business_id.strip()
        self._ad_account_id = ad_account_id.strip()
        self._wa_phone_id = whatsapp_phone_id.strip()
        self._page_token: str | None = None

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
        token_override: str | None = None,
    ) -> dict[str, Any]:
        query = dict(params or {})
        query["access_token"] = token_override or self._token
        qs = urllib.parse.urlencode(query)
        url = f"{META_GRAPH_BASE}/{path.lstrip('/')}?{qs}"
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        headers = {"Accept": "application/json", "User-Agent": "DagroBI-Hub-BFF/3.1"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}

    def get_page_profile(self) -> dict[str, Any]:
        fields = "id,name,category,followers_count,fan_count,link,instagram_business_account"
        data = self._request("GET", f"/{self._page_id}", params={"fields": fields})
        ig_ref = (data.get("instagram_business_account") or {}).get("id", "")
        if not self._ig_id and ig_ref:
            self._ig_id = str(ig_ref)
        return {
            "id": str(data.get("id", self._page_id)),
            "name": str(data.get("name", "")),
            "category": str(data.get("category", "")),
            "followers_count": int(data.get("followers_count", 0) or 0),
            "fan_count": int(data.get("fan_count", 0) or 0),
            "link": str(data.get("link", f"https://facebook.com/{self._page_id}")),
            "ig_business_id": self._ig_id,
        }

    def get_instagram_profile(self) -> dict[str, Any] | None:
        if not self._ig_id:
            return None
        fields = "id,username,name,followers_count,media_count"
        data = self._request("GET", f"/{self._ig_id}", params={"fields": fields})
        return {
            "id": str(data.get("id", self._ig_id)),
            "username": str(data.get("username", "")),
            "name": str(data.get("name", "")),
            "followers_count": int(data.get("followers_count", 0) or 0),
            "media_count": int(data.get("media_count", 0) or 0),
        }

    def _get_page_token(self) -> str:
        if self._page_token:
            return self._page_token
        try:
            data = self._request("GET", f"/{self._page_id}", params={"fields": "access_token"})
            self._page_token = str(data.get("access_token") or self._token)
        except Exception:
            self._page_token = self._token
        return self._page_token

    def list_posts(self, limit: int = 10) -> list[dict[str, Any]]:
        fields = "id,message,created_time,permalink_url,shares"
        page_tok = self._get_page_token()
        try:
            data = self._request(
                "GET",
                f"/{self._page_id}/posts",
                params={"fields": fields, "limit": limit},
                token_override=page_tok,
            )
        except Exception:
            return []
        return [
            {
                "id": str(p.get("id", "")),
                "message": str(p.get("message", "(Publicación multimedia sin texto)")),
                "created_time": str(p.get("created_time", "")),
                "permalink_url": str(p.get("permalink_url", "")),
                "shares": int((p.get("shares") or {}).get("count", 0) or 0),
            }
            for p in data.get("data", [])
        ]

    def publish_post(self, *, message: str, link: str = "") -> dict[str, Any]:
        payload: dict[str, Any] = {"message": message.strip()}
        if link.strip():
            payload["link"] = link.strip()
        page_tok = self._get_page_token()
        created = self._request(
            "POST",
            f"/{self._page_id}/feed",
            payload=payload,
            token_override=page_tok,
        )
        return {"id": str(created.get("id", "")), "status": "published"}

    def list_ad_campaigns(self, limit: int = 12) -> list[dict[str, Any]]:
        if not self._ad_account_id:
            return []
        acc = self._ad_account_id if self._ad_account_id.startswith("act_") else f"act_{self._ad_account_id}"
        fields = "id,name,status,objective,daily_budget,lifetime_budget"
        data = self._request("GET", f"/{acc}/campaigns", params={"fields": fields, "limit": limit})
        return [
            {
                "id": str(c.get("id", "")),
                "name": str(c.get("name", "")),
                "status": str(c.get("status", "")),
                "objective": str(c.get("objective", "")),
                "daily_budget": str(c.get("daily_budget", "0")),
            }
            for c in data.get("data", [])
        ]

    def send_whatsapp_text(self, *, to_phone: str, text: str) -> dict[str, Any]:
        if not self._wa_phone_id:
            raise ValueError("META_WHATSAPP_PHONE_ID no configurado en portal/bff/.env.")
        clean_phone = "".join(ch for ch in to_phone if ch.isdigit())
        if len(clean_phone) < 10:
            raise ValueError("Número de WhatsApp inválido (incluye indicativo, ej. 573001234567).")
        payload = {
            "messaging_product": "whatsapp",
            "to": clean_phone,
            "type": "text",
            "text": {"body": text.strip()[:2000]},
        }
        res = self._request("POST", f"/{self._wa_phone_id}/messages", payload=payload)
        msgs = res.get("messages") or []
        return {"message_id": str(msgs[0].get("id", "")) if msgs else "", "to": clean_phone, "status": "sent"}
