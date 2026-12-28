#!/usr/bin/env python3
"""Generate changelog.html and feed.xml (RSS 2.0) from releases.json."""

from datetime import datetime, timezone
from email.utils import format_datetime
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://hafnar-utv.github.io/noctron-launcher"
CHANGELOG_URL = f"{SITE_URL}/changelog.html"
FEED_URL = f"{SITE_URL}/feed.xml"
ICON_URL = f"{SITE_URL}/assets/noctron-icon.png"


def parse_rfc2822(iso_date: str) -> str:
    dt = datetime.strptime(iso_date, "%Y-%m-%d").replace(
        hour=12, minute=0, second=0, tzinfo=timezone.utc
    )
    return format_datetime(dt, usegmt=True)


def build_changelog_html(releases: list[dict]) -> str:
    articles = []
    for rel in releases:
        ver = html.escape(rel["version"])
        display_date = html.escape(rel["displayDate"])
        items_html = "\n".join(
            f"      <li>{html.escape(bullet)}</li>" for bullet in rel["highlights"]
        )
        articles.append(
            f"""  <article class="release" id="{ver}">
    <div class="release-head">
      <h2><a class="anchor" href="#{ver}">{ver}</a></h2>
      <span class="release-date">{display_date}</span>
    </div>
    <ul>
{items_html}
    </ul>
  </article>"""
        )

    articles_block = "\n\n".join(articles)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Changelog — Noctron Launcher</title>
<meta name="description" content="Release history and highlights for Noctron Launcher (com.noctron.launcher).">
<meta name="theme-color" content="#050608">
<link rel="icon" type="image/png" href="assets/noctron-icon.png">
<link rel="apple-touch-icon" href="assets/noctron-icon.png">
<link rel="alternate" type="application/rss+xml" title="Noctron Launcher Changelog" href="{FEED_URL}">
<style>
  :root {{
    color-scheme: dark;
    --bg: #050608;
    --panel: #0B0C0F;
    --fg: #E7E9EC;
    --muted: #8A929D;
    --line: #23262B;
    --accent: #C7CED8;
    --mono: ui-monospace, "SFMono-Regular", "JetBrains Mono", "DejaVu Sans Mono", Menlo, Consolas, monospace;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{
    background: var(--bg);
    color: var(--fg);
    font-family: var(--mono);
    font-size: 15px;
    line-height: 1.7;
    -webkit-font-smoothing: antialiased;
    padding: 56px 24px 80px;
  }}
  main {{ max-width: 720px; margin: 0 auto; }}
  .back {{
    display: inline-block;
    color: var(--muted);
    text-decoration: none;
    font-size: 13px;
    letter-spacing: 0.06em;
    margin-bottom: 32px;
  }}
  .back:hover, .back:focus-visible {{ color: var(--accent); }}
  .title-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 16px;
    margin-bottom: 12px;
  }}
  h1 {{
    font-size: 24px;
    font-weight: 400;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin: 0;
  }}
  .rss-link {{
    color: var(--muted);
    text-decoration: none;
    font-size: 12.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    border: 1px solid var(--line);
    border-radius: 5px;
    padding: 4px 10px;
    white-space: nowrap;
    transition: border-color 150ms ease, color 150ms ease;
  }}
  .rss-link:hover, .rss-link:focus-visible {{
    color: var(--fg);
    border-color: #5A6272;
  }}
  .lead {{
    margin: 0 0 36px;
    color: var(--muted);
    font-size: 14px;
  }}
  article.release {{
    padding: 24px 0;
    border-top: 1px solid var(--line);
  }}
  article.release:last-of-type {{
    border-bottom: 1px solid var(--line);
  }}
  .release-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 16px;
    margin-bottom: 12px;
  }}
  .release-head h2 {{
    font-size: 15px;
    font-weight: 500;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--fg);
    margin: 0;
  }}
  .release-head h2 a.anchor {{
    color: inherit;
    text-decoration: none;
  }}
  .release-head h2 a.anchor:hover {{
    text-decoration: underline;
  }}
  .release-date {{
    color: var(--muted);
    font-size: 13px;
    white-space: nowrap;
  }}
  ul {{
    margin: 0;
    padding-left: 18px;
    color: #D3D7DD;
  }}
  li {{
    margin-bottom: 8px;
    font-size: 14.5px;
  }}
  li:last-child {{ margin-bottom: 0; }}
  a {{ color: var(--accent); }}
  footer {{
    margin-top: 48px;
    color: var(--muted);
    font-size: 12.5px;
    letter-spacing: 0.04em;
  }}
  @media (max-width: 520px) {{
    body {{ padding: 36px 16px 64px; font-size: 14px; }}
    .title-row, .release-head {{ flex-wrap: wrap; gap: 8px; }}
  }}
</style>
</head>
<body>
<main>
  <a class="back" href="index.html">← Noctron Launcher</a>

  <div class="title-row">
    <h1>Changelog</h1>
    <a class="rss-link" href="feed.xml">RSS Feed</a>
  </div>
  <p class="lead">Highlights from public Google Play releases of Noctron Launcher.</p>

{articles_block}

  <footer>
    Noctron Launcher · <a href="index.html">Home</a> · <a href="privacy-policy.html">Privacy Policy</a> · <a href="licenses.html">Licenses</a> · <a href="feed.xml">RSS</a>
  </footer>
</main>
</body>
</html>
"""


def build_rss_xml(releases: list[dict]) -> str:
    last_build = parse_rfc2822(releases[0]["date"]) if releases else format_datetime(
        datetime.now(timezone.utc), usegmt=True
    )
    items = []
    for rel in releases:
        ver = html.escape(rel["version"])
        link = f"{CHANGELOG_URL}#{ver}"
        pub_date = parse_rfc2822(rel["date"])
        bullets_html = "".join(
            f"<li>{html.escape(bullet)}</li>" for bullet in rel["highlights"]
        )
        description = f"<ul>{bullets_html}</ul>"
        items.append(
            f"""    <item>
      <title>Noctron Launcher {ver}</title>
      <link>{link}</link>
      <guid isPermaLink="true">{link}</guid>
      <pubDate>{pub_date}</pubDate>
      <description><![CDATA[{description}]]></description>
    </item>"""
        )

    items_block = "\n".join(items)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Noctron Launcher Changelog</title>
    <link>{CHANGELOG_URL}</link>
    <description>Release history and highlights for Noctron Launcher (com.noctron.launcher).</description>
    <language>en</language>
    <lastBuildDate>{last_build}</lastBuildDate>
    <atom:link href="{FEED_URL}" rel="self" type="application/rss+xml" />
    <image>
      <url>{ICON_URL}</url>
      <title>Noctron Launcher Changelog</title>
      <link>{CHANGELOG_URL}</link>
    </image>
{items_block}
  </channel>
</rss>
"""


def main() -> None:
    releases = json.loads((ROOT / "releases.json").read_text(encoding="utf-8"))
    (ROOT / "changelog.html").write_text(build_changelog_html(releases), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_rss_xml(releases), encoding="utf-8")
    print(f"Generated changelog.html and feed.xml ({len(releases)} releases).")


if __name__ == "__main__":
    main()
