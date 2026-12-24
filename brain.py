#!/usr/bin/env python3
"""BruceWayne Marketing Second Brain: Obsidian Markdown + SQLite CLI."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DIRS = [
    "01-marka-kurallari",
    "02-formatlar",
    "03-taslaklar",
    "04-gunluk-log",
    "data",
]


def get_db(root: Path) -> sqlite3.Connection:
    db_path = root / "data" / "marketing.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_url TEXT UNIQUE NOT NULL,
            fmt TEXT NOT NULL,
            topic TEXT NOT NULL,
            views INTEGER NOT NULL DEFAULT 0,
            likes INTEGER NOT NULL DEFAULT 0,
            bookmarks INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def init_vault(root: Path) -> Path:
    for rel in DIRS:
        (root / rel).mkdir(parents=True, exist_ok=True)
    brand = root / "01-marka-kurallari" / "ses-tonu.md"
    if not brand.exists():
        brand.write_text(
            "# Marka ve Ses Tonu\n\n"
            "- Gercek saha deneyimi, sifir AI sablonu.\n"
            "- Ana gonderide dis link yok, kaynaklar Reply 1 icinde.\n",
            encoding="utf-8",
        )
    with get_db(root) as conn:
        conn.execute("SELECT 1")
    return root


def log_post(root: Path, url: str, fmt: str, topic: str) -> None:
    now = datetime.now(timezone.utc)
    ts = now.isoformat(timespec="seconds")
    day = now.strftime("%Y-%m-%d")
    with get_db(root) as conn:
        conn.execute(
            """
            INSERT INTO posts (post_url, fmt, topic, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(post_url) DO UPDATE SET fmt=excluded.fmt, topic=excluded.topic
            """,
            (url, fmt, topic, ts),
        )
        conn.commit()

    log_dir = root / "04-gunluk-log"
    log_dir.mkdir(parents=True, exist_ok=True)
    md = log_dir / f"{day}.md"
    line = f"- `{ts}` | **{fmt}** | {topic} -> {url}\n"
    with md.open("a", encoding="utf-8") as fh:
        fh.write(line)


def update_metrics(root: Path, url: str, views: int, likes: int, bookmarks: int) -> bool:
    with get_db(root) as conn:
        cur = conn.execute(
            "UPDATE posts SET views=?, likes=?, bookmarks=? WHERE post_url=?",
            (views, likes, bookmarks, url),
        )
        conn.commit()
        return cur.rowcount > 0


def format_report(root: Path) -> list[dict]:
    with get_db(root) as conn:
        rows = conn.execute(
            """
            SELECT fmt,
                   COUNT(*) AS post_count,
                   SUM(views) AS total_views,
                   SUM(likes) AS total_likes,
                   SUM(bookmarks) AS total_bookmarks
            FROM posts
            GROUP BY fmt
            ORDER BY total_bookmarks DESC, total_views DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def main() -> int:
    parser = argparse.ArgumentParser(description="Marketing Second Brain CLI")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Vault root directory")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="Initialize Obsidian-compatible marketing vault and SQLite DB")

    p_log = sub.add_parser("log", help="Log a published post")
    p_log.add_argument("--url", required=True)
    p_log.add_argument("--fmt", required=True)
    p_log.add_argument("--topic", required=True)

    p_met = sub.add_parser("metric", help="Update post engagement metrics")
    p_met.add_argument("--url", required=True)
    p_met.add_argument("--views", type=int, required=True)
    p_met.add_argument("--likes", type=int, required=True)
    p_met.add_argument("--bookmarks", type=int, required=True)

    sub.add_parser("report", help="Show best-performing content formats")

    args = parser.parse_args()
    if args.cmd == "init":
        init_vault(args.root)
        print(f"Vault initialized at {args.root}")
    elif args.cmd == "log":
        log_post(args.root, args.url, args.fmt, args.topic)
        print(f"Logged {args.url} under format '{args.fmt}'")
    elif args.cmd == "metric":
        ok = update_metrics(args.root, args.url, args.views, args.likes, args.bookmarks)
        if not ok:
            print(f"Post not found: {args.url}")
            return 1
        print(f"Updated metrics for {args.url}")
    elif args.cmd == "report":
        rows = format_report(args.root)
        for r in rows:
            print(
                f"{r['fmt']}: posts={r['post_count']} views={r['total_views']} "
                f"likes={r['total_likes']} bookmarks={r['total_bookmarks']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
