#!/usr/bin/env python3
"""Reusable editorial HTML/CSS -> 2x Retina PNG card generator via Headless Chrome."""

from __future__ import annotations

import html
import json
import shutil
import subprocess
from pathlib import Path

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome() -> str:
    if Path(DEFAULT_CHROME).exists():
        return DEFAULT_CHROME
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise FileNotFoundError("Headless Chrome/Chromium binary not found.")


def build_editorial_html(spec: dict) -> str:
    eyebrow_left = html.escape(spec.get("eyebrow_left", "CURATED LIST"))
    eyebrow_right = html.escape(spec.get("eyebrow_right", "RANKED"))
    headline_prefix = html.escape(spec.get("headline_prefix", ""))
    headline_accent = html.escape(spec.get("headline_accent", ""))
    headline_suffix = html.escape(spec.get("headline_suffix", ""))
    footer_left = html.escape(spec.get("footer_left", "kaydet, lazım olur"))
    footer_right = html.escape(spec.get("footer_right", "@DevBruceWayne"))
    items = spec.get("items", [])

    mid = (len(items) + 1) // 2
    left_items = items[:mid]
    right_items = items[mid:]

    def render_col(col_items: list[dict]) -> str:
        rows = []
        for item in col_items:
            rank = html.escape(str(item.get("rank", "")))
            badge = html.escape(str(item.get("badge", "")))
            bg = html.escape(str(item.get("bg", "#1C1917")))
            fg = html.escape(str(item.get("fg", "#F5F2EB")))
            title = html.escape(str(item.get("title", "")))
            desc = html.escape(str(item.get("desc", "")))
            author = html.escape(str(item.get("author", "")))
            rows.append(
                f"""
                <div class="row">
                  <div class="rank">{rank}</div>
                  <div class="icon" style="background:{bg};color:{fg};">{badge}</div>
                  <div class="meta">
                    <div class="title">{title}</div>
                    <div class="desc">{desc}</div>
                    <div class="author">{author}</div>
                  </div>
                </div>
                """
            )
        return "\n".join(rows)

    accent_html = f" <em>{headline_accent}</em> " if headline_accent else " "
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px;
    height: 1200px;
    background: #F4F0E8;
    color: #161514;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }}
  .canvas {{
    width: 1200px;
    height: 1200px;
    padding: 58px 66px 50px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background:
      radial-gradient(circle at 85% 12%, rgba(214, 206, 190, 0.28), transparent 45%),
      #F4F0E8;
  }}
  .eyebrow {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-family: "SF Mono", Menlo, Monaco, monospace;
    font-size: 16px;
    letter-spacing: 0.14em;
    color: #6B665E;
    text-transform: uppercase;
    padding-bottom: 18px;
    border-bottom: 2px solid #161514;
  }}
  .headline {{
    margin-top: 28px;
    margin-bottom: 30px;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 72px;
    line-height: 1.05;
    letter-spacing: -0.02em;
    font-weight: 400;
    color: #161514;
  }}
  .headline em {{ font-style: italic; font-weight: 700; }}
  .grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    column-gap: 54px;
    flex: 1;
    align-content: start;
  }}
  .col {{ display: flex; flex-direction: column; }}
  .row {{
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 27px 0;
    border-top: 1px solid #DFD9CE;
  }}
  .rank {{
    width: 46px;
    font-family: Georgia, "Times New Roman", serif;
    font-style: italic;
    font-size: 38px;
    color: #3D3A35;
    flex-shrink: 0;
  }}
  .icon {{
    width: 62px;
    height: 62px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: "SF Mono", Menlo, monospace;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.04em;
    flex-shrink: 0;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    border: 1px solid rgba(0, 0, 0, 0.06);
  }}
  .meta {{ min-width: 0; display: flex; flex-direction: column; gap: 4px; }}
  .title {{ font-size: 23px; font-weight: 700; color: #161514; letter-spacing: -0.01em; line-height: 1.2; }}
  .desc {{ font-size: 17px; color: #4A4640; line-height: 1.3; }}
  .author {{ font-family: "SF Mono", Menlo, monospace; font-size: 14px; color: #847E74; margin-top: 2px; }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 18px;
    border-top: 1px solid #D5CEC2;
    font-family: "SF Mono", Menlo, monospace;
    font-size: 16px;
    color: #787268;
  }}
  .footer-right {{ color: #161514; font-weight: 600; }}
</style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="eyebrow">
        <span>{eyebrow_left}</span>
        <span>{eyebrow_right}</span>
      </div>
      <h1 class="headline">{headline_prefix}{accent_html}{headline_suffix}</h1>
    </div>
    <div class="grid">
      <div class="col">{render_col(left_items)}</div>
      <div class="col">{render_col(right_items)}</div>
    </div>
    <div class="footer">
      <span>{footer_left}</span>
      <span class="footer-right">{footer_right}</span>
    </div>
  </div>
</body>
</html>
"""


def render_editorial_card(spec_path: Path, out_png: Path) -> Path:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    html_text = build_editorial_html(spec)
    html_path = out_png.with_suffix(".html")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(html_text, encoding="utf-8")

    chrome = find_chrome()
    subprocess.run(
        [
            chrome,
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--screenshot={out_png}",
            "--window-size=1200,1200",
            "--force-device-scale-factor=2",
            html_path.as_uri(),
        ],
        check=True,
    )
    return out_png
