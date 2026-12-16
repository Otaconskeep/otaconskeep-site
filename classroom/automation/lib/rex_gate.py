# -*- coding: utf-8 -*-
"""Quiet REX approval gate for Classroom education changes.

No Discord, no TTS, no Echo. Writes a local queue file and optionally opens a
REX card via the local Otacon HTTP API when available.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def queue_path(state_dir: Path) -> Path:
    return state_dir / "education_rex_queue.json"


def load_queue(state_dir: Path) -> dict[str, Any]:
    path = queue_path(state_dir)
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"items": [], "updated_at": _utc()}


def save_queue(state_dir: Path, data: dict[str, Any]) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = _utc()
    path = queue_path(state_dir)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def enqueue(
    state_dir: Path,
    *,
    action: str,
    title: str,
    summary: str,
    class_ids: list[int],
    links: list[str] | None = None,
    auto_approve_updates: bool = True,
) -> dict[str, Any]:
    """Queue an education change for REX. Security updates may auto-approve."""
    q = load_queue(state_dir)
    item = {
        "id": f"edu_{_utc().replace(':', '').replace('-', '')}_{action}_{'-'.join(map(str, class_ids[:3]))}",
        "action": action,
        "title": title[:160],
        "summary": summary[:1200],
        "class_ids": class_ids,
        "links": (links or [])[:8],
        "status": "approved" if (action == "update_existing" and auto_approve_updates) else "awaiting_rex",
        "created_at": _utc(),
        "rex_id": None,
    }
    # Prefer quiet local queue; try Otacon only if configured
    base = (os.environ.get("OTACON_REX_BASE") or "http://127.0.0.1:5757").rstrip("/")
    if item["status"] == "awaiting_rex":
        try:
            payload = {
                "title": f"Classroom education: {title}"[:140],
                "description": summary[:1500],
                "source": "classroom_education",
                "work_class": "ops",
                "status": "awaiting_review",
                "needs_real_dispatch": False,
                "autonomy_eligible": True,
                "domain": "education",
                "recommended_action": "Review curriculum change; approve publish PR if technically sound.",
            }
            req = urllib.request.Request(
                f"{base}/api/rex/proposals/upsert",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "User-Agent": "classroom-rex-gate/1.0"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                body = resp.read().decode("utf-8", "replace")
                try:
                    data = json.loads(body)
                    item["rex_id"] = data.get("id") or data.get("rex_id")
                except Exception:
                    item["rex_note"] = "rex_response_unparsed"
        except Exception as e:
            # Fail open to local queue only — never Discord, never secrets
            item["rex_note"] = f"local_queue_only:{type(e).__name__}"

    q.setdefault("items", []).insert(0, item)
    q["items"] = q["items"][:100]
    save_queue(state_dir, q)
    return item


def is_approved(state_dir: Path, item_id: str) -> bool:
    q = load_queue(state_dir)
    for it in q.get("items") or []:
        if it.get("id") == item_id:
            return str(it.get("status") or "") in {"approved", "published"}
    return False
