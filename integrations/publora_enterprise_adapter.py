# -*- coding: utf-8 -*-
"""
Enterprise Publora Cloud REST v1 & MCP Distribution Adapter
===========================================================
Integrates Publora (`https://api.publora.com/api/v1` + `https://mcp.publora.com`)
as a cloud companion publisher implementing `core.contracts.IPublisherAdapter`.

Implements the official OpenAPI v1 workflow verified against live endpoints:
- Auth: `x-publora-key` for REST v1 and `Authorization: Bearer <key>` for MCP JSON-RPC
- Connections: `GET /platform-connections` (`platformId`, `username`, `connectionStatus`, `tokenStatus`)
- Posts CRUD: `POST /create-post`, `GET /list-posts`, `GET /get-post/{id}`,
  `PUT /update-post/{id}`, `DELETE /delete-post/{id}` with `Idempotency-Key`
- Media Pipeline (draft-first rule):
  1. `POST /create-post` (draft, omitting `scheduledTime` and `publishNow`)
  2. `POST /get-upload-url` -> AWS S3 pre-signed URL + `mediaId`
  3. Direct HTTP `PUT` raw bytes to S3 (`Content-Type` only, no Publora API key header)
  4. `POST /complete-media/{mediaFileId}` server-side media probe (`status: ready`)
  5. `PUT /update-post/{postGroupId}` to keep `draft`, set `scheduledTime`, or `publishNow`
- Transactional SQLite Outbox (`enterprise_publish_outbox`) in `data/md_sadique_amin_production_ledger.db`
"""

from __future__ import annotations

import json
import mimetypes
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from core.resilience import CircuitBreaker, CircuitBreakerOpenError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEDGER_DB_PATH = PROJECT_ROOT / "data" / "md_sadique_amin_production_ledger.db"
PUBLORA_CONFIG_PATH = PROJECT_ROOT / "secrets" / "publora_config.json"
DOTENV_PATH = PROJECT_ROOT / ".env"

DEFAULT_PUBLORA_BASE_URL = "https://api.publora.com/api/v1"
DEFAULT_PUBLORA_MCP_URL = "https://mcp.publora.com"

STARTER_PLAN_LIMITS: Dict[str, Any] = {
    "plan": "Starter",
    "max_channels": 3,
    "monthly_posts": 15,
    "concurrent_scheduled_slots": 3,
    "schedule_horizon_days": 7,
    "supported_platforms": [
        "instagram",
        "threads",
        "linkedin",
        "tiktok",
        "youtube",
        "facebook",
        "bluesky",
        "mastodon",
        "telegram",
    ],
}


def mask_secret(secret: str) -> str:
    """Return a non-reversible masked key prefix safe for logs, APIs, and diagnostics."""
    if not secret:
        return ""
    if len(secret) <= 12:
        return "***"
    return f"{secret[:12]}..."


def _parse_dotenv(dotenv_path: Path) -> Dict[str, str]:
    """Read key=value pairs from `.env` without mutating process environment."""
    values: Dict[str, str] = {}
    if not dotenv_path.exists():
        return values
    try:
        for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            if key:
                values[key] = val
    except Exception:
        return {}
    return values


def _infer_media_type(file_path: Path) -> tuple[str, str]:
    """Return `(content_type, publora_media_type)` tuple from a local file path."""
    guessed, _ = mimetypes.guess_type(str(file_path))
    content_type = guessed or "application/octet-stream"
    if content_type.startswith("image/"):
        return content_type, "image"
    if content_type.startswith("video/"):
        return content_type, "video"
    if content_type == "application/pdf":
        return content_type, "document"
    return "image/jpeg", "image"


def _parse_mcp_payload(response: requests.Response) -> Dict[str, Any]:
    """Parse either plain JSON or Server-Sent Events (`event: message\\ndata: ...`) MCP responses."""
    raw = response.text.strip()
    if not raw:
        return {}
    try:
        return response.json()
    except Exception:
        pass
    for line in raw.splitlines():
        if line.startswith("data:"):
            candidate = line[len("data:") :].strip()
            if candidate:
                try:
                    return json.loads(candidate)
                except Exception:
                    continue
    return {"raw_sse": raw[:500]}


