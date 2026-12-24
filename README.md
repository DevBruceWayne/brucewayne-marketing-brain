# brucewayne-marketing-brain

Zero-dependency local **Marketing Second Brain** (Obsidian Markdown Vault + SQLite) designed for founders and AI agents growing on X.

## Why?
AI agents forget what worked yesterday. This lightweight CLI keeps your brand voice, daily publishing logs, and engagement metrics (`views`, `likes`, `bookmarks`) in one local Markdown + SQLite workspace so every new session starts with real performance data.

## Quick Start
```bash
python3 brain.py --root ./vault init
python3 brain.py --root ./vault log --url "https://x.com/..." --fmt "saha-notu" --topic "Grok Build macOS"
python3 brain.py --root ./vault metric --url "https://x.com/..." --views 1929 --likes 14 --bookmarks 29
python3 brain.py --root ./vault report
```

## License
MIT
