# -*- coding: utf-8 -*-
"""Curriculum gap analysis for Otaconskeep Classroom continuous education.

Scores news / release signals into: update_existing | create_new | skip.
Never invents filler classes — skip is the default when evidence is weak.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Prefer updating these published classes when matching software changes.
SOFTWARE_CLASS_HINTS = {
    "immich": [81, 82],
    "docker": [27, 28, 29, 36, 79, 80, 81, 82],
    "ollama": [94, 95, 96, 97],
    "open webui": [96],
    "home assistant": [8, 9, 10],  # module HA range in early curriculum naming varies
    "plex": [57],
    "jellyfin": [58, 59],
    "n8n": [14],
    "proxmox": [1, 2, 3],
    "cve": [81, 82, 86],
    "security": [21, 67, 71, 86],
    "llama.cpp": [92, 94, 95],
}

_TOPIC_RE = re.compile(
    r"\b(self-?host|homelab|ollama|local\s*llm|open-?source\s*ai|kubernetes|docker|podman|"
    r"proxmox|truenas|wireguard|tailscale|systemd|immich|jellyfin|plex|cve|security|"
    r"llama\.cpp|open\s*webui|home\s*assistant|n8n|arr|sonarr|radarr)\b",
    re.I,
)


@dataclass
class GapDecision:
    action: str  # update_existing | create_new | skip
    reason: str
    target_class_ids: list[int]
    score: float
    title: str
    url: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "action": self.action,
            "reason": self.reason,
            "target_class_ids": self.target_class_ids,
            "score": self.score,
            "title": self.title,
            "url": self.url,
        }


def _blob(item: dict) -> str:
    return f"{item.get('title') or ''}\n{item.get('summary') or item.get('content') or ''}".lower()


def score_item(item: dict, *, published_ids: set[int], roadmap_titles: dict[int, str]) -> GapDecision:
    title = str(item.get("title") or "").strip()
    url = str(item.get("url") or "").strip()
    blob = _blob(item)
    if not url.startswith("https://"):
        return GapDecision("skip", "missing_https_url", [], 0.0, title, url)
    if not _TOPIC_RE.search(blob):
        return GapDecision("skip", "not_homelab_or_ai_relevant", [], 0.0, title, url)
    # Do not drive curriculum updates from RC/beta/nightly noise
    if re.search(r"\b(rc\.?\d*|beta|alpha|nightly|dev-master|pre-?release)\b", blob) or re.search(r"/tag/[^\s]*rc", url, re.I):
        return GapDecision("skip", "pre_release_or_rc", [], 0.0, title, url)

    score = 1.0
    if any(k in blob for k in ("cve", "critical", "security", "rce", "vulnerability")):
        score += 4.0
    if any(k in blob for k in ("release", "released", "version", "update")):
        score += 1.5
    if "otaconskeep.github.io/news" in url or item.get("source") == "otaconskeep_ai_homelab":
        score += 1.0

    # Map to existing classes for updates
    targets: list[int] = []
    for key, ids in SOFTWARE_CLASS_HINTS.items():
        if key in blob:
            for i in ids:
                if i in published_ids and i not in targets:
                    targets.append(i)
            score += 1.0

    # Strong software-change signal → update existing when possible
    if targets and score >= 4.0:
        return GapDecision(
            "update_existing",
            "software_or_security_change_matches_published_class",
            targets[:3],
            score,
            title,
            url,
        )

    # New class only for clear missing-skill signals with high score and roadmap room
    unpublished = [n for n in sorted(roadmap_titles) if n not in published_ids]
    if score >= 6.0 and unpublished and any(k in blob for k in ("new", "introduce", "getting started", "fundamentals")):
        # Do not auto-pick filler — require caller to bind a roadmap id
        return GapDecision(
            "create_new",
            "high_value_gap_candidate_bind_to_roadmap",
            unpublished[:1],
            score,
            title,
            url,
        )

    if score >= 3.0:
        return GapDecision(
            "skip",
            "monitor_only_insufficient_for_lesson_change",
            targets[:2],
            score,
            title,
            url,
        )
    return GapDecision("skip", "low_score", [], score, title, url)


def analyze_feed(
    items: list[dict],
    *,
    published_ids: set[int],
    roadmap_titles: dict[int, str],
    limit: int = 20,
) -> dict[str, Any]:
    decisions = [score_item(it, published_ids=published_ids, roadmap_titles=roadmap_titles) for it in items[:limit]]
    return {
        "ok": True,
        "counts": {
            "update_existing": sum(1 for d in decisions if d.action == "update_existing"),
            "create_new": sum(1 for d in decisions if d.action == "create_new"),
            "skip": sum(1 for d in decisions if d.action == "skip"),
        },
        "decisions": [d.to_dict() for d in decisions],
    }


def load_roadmap_titles(roadmap_path: Path) -> dict[int, str]:
    if not roadmap_path.is_file():
        return {}
    try:
        import yaml  # type: ignore
    except Exception:
        yaml = None
    text = roadmap_path.read_text(encoding="utf-8", errors="replace")
    if yaml:
        data = yaml.safe_load(text) or {}
        classes = data.get("classes") or {}
        return {int(k): str(v) for k, v in classes.items()}
    # minimal fallback parser
    out: dict[int, str] = {}
    for m in re.finditer(r"^\s*(\d+):\s*[\"']?(.+?)[\"']?\s*$", text, re.M):
        out[int(m.group(1))] = m.group(2).strip()
    return out
