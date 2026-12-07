#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Md Sadique Amin Analytics & 24h Enterprise Reporting Engine
Aggregates metrics cleanly across:
1. md_sadique_amin_automation_records.db (content_logs, image_posts)
2. data/md_sadique_amin_production_ledger.db (daily_production_slots, enterprise_publish_outbox)
"""

from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
AUTOMATION_DB = ROOT_DIR / "workspace_files" / "db" / "md_sadique_amin_automation_records.db"
LEDGER_DB = ROOT_DIR / "data" / "md_sadique_amin_production_ledger.db"


def collect_24h_metrics() -> Dict[str, Any]:
    since_time = (datetime.now() - timedelta(hours=24)).isoformat()
    metrics: Dict[str, Any] = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "videos_24h": 0,
        "videos_success_24h": 0,
        "images_24h": 0,
        "production_slots_total": 0,
        "postiz_outbox_stats": {},
        "recent_videos": [],
    }

    if AUTOMATION_DB.exists():
        conn = sqlite3.connect(AUTOMATION_DB)
        try:
            cur = conn.cursor()
            cur.execute(
                "CREATE TABLE IF NOT EXISTS content_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, topic TEXT UNIQUE, category TEXT, script TEXT, video_path TEXT, youtube_video_id TEXT, status TEXT, duration_sec REAL)"
            )
            cur.execute(
                "CREATE TABLE IF NOT EXISTS image_posts (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, topic TEXT UNIQUE, category TEXT, hook TEXT, caption TEXT, image_path TEXT, platform TEXT, status TEXT)"
            )
            metrics["videos_24h"] = cur.execute(
                "SELECT COUNT(*) FROM content_logs WHERE timestamp >= ?", (since_time,)
            ).fetchone()[0]
            metrics["videos_success_24h"] = cur.execute(
                "SELECT COUNT(*) FROM content_logs WHERE timestamp >= ? AND (status LIKE 'SUCCESS%' OR status = 'UPLOADED')",
                (since_time,),
            ).fetchone()[0]
            metrics["images_24h"] = cur.execute(
                "SELECT COUNT(*) FROM image_posts WHERE timestamp >= ?", (since_time,)
            ).fetchone()[0]
            metrics["recent_videos"] = [
                {
                    "topic": r[0],
                    "category": r[1],
                    "youtube_video_id": r[2],
                    "status": r[3],
                    "timestamp": r[4],
                }
                for r in cur.execute(
                    "SELECT topic, category, youtube_video_id, status, timestamp FROM content_logs WHERE timestamp >= ? ORDER BY timestamp DESC LIMIT 5",
                    (since_time,),
                ).fetchall()
            ]
        finally:
            conn.close()

    if LEDGER_DB.exists():
        conn = sqlite3.connect(LEDGER_DB)
        try:
            cur = conn.cursor()
            tables = {
                row[0]
                for row in cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            if "daily_production_slots" in tables:
                metrics["production_slots_total"] = cur.execute(
                    "SELECT COUNT(*) FROM daily_production_slots"
                ).fetchone()[0]
            if "enterprise_publish_outbox" in tables:
                metrics["postiz_outbox_stats"] = {
                    str(k): int(v)
                    for k, v in cur.execute(
                        "SELECT status, COUNT(*) FROM enterprise_publish_outbox GROUP BY status"
                    ).fetchall()
                }
        finally:
            conn.close()

    return metrics


def get_24h_summary() -> str:
    m = collect_24h_metrics()
    total_posts = m["videos_24h"] + m["images_24h"]
    yt_quota_pct = round((m["videos_24h"] * 100) / 10000 * 100, 1)

    lines = [
        "=" * 78,
        f"MD SADIQUE AMIN AI 24-HOUR ENTERPRISE AUDIT ({m['generated_at']})",
        "=" * 78,
        f"  Total Posts (24h)      : {total_posts} (Videos: {m['videos_24h']}, Infographics: {m['images_24h']})",
        f"  Successful Posts       : {m['videos_success_24h'] + m['images_24h']}",
        f"  Ledger Production Slots: {m['production_slots_total']}",
        f"  Postiz Outbox Queue    : {json.dumps(m['postiz_outbox_stats'])}",
        f"  YouTube Quota Estimate : ~{m['videos_24h'] * 100} / 10,000 units ({yt_quota_pct}%)",
        "-" * 78,
        "LATEST PIPELINE ACTIVITY:",
    ]
    if m["recent_videos"]:
        for r in m["recent_videos"]:
            lines.append(
                f"  [{str(r['timestamp'])[:19]}] [{r['category']}] {str(r['topic'])[:40]} -> {r['status']} ({r['youtube_video_id']})"
            )
    else:
        lines.append("  No video activity recorded in the last 24 hours.")
    lines.append("=" * 78)
    summary_text = "\n".join(lines)
    print(summary_text)
    return summary_text


if __name__ == "__main__":
    get_24h_summary()
