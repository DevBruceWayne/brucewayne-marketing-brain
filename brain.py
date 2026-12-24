#!/usr/bin/env python3
"""BruceWayne Marketing Second Brain: Obsidian Markdown + SQLite CLI."""

from __future__ import annotations

import argparse
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from card import render_editorial_card

DIRS = [
    "01-marka-kurallari",
    "02-formatlar",
    "03-taslaklar",
    "04-gunluk-log",
    "data",
]

CIRCUMFLEX_CHARS = set("âîûÂÎÛ")
URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
NUMBERED_LIST_RE = re.compile(r"(?m)^\s*[1-3]\.\s+")


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:48] or "taslak"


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
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS ideas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hook TEXT NOT NULL,
            fmt TEXT NOT NULL,
            source_url TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'open',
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
            "- Ana gonderide dis link yok, kaynaklar Reply 1 icinde.\n"
            "- Uzun tire (em-dash) ve sapkali harf kullanma.\n",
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
    result = []
    for r in rows:
        item = dict(r)
        views = item["total_views"] or 0
        count = item["post_count"] or 1
        item["avg_views"] = round(views / count, 1)
        item["bookmark_rate"] = round((item["total_bookmarks"] / views) * 100, 2) if views > 0 else 0.0
        result.append(item)
    return result


def add_idea(root: Path, hook: str, fmt: str, source_url: str = "") -> int:
    now = datetime.now(timezone.utc)
    ts = now.isoformat(timespec="seconds")
    with get_db(root) as conn:
        cur = conn.execute(
            "INSERT INTO ideas (hook, fmt, source_url, created_at) VALUES (?, ?, ?, ?)",
            (hook, fmt, source_url, ts),
        )
        conn.commit()
        idea_id = int(cur.lastrowid)

    ideas_md = root / "02-formatlar" / "fikir-havuzu.md"
    ideas_md.parent.mkdir(parents=True, exist_ok=True)
    src = f" ({source_url})" if source_url else ""
    with ideas_md.open("a", encoding="utf-8") as fh:
        fh.write(f"- #{idea_id} [{fmt}] {hook}{src}\n")
    return idea_id


def create_draft(root: Path, fmt: str, topic: str, hook: str) -> Path:
    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    ts = now.isoformat(timespec="seconds")
    drafts_dir = root / "03-taslaklar"
    drafts_dir.mkdir(parents=True, exist_ok=True)
    path = drafts_dir / f"{day}-{_slugify(topic)}.md"
    content = (
        f"---\n"
        f"fmt: {fmt}\n"
        f"topic: {topic}\n"
        f"status: draft\n"
        f"created_at: {ts}\n"
        f"---\n\n"
        f"## Ana Gonderi\n\n"
        f"{hook}\n\n"
        f"## Reply 1 (Kaynak / Link)\n\n"
        f"- Repo veya kaynak linki buraya.\n\n"
        f"## Gorsel Notu\n\n"
        f"- Maskelenmis ekran goruntusu veya 1200x1200 kart.\n"
    )
    path.write_text(content, encoding="utf-8")
    return path


def search_brain(root: Path, query: str) -> dict[str, list[dict]]:
    pattern = f"%{query}%"
    with get_db(root) as conn:
        posts = conn.execute(
            "SELECT post_url, fmt, topic, views, likes, bookmarks FROM posts "
            "WHERE topic LIKE ? OR fmt LIKE ? ORDER BY bookmarks DESC, views DESC",
            (pattern, pattern),
        ).fetchall()
        ideas = conn.execute(
            "SELECT id, hook, fmt, source_url, status FROM ideas "
            "WHERE hook LIKE ? OR fmt LIKE ? ORDER BY id DESC",
            (pattern, pattern),
        ).fetchall()
    return {
        "posts": [dict(p) for p in posts],
        "ideas": [dict(i) for i in ideas],
    }


def lint_post(text: str) -> list[str]:
    issues: list[str] = []
    if not text.strip():
        return ["Metin bos."]
    if URL_RE.search(text):
        issues.append("Ana gonderide dis link var; linki Reply 1 icine tasi.")
    if "—" in text:
        issues.append("Uzun tire (em-dash) kullanma.")
    if any(ch in CIRCUMFLEX_CHARS for ch in text):
        issues.append("Sapkali harf (a/i/u circumflex) kullanma.")
    if "hype yok" in text.lower():
        issues.append("'Hype yok' kalibini kaldir.")
    if len(NUMBERED_LIST_RE.findall(text)) >= 2:
        issues.append("1. 2. 3. AI ozet sablonu tespit edildi; dogal akis yaz.")
    return issues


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

    p_idea = sub.add_parser("idea", help="Save a content idea or hook")
    p_idea.add_argument("--hook", required=True)
    p_idea.add_argument("--fmt", required=True)
    p_idea.add_argument("--source", default="")

    p_draft = sub.add_parser("draft", help="Create an Obsidian Markdown post draft")
    p_draft.add_argument("--fmt", required=True)
    p_draft.add_argument("--topic", required=True)
    p_draft.add_argument("--hook", required=True)

    p_search = sub.add_parser("search", help="Search logged posts and saved ideas")
    p_search.add_argument("--query", required=True)

    p_lint = sub.add_parser("lint", help="Check draft text against brand voice rules")
    lint_src = p_lint.add_mutually_exclusive_group(required=True)
    lint_src.add_argument("--text")
    lint_src.add_argument("--file", type=Path)

    p_card = sub.add_parser("card", help="Render a 2x Retina editorial PNG card from a JSON spec")
    p_card.add_argument("--spec", type=Path, required=True)
    p_card.add_argument("--out", type=Path, required=True)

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
                f"avg_views={r['avg_views']} likes={r['total_likes']} "
                f"bookmarks={r['total_bookmarks']} bookmark_rate={r['bookmark_rate']}%"
            )
    elif args.cmd == "idea":
        idea_id = add_idea(args.root, args.hook, args.fmt, args.source)
        print(f"Saved idea #{idea_id} under '{args.fmt}'")
    elif args.cmd == "draft":
        draft_path = create_draft(args.root, args.fmt, args.topic, args.hook)
        print(f"Created draft at {draft_path}")
    elif args.cmd == "search":
        res = search_brain(args.root, args.query)
        print(f"Posts ({len(res['posts'])}):")
        for p in res["posts"]:
            print(f"  - [{p['fmt']}] {p['topic']} ({p['views']} views, {p['bookmarks']} bm) -> {p['post_url']}")
        print(f"Ideas ({len(res['ideas'])}):")
        for i in res["ideas"]:
            print(f"  - #{i['id']} [{i['fmt']}] {i['hook']}")
    elif args.cmd == "lint":
        body = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
        issues = lint_post(body)
        if issues:
            for issue in issues:
                print(f"WARN: {issue}")
            return 1
        print("OK: Ses tonu ve kurallara uygun.")
    elif args.cmd == "card":
        out = render_editorial_card(args.spec, args.out)
        print(f"Rendered editorial card to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