class PubloraEnterpriseAdapter:
    """Cloud multi-channel publisher & MCP client backed by Publora API v1."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        mcp_url: Optional[str] = None,
        api_key: Optional[str] = None,
        db_path: Optional[Path] = None,
        breaker: Optional[CircuitBreaker] = None,
    ) -> None:
        cfg = self._load_config()
        dotenv = _parse_dotenv(DOTENV_PATH)

        raw_base = (
            base_url
            or os.environ.get("PUBLORA_BASE_URL")
            or cfg.get("PUBLORA_BASE_URL")
            or dotenv.get("PUBLORA_BASE_URL")
            or DEFAULT_PUBLORA_BASE_URL
        )
        raw_mcp = (
            mcp_url
            or os.environ.get("PUBLORA_MCP_URL")
            or cfg.get("PUBLORA_MCP_URL")
            or dotenv.get("PUBLORA_MCP_URL")
            or DEFAULT_PUBLORA_MCP_URL
        )
        raw_key = (
            api_key
            if api_key is not None
            else (
                os.environ.get("PUBLORA_API_KEY")
                or cfg.get("PUBLORA_API_KEY")
                or dotenv.get("PUBLORA_API_KEY")
                or ""
            )
        )

        self.base_url = raw_base.rstrip("/")
        self.mcp_url = raw_mcp.rstrip("/")
        self.api_key = raw_key.strip()
        self.db_path = Path(db_path) if db_path else LEDGER_DB_PATH
        self.breaker = breaker or CircuitBreaker(
            "publora_api",
            failure_threshold=3,
            recovery_timeout_sec=60.0,
        )
        self._ensure_outbox_table()

    @staticmethod
    def _load_config() -> Dict[str, Any]:
        if PUBLORA_CONFIG_PATH.exists():
            try:
                return json.loads(PUBLORA_CONFIG_PATH.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def is_configured(self) -> bool:
        """Return True when a non-empty Publora API key is available."""
        return bool(self.api_key)

    def _rest_headers(
        self,
        json_mode: bool = True,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, str]:
        hdrs: Dict[str, str] = {}
        if self.api_key:
            hdrs["x-publora-key"] = self.api_key
        if json_mode:
            hdrs["Content-Type"] = "application/json"
        if idempotency_key:
            hdrs["Idempotency-Key"] = idempotency_key
        return hdrs

    def _ensure_outbox_table(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS enterprise_publish_outbox (
                    job_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    platform TEXT NOT NULL,
                    caption TEXT NOT NULL,
                    media_path TEXT,
                    postiz_payload TEXT NOT NULL,
                    status TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    remote_id TEXT,
                    last_error TEXT
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
        timeout: float = 15.0,
    ) -> Dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("Publora API key is not configured.")
        url = f"{self.base_url}{path}"
        headers = self._rest_headers(json_mode=(json_body is not None), idempotency_key=idempotency_key)

        def _do_http() -> Dict[str, Any]:
            resp = requests.request(
                method=method.upper(),
                url=url,
                headers=headers,
                json=json_body,
                params=params,
                timeout=timeout,
            )
            if resp.status_code >= 400:
                snippet = resp.text[:300].strip()
                raise RuntimeError(f"Publora {method.upper()} {path} failed HTTP {resp.status_code}: {snippet}")
            return resp.json()

        return self.breaker.call(_do_http)

    def list_connections(self, timeout: float = 10.0) -> List[Dict[str, Any]]:
        """List connected Publora social channels using `GET /platform-connections`."""
        data = self._request("GET", "/platform-connections", timeout=timeout)
        connections = data.get("connections", [])
        normalized: List[Dict[str, Any]] = []
        for conn in connections:
            pid = str(conn.get("platformId", ""))
            inferred_platform = pid.split("-", 1)[0] if "-" in pid else pid
            normalized.append(
                {
                    **conn,
                    "platform": conn.get("platform") or inferred_platform,
                }
            )
        return normalized

    @staticmethod
    def resolve_platform_ids(
        target_platforms: Optional[List[str]],
        connections: List[Dict[str, Any]],
    ) -> List[str]:
        """Resolve short platform names (`instagram`) or exact `platformId`s to active targets."""
        active = [
            c
            for c in connections
            if c.get("platformId") and c.get("connectionStatus", "active") == "active"
        ]
        if not target_platforms:
            return [str(c["platformId"]) for c in active]

        requested = {t.strip().lower() for t in target_platforms if t and t.strip()}
        resolved: List[str] = []
        for conn in active:
            pid = str(conn["platformId"])
            ptype = (conn.get("platform") or pid.split("-", 1)[0]).lower()
            if pid.lower() in requested or ptype in requested:
                resolved.append(pid)
        return resolved

    def list_posts(self, page: int = 1, limit: int = 20, timeout: float = 10.0) -> Dict[str, Any]:
        """Fetch paginated Publora post groups (`GET /list-posts`)."""
        return self._request("GET", "/list-posts", params={"page": page, "limit": limit}, timeout=timeout)

    def get_post(self, post_group_id: str, timeout: float = 10.0) -> Dict[str, Any]:
        """Fetch single post group details (`GET /get-post/{postGroupId}`)."""
        return self._request("GET", f"/get-post/{post_group_id}", timeout=timeout)

    def delete_post(self, post_group_id: str, timeout: float = 10.0) -> Dict[str, Any]:
        """Delete a draft/scheduled post group and associated S3 media (`DELETE /delete-post/{postGroupId}`)."""
        return self._request("DELETE", f"/delete-post/{post_group_id}", timeout=timeout)

    def create_post(
        self,
        content: str,
        platforms: List[str],
        scheduled_time: Optional[str] = None,
        publish_now: bool = False,
        platform_settings: Optional[Dict[str, Any]] = None,
        timeout: float = 15.0,
    ) -> Dict[str, Any]:
        """Create a post group (`POST /create-post`). Omit timing fields to save as draft."""
        body: Dict[str, Any] = {"content": content, "platforms": platforms}
        if scheduled_time:
            body["scheduledTime"] = scheduled_time
        elif publish_now:
            body["publishNow"] = True
        if platform_settings:
            body["platformSettings"] = platform_settings
        return self._request(
            "POST",
            "/create-post",
            json_body=body,
            idempotency_key=str(uuid.uuid4()),
            timeout=timeout,
        )

    def get_upload_url(
        self,
        file_name: str,
        content_type: str,
        media_type: str,
        post_group_id: str,
        timeout: float = 15.0,
    ) -> Dict[str, Any]:
        """Request pre-signed S3 upload URL (`POST /get-upload-url`)."""
        return self._request(
            "POST",
            "/get-upload-url",
            json_body={
                "fileName": file_name,
                "contentType": content_type,
                "type": media_type,
                "postGroupId": post_group_id,
            },
            timeout=timeout,
        )

    @staticmethod
    def upload_bytes_to_s3(
        upload_url: str,
        payload: bytes,
        content_type: str,
        timeout: float = 30.0,
    ) -> str:
        """Upload raw binary bytes directly to S3 pre-signed URL without Publora auth headers."""
        resp = requests.put(
            upload_url,
            data=payload,
            headers={"Content-Type": content_type},
            timeout=timeout,
        )
        if resp.status_code >= 400:
            raise RuntimeError(f"S3 PUT failed HTTP {resp.status_code}: {resp.text[:200]}")
        return str(resp.headers.get("ETag", "")).strip('"')

    def complete_media(self, media_file_id: str, timeout: float = 20.0) -> Dict[str, Any]:
        """Finalize and probe uploaded media (`POST /complete-media/{mediaFileId}`)."""
        return self._request("POST", f"/complete-media/{media_file_id}", timeout=timeout)

    def update_post(
        self,
        post_group_id: str,
        payload: Dict[str, Any],
        timeout: float = 15.0,
    ) -> Dict[str, Any]:
        """Update post content, status, or schedule (`PUT /update-post/{postGroupId}`)."""
        return self._request(
            "PUT",
            f"/update-post/{post_group_id}",
            json_body=payload,
            idempotency_key=str(uuid.uuid4()),
            timeout=timeout,
        )

    def attach_media_to_draft(
        self,
        post_group_id: str,
        media_path: str,
        timeout: float = 30.0,
    ) -> Dict[str, Any]:
        """Execute full pre-signed S3 upload + server-side probe for an existing draft post group."""
        fpath = Path(media_path)
        if not fpath.exists() or not fpath.is_file():
            raise FileNotFoundError(f"Media file not found: {media_path}")
        content_type, media_type = _infer_media_type(fpath)
        raw_bytes = fpath.read_bytes()

        up_res = self.get_upload_url(
            file_name=fpath.name,
            content_type=content_type,
            media_type=media_type,
            post_group_id=post_group_id,
            timeout=timeout,
        )
        upload_url = up_res["uploadUrl"]
        media_id = up_res["mediaId"]
        etag = self.upload_bytes_to_s3(upload_url, raw_bytes, content_type, timeout=timeout)
        probe = self.complete_media(media_id, timeout=timeout)
        return {
            "mediaId": media_id,
            "fileUrl": up_res.get("fileUrl"),
            "etag": etag,
            "mediaFile": probe.get("mediaFile", {}),
        }

    def call_mcp_tool(
        self,
        tool_name: str = "account_context",
        arguments: Optional[Dict[str, Any]] = None,
        timeout: float = 12.0,
    ) -> Dict[str, Any]:
        """Invoke a Publora MCP JSON-RPC tool over `https://mcp.publora.com`."""
        if not self.api_key:
            raise RuntimeError("Publora API key is not configured.")
        mcp_headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }

        def _do_mcp() -> Dict[str, Any]:
            r_init = requests.post(
                self.mcp_url,
                headers=mcp_headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {},
                        "clientInfo": {"name": "md-sadique-amin-enterprise", "version": "1.0.0"},
                    },
                },
                timeout=timeout,
            )
            r_init.raise_for_status()
            sid = r_init.headers.get("mcp-session-id")
            call_headers = dict(mcp_headers)
            if sid:
                call_headers["mcp-session-id"] = sid
            r_call = requests.post(
                self.mcp_url,
                headers=call_headers,
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": tool_name, "arguments": arguments or {}},
                },
                timeout=timeout,
            )
            r_call.raise_for_status()
            parsed = _parse_mcp_payload(r_call)
            content_items = parsed.get("result", {}).get("content", [])
            if content_items and isinstance(content_items[0], dict) and "text" in content_items[0]:
                try:
                    return json.loads(content_items[0]["text"])
                except Exception:
                    return {"text": content_items[0]["text"]}
            return parsed

        return self.breaker.call(_do_mcp)

    def _enqueue_outbox(
        self,
        job_id: str,
        platforms: List[str],
        caption: str,
        media_path: Optional[str],
        payload: Dict[str, Any],
        status: str,
        attempts: int = 0,
        remote_id: Optional[str] = None,
        last_error: Optional[str] = None,
    ) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO enterprise_publish_outbox
                (job_id, created_at, platform, caption, media_path, postiz_payload, status, attempts, remote_id, last_error)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    datetime.now(timezone.utc).isoformat(),
                    "publora:" + ",".join(platforms or ["all"]),
                    caption,
                    media_path,
                    json.dumps(payload, ensure_ascii=False),
                    status,
                    attempts,
                    remote_id,
                    last_error,
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def publish_or_queue(
        self,
        caption: str,
        media_path: Optional[str] = None,
        target_platforms: Optional[List[str]] = None,
        post_type: str = "draft",
        scheduled_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Publish, schedule, or draft via Publora Cloud API (draft-first for media),
        recording every dispatch cleanly into the local SQLite outbox.
        """
        job_id = str(uuid.uuid4())
        requested_platforms = target_platforms or ["instagram", "threads", "linkedin"]
        has_media = bool(media_path and Path(media_path).exists())

        base_payload: Dict[str, Any] = {
            "provider": "publora",
            "caption": caption,
            "target_platforms": requested_platforms,
            "post_type": post_type,
            "media_path": media_path,
            "scheduled_time": scheduled_time,
        }

        if post_type == "dry_run" or not self.is_configured():
            reason = "dry_run" if post_type == "dry_run" else "publora_api_key_not_configured"
            self._enqueue_outbox(
                job_id=job_id,
                platforms=requested_platforms,
                caption=caption,
                media_path=media_path,
                payload=base_payload,
                status="queued_offline",
                attempts=0,
                last_error=reason,
            )
            return {
                "ok": True,
                "mode": "queued_offline",
                "job_id": job_id,
                "platforms": requested_platforms,
                "reason": reason,
            }

        try:
            connections = self.list_connections()
            target_ids = self.resolve_platform_ids(requested_platforms, connections)
            if not target_ids:
                self._enqueue_outbox(
                    job_id=job_id,
                    platforms=requested_platforms,
                    caption=caption,
                    media_path=media_path,
                    payload=base_payload,
                    status="queued_offline",
                    attempts=1,
                    last_error="no_active_publora_connections",
                )
                return {
                    "ok": False,
                    "mode": "queued_offline",
                    "job_id": job_id,
                    "platforms": requested_platforms,
                    "reason": "no_active_publora_connections",
                }

            media_info: Optional[Dict[str, Any]] = None
            if has_media and media_path:
                draft = self.create_post(content=caption, platforms=target_ids)
                pgid = draft["postGroupId"]
                media_info = self.attach_media_to_draft(pgid, media_path)
                final_status = "draft"
                if post_type == "now":
                    self.update_post(pgid, {"publishNow": True})
                    final_status = "published"
                elif post_type == "schedule" and scheduled_time:
                    self.update_post(pgid, {"status": "scheduled", "scheduledTime": scheduled_time})
                    final_status = "scheduled"
            else:
                res = self.create_post(
                    content=caption,
                    platforms=target_ids,
                    scheduled_time=scheduled_time if post_type == "schedule" else None,
                    publish_now=(post_type == "now"),
                )
                pgid = res["postGroupId"]
                final_status = "published" if post_type == "now" else ("scheduled" if scheduled_time else "draft")

            outbox_status = "sent" if final_status in ("published", "scheduled") else "pending"
            self._enqueue_outbox(
                job_id=job_id,
                platforms=target_ids,
                caption=caption,
                media_path=media_path,
                payload={**base_payload, "resolved_platform_ids": target_ids, "media": media_info},
                status=outbox_status,
                attempts=1,
                remote_id=pgid,
            )
            return {
                "ok": True,
                "mode": "publora_live",
                "job_id": job_id,
                "postGroupId": pgid,
                "status": final_status,
                "platforms": target_ids,
                "media": media_info,
            }
        except (CircuitBreakerOpenError, Exception) as exc:
            self._enqueue_outbox(
                job_id=job_id,
                platforms=requested_platforms,
                caption=caption,
                media_path=media_path,
                payload=base_payload,
                status="queued_offline",
                attempts=1,
                last_error=str(exc),
            )
            return {
                "ok": False,
                "mode": "queued_offline",
                "job_id": job_id,
                "platforms": requested_platforms,
                "error": str(exc),
            }

    def outbox_stats(self) -> Dict[str, int]:
        """Return total, pending, and sent counts for Publora entries in the outbox ledger."""
        conn = sqlite3.connect(self.db_path)
        try:
            total = conn.execute(
                "SELECT COUNT(*) FROM enterprise_publish_outbox WHERE platform LIKE 'publora:%'"
            ).fetchone()[0]
            pending = conn.execute(
                "SELECT COUNT(*) FROM enterprise_publish_outbox WHERE platform LIKE 'publora:%' AND status IN ('queued_offline', 'pending')"
            ).fetchone()[0]
            sent = conn.execute(
                "SELECT COUNT(*) FROM enterprise_publish_outbox WHERE platform LIKE 'publora:%' AND status = 'sent'"
            ).fetchone()[0]
            return {"total": int(total), "pending": int(pending), "sent": int(sent)}
        finally:
            conn.close()

    def diagnostics(self, live_probe: bool = False) -> Dict[str, Any]:
        """Return Publora integration health summary without exposing raw credentials."""
        diag: Dict[str, Any] = {
            "service": "Publora Cloud REST v1 & MCP",
            "configured": self.is_configured(),
            "api_key_masked": mask_secret(self.api_key),
            "base_url": self.base_url,
            "mcp_url": self.mcp_url,
            "circuit_state": self.breaker.state.value,
            "starter_limits": STARTER_PLAN_LIMITS,
            "outbox_stats": self.outbox_stats(),
        }
        if live_probe and self.is_configured():
            try:
                conns = self.list_connections(timeout=4.0)
                posts = self.list_posts(page=1, limit=5, timeout=4.0)
                diag["live_probe"] = {
                    "ok": True,
                    "connected_channels": [
                        {
                            "platform": c.get("platform"),
                            "platformId": c.get("platformId"),
                            "username": c.get("username"),
                            "connectionStatus": c.get("connectionStatus"),
                            "tokenStatus": c.get("tokenStatus"),
                            "tokenExpiresIn": c.get("tokenExpiresIn"),
                        }
                        for c in conns
                    ],
                    "posts_total": posts.get("pagination", {}).get("totalItems", 0),
                }
            except Exception as exc:
                diag["live_probe"] = {"ok": False, "error": str(exc)}
        return diag


publora_enterprise_adapter = PubloraEnterpriseAdapter()
