# brucewayne-marketing-brain

[![CI](https://github.com/DevBruceWayne/brucewayne-marketing-brain/actions/workflows/ci.yml/badge.svg)](https://github.com/DevBruceWayne/brucewayne-marketing-brain/actions/workflows/ci.yml)

Zero-dependency local **Marketing Second Brain** (Obsidian Markdown Vault + SQLite + 2x Retina Editorial Card Generator) designed for founders and AI agents growing on X.

## Why?
AI agents forget what worked yesterday. This lightweight CLI keeps your brand voice, hook/idea bank, Markdown drafts, daily publishing logs, engagement metrics (`views`, `likes`, `bookmarks`, `bookmark_rate`), and editorial card rendering in one local workspace so every new session starts with real performance data.

## Quick Start
```bash
# 1. Initialize Obsidian vault + SQLite database
python3 brain.py --root ./vault init

# 2. Save a hook idea & generate an Obsidian Markdown draft
python3 brain.py --root ./vault idea --fmt "saha-notu" --hook "16 GB Mac RAM dolunca bulut derlemeye gectim"
python3 brain.py --root ./vault draft --fmt "saha-notu" --topic "Grok Build" --hook "16 GB Mac RAM dolunca..."

# 3. Lint draft text against brand voice rules (no links in main post, no AI templates)
python3 brain.py --root ./vault lint --text "Bugun yeni CLI aracimizi acik kaynak yaptim."

# 4. Render a 2x Retina (2400x2400) editorial card PNG from JSON via Headless Chrome
python3 brain.py --root ./vault card --spec ./spec.json --out ./card.png

# 5. Log published post & engagement metrics
python3 brain.py --root ./vault log --url "https://x.com/..." --fmt "saha-notu" --topic "Grok Build macOS"
python3 brain.py --root ./vault metric --url "https://x.com/..." --views 1929 --likes 14 --bookmarks 29

# 6. Query performance report & search past wins
python3 brain.py --root ./vault report
python3 brain.py --root ./vault search --query "Grok"
```

## Editorial Card Output Sample
Generated directly with `brain.py card`:

![Editorial Card Sample](docs/editorial-card-sample.png)

## License
[MIT](LICENSE)
