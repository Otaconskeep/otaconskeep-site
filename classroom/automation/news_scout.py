#!/usr/bin/env python3
"""Otaconskeep News Intelligence → curriculum gap analysis (quiet, fail-closed).

Primary source: Otaconskeep AI & Homelab (+ SE) RSS. Does not publish lessons.
Creates a gap report and may enqueue quiet REX/education queue items.
Never touches core class numbering.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import JsonLogger, load_config, new_run_id, publication_lock, utc_now, atomic_write_json
from lib.content_security import scan_text
from lib.curriculum import discover_existing_classes
from lib.gap_analysis import analyze_feed, load_roadmap_titles
from lib.rex_gate import enqueue

PRIMARY_FEEDS = [
    {
        "name": "otaconskeep_ai_homelab",
        "url": os.environ.get(
            "OTACONSKEEP_AI_HOMELAB_FEED",
            "https://otaconskeep.github.io/news/ai-homelab/feed.xml",
        ),
        "kind": "rss",
    },
    {
        "name": "otaconskeep_se",
        "url": os.environ.get(
            "OTACONSKEEP_SE_FEED",
            "https://otaconskeep.github.io/news/systems-engineering/feed.xml",
        ),
        "kind": "rss",
    },
]


def load_rejects(cfg) -> set[str]:
    path = cfg.news_reject_path
    seen: set[str] = set()
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                seen.add(json.loads(line).get("fingerprint", ""))
            except Exception:
                continue
    return seen


def append_reject(cfg, fingerprint: str, reason: str, title: str) -> None:
    cfg.news_reject_path.parent.mkdir(parents=True, exist_ok=True)
    with cfg.news_reject_path.open("a", encoding="utf-8") as f:
        f.write(
            json.dumps({"ts": utc_now(), "fingerprint": fingerprint, "reason": reason, "title": title[:160]})
            + "\n"
        )


def _strip(text: str) -> str:
    text = re.sub(r"(?is)<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", text).strip()


def parse_rss(xml: str, *, source: str, limit: int = 30) -> list[dict]:
    items: list[dict] = []
    try:
        root = ET.fromstring(xml)
    except ET.ParseError:
        # fallback regex for truncated/huge feeds
        for m in re.finditer(r"<item\b[^>]*>(.*?)</item>", xml, flags=re.I | re.S):
            block = m.group(1)
            def field(name: str) -> str:
                mm = re.search(
                    rf"<{name}[^>]*>\s*(?:<!\[CDATA\[(.*?)\]\]>|(.*?))\s*</{name}>",
                    block,
                    flags=re.I | re.S,
                )
                if not mm:
                    return ""
                return _strip(mm.group(1) if mm.group(1) is not None else (mm.group(2) or ""))
            title, link, desc, pub = field("title"), field("link"), field("description"), field("pubDate")
            if len(title) < 6 or not link.startswith("http"):
                continue
            items.append(
                {
                    "title": title[:180],
                    "url": link,
                    "summary": desc[:420],
                    "published": pub,
                    "source": source,
                    "practical_relevance": True,
                    "fingerprint": f"rss:{source}:{link}",
                }
            )
            if len(items) >= limit:
                break
        return items

    # RSS 2.0
    channel = root.find("channel")
    nodes = channel.findall("item") if channel is not None else root.findall(".//{*}item") or root.findall(".//{*}entry")
    for node in nodes:
        def text(tag: str) -> str:
            el = node.find(tag)
            if el is None:
                el = node.find(f"{{*}}{tag}")
            return _strip(el.text or "") if el is not None else ""

        title = text("title")
        link = text("link")
        if not link:
            link_el = node.find("{*}link")
            if link_el is not None:
                link = (link_el.attrib.get("href") or _strip(link_el.text or "")).strip()
        summary = text("description") or text("summary")
        published = text("pubDate") or text("published") or text("updated")
        if len(title) < 6 or not link.startswith("http"):
            continue
        items.append(
            {
                "title": title[:180],
                "url": link,
                "summary": summary[:420],
                "published": published,
                "source": source,
                "practical_relevance": True,
                "fingerprint": f"rss:{source}:{link}",
            }
        )
        if len(items) >= limit:
            break
    return items


def fetch_feed(url: str, timeout: int = 45) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "otaconskeep-classroom-news/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        # newest items first; 1.2MB covers recent editions
        return resp.read(1_200_000).decode("utf-8", errors="replace")


def write_noop_record(cfg, report: dict) -> Path:
    d = cfg.state_dir / "news_lab_runs"
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"intel_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    atomic_write_json(path, report)
    return path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    run_id = new_run_id("news_intel")
    logger = JsonLogger(cfg.log_dir / f"{run_id}.jsonl", run_id, "news-lab")
    try:
        with publication_lock(cfg, logger):
            logger.event("news_eval")
            rejects = load_rejects(cfg)
            candidates: list[dict] = []
            items: list[dict] = []

            for feed in PRIMARY_FEEDS:
                url = feed["url"]
                try:
                    xml = fetch_feed(url)
                    parsed = parse_rss(xml, source=feed["name"], limit=28)
                    for it in parsed:
                        fp = it["fingerprint"]
                        if fp in rejects:
                            candidates.append({"url": it["url"], "status": "rejected", "reason": "duplicate"})
                            continue
                        # light security scan on title/summary only
                        bad = scan_text(f"{it.get('title')}\n{it.get('summary')}")
                        if bad:
                            append_reject(cfg, fp, "content_security", it["title"])
                            candidates.append({"url": it["url"], "status": "rejected", "reason": "content_security"})
                            continue
                        items.append(it)
                        candidates.append({"url": it["url"], "status": "ingested", "source": feed["name"]})
                except Exception as e:
                    candidates.append({"url": url, "status": "rejected", "reason": f"fetch_failed:{type(e).__name__}"})

            published = set(discover_existing_classes(cfg.pack_dir).keys())
            roadmap = load_roadmap_titles(Path(cfg.classroom_dir) / "automation" / "roadmap.yaml")
            analysis = analyze_feed(items, published_ids=published, roadmap_titles=roadmap, limit=24)

            queued = []
            for d in analysis.get("decisions") or []:
                if d.get("action") == "skip":
                    continue
                # Enqueue quiet education items (updates auto-approved locally)
                item = enqueue(
                    cfg.state_dir,
                    action=str(d.get("action")),
                    title=str(d.get("title") or "education signal"),
                    summary=(
                        f"Action={d.get('action')} score={d.get('score')} reason={d.get('reason')}. "
                        f"Targets={d.get('target_class_ids')}. Source={d.get('url')}"
                    ),
                    class_ids=list(d.get("target_class_ids") or []),
                    links=[str(d.get("url"))] if d.get("url") else [],
                    auto_approve_updates=True,
                )
                queued.append({"id": item.get("id"), "status": item.get("status"), "action": d.get("action")})
                # Mark fingerprint seen so we don't thrash
                for it in items:
                    if it.get("url") == d.get("url"):
                        append_reject(cfg, it["fingerprint"], f"queued_{d.get('action')}", it["title"])
                        break

            report = {
                "ok": True,
                "bonus_lesson": None,
                "message": "News intelligence gap analysis complete (no auto-publish).",
                "candidates": candidates[:40],
                "gap_analysis": analysis.get("counts"),
                "queued": queued[:20],
                "core_class_ids_touched": [],
                "area": "news-lab",
                "feeds": [f["name"] for f in PRIMARY_FEEDS],
            }
            out = write_noop_record(cfg, report)
            gap_path = cfg.state_dir / "gap_report.json"
            atomic_write_json(gap_path, {"at": utc_now(), **analysis, "queued": queued})
            logger.event("news_intel_complete", report_path=str(out), gap_path=str(gap_path), **analysis.get("counts", {}))
            print(json.dumps(report, indent=2, ensure_ascii=True)[:4000])
            return 0
    except RuntimeError as e:
        if "lock busy" in str(e):
            print(json.dumps({"disposition": "lock_busy"}))
            return 75
        raise
    finally:
        logger.close()


if __name__ == "__main__":
    if os.environ.get("CLASSROOM_SITE_REPO") and "dryrun" in (os.environ.get("CLASSROOM_STATE_DIR") or ""):
        pass
    raise SystemExit(main())
