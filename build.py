#!/usr/bin/env python3
"""Zero-dependency static builder for the 8-language LessonFork website."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from templates import (
    render_help,
    render_home,
    render_not_found,
    render_page,
    render_privacy,
    route,
)

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / "content/locales.json").read_text(encoding="utf-8"))
DEFAULT = MANIFEST["default"]
PAGES = ("home", "help", "privacy")
DEFAULT_ORIGIN = "https://lesson-fork.luopeike.com"
DEFAULT_SUPPORT_EMAIL = "cameoshell09@gmail.com"
DEFAULT_APP_STORE_URL = "https://apps.apple.com/app/lessonfork/id6847926320"
INDEXNOW_KEY = "4f8e2a9c1d7b6e3f5a0c8d2e4b9a1f7c"

AI_CRAWLERS = (
    "Googlebot",
    "Google-Extended",
    "bingbot",
    "Applebot",
    "Applebot-Extended",
    "OAI-SearchBot",
    "GPTBot",
    "ChatGPT-User",
    "PerplexityBot",
    "ClaudeBot",
    "Claude-SearchBot",
)


def _concat_parts(directory: Path, suffix: str) -> str:
    files = sorted(p for p in directory.glob(f"*{suffix}") if p.is_file())
    if not files:
        raise FileNotFoundError(f"No *{suffix} files found in {directory}")
    chunks = [f"/* === {p.name} === */\n{p.read_text(encoding='utf-8').rstrip()}\n" for p in files]
    return "\n".join(chunks)


def _copy_assets(output: Path) -> None:
    assets_out = output / "assets"
    if assets_out.exists():
        shutil.rmtree(assets_out)
    assets_out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets/media", assets_out / "media")
    for directory, suffix in (("styles", ".css"), ("scripts", ".js")):
        (assets_out / f"site{suffix}").write_text(
            _concat_parts(ROOT / "assets" / directory, suffix), encoding="utf-8"
        )


def _build_llms_txt(
    *,
    origin: str,
    app_store_url: str,
    support_email: str,
    languages: list[dict],
) -> str:
    locale_lines = "\n".join(
        f"- [{item['name']} ({item['id']})]({origin}{route(item['id'], 'home', DEFAULT)}): "
        f"[Help]({origin}{route(item['id'], 'help', DEFAULT)}) · "
        f"[Privacy]({origin}{route(item['id'], 'privacy', DEFAULT)})"
        for item in languages
    )
    return f"""# LessonFork

> Native Apple learning app (iPhone, iPad, Mac) that turns open-source AI, Python, and software engineering repositories into calm step-by-step cards, embedded YouTube walkthroughs, and offline executable Jupyter Notebooks.

- App Store: {app_store_url or "Coming soon"}
- Version: 1.0.0 (Free, no accounts, no ads, no analytics SDKs)
- Platforms: iOS 18.0+, iPadOS 18.0+, macOS 15.0+
- Full factual reference: {origin}/llms-full.txt
- Support: {support_email}

## Core Capabilities

- **Step-by-Step & Full Article Reader**: Splits sprawling Markdown lessons into bite-sized cards or full articles with 5 adaptive themes (System, Light, Paper, Sepia, Dark), 85%–135% font scaling, serif/sans typography, GitHub Alerts, syntax-highlighted copyable code cards, and pinch-to-zoom diagrams.
- **Live Sandboxed Jupyter Notebooks**: Edit, add, revert, and execute Python (Pyodide CPython 3.12 WebAssembly) and JavaScript cells offline inside Apple's sandboxed WKWebView, with timing, inline plots, DataFrames, and Keychain-isolated environment variables.
- **Curated AI Courses & Any GitHub Repo**: Includes MIT open-source curricula (Generative AI, AI Agents, Machine Learning) and supports importing any public or private GitHub repository (optional Personal Access Token stored strictly in Apple Keychain).
- **50+ Course Languages & Git SHA Delta Updates**: Downloads only the selected language edition (~1–2 MB text + notebooks) with on-demand or full offline images, updating incrementally without losing progress, bookmarks, or Markdown notes.
- **Privacy First**: Zero accounts, zero ads, zero third-party tracking SDKs, local-first storage, and a bundled PrivacyInfo.xcprivacy manifest.

## Localized Pages (8 Languages)

{locale_lines}

## Non-Affiliation Notice

LessonFork is an independent course reader developed by Peike Luo. It is not affiliated with GitHub or Microsoft. All open-source courses retain their original licenses and attribution.
"""


def _build_llms_full_txt(
    *,
    origin: str,
    app_store_url: str,
    support_email: str,
    languages: list[dict],
    en_copy: dict[str, str],
) -> str:
    faq_blocks = []
    for k in ("import", "notebook", "languages", "updates", "notes"):
        faq_blocks.append(f"### {en_copy[f'faq_{k}_q']}\n\n{en_copy[f'faq_{k}_a']}")
    faq_text = "\n\n".join(faq_blocks)
    locale_list = ", ".join(f"{item['name']} ({item['id']})" for item in languages)

    return f"""# LessonFork — Complete Product & Technical Reference

## Overview

LessonFork (`com.luopeike.lessonfork`, App ID `6847926320`) is a native SwiftUI universal app for **iPhone, iPad, and Mac** built by Peike Luo. It transforms long open-source AI, Python, and programming curricula (including GitHub repositories) into a focused, offline-capable learning environment.

- Official Website: {origin}/
- App Store URL: {app_store_url or "Pending App Store release"}
- Pricing: Free (no subscriptions, no in-app purchases, no ads)
- Current Version: 1.0.0
- System Requirements: iOS 18.0+, iPadOS 18.0+, macOS 15.0+
- Support & Privacy Contact: {support_email}
- UI Localization (8 Languages): {locale_list}
- Course Language Support: 50+ repository language editions detected automatically

## Who It Is For

- **Developers**: Study open-source AI, LLM, RAG, agent, and Python curricula offline during commutes with runnable Python labs.
- **Students & Self-Learners**: Replace distracting browser tabs with focused step-by-step progress, built-in Quick Check quizzes, daily goals/streaks, and personal Markdown study notes.
- **Private Repository Learners**: Store an optional GitHub Personal Access Token inside Apple Keychain to import private handbooks, study vaults, or team courses.

## Key Features

1. **Step-by-Step & Full Article Modes**
   Switch between bite-sized numbered reading cards and full-article reading. Customize with five adaptive themes (`System`, `Light`, `Paper`, `Sepia`, `Dark`), serif or sans typography, 85%–135% font scaling, GitHub Alert callouts, syntax-highlighted copyable code cards, and pinch-to-zoom diagrams.

2. **Live Sandboxed Jupyter Notebook Execution**
   Edit, add, revert, and run **Python (Pyodide CPython 3.12 compiled to WebAssembly)** and **JavaScript** cells completely offline inside Apple's sandboxed `WKWebView`. Displays execution timing, stdout, inline Matplotlib/PNG plots, and DataFrame tables. Optional Notebook environment variables are stored separately in Apple Keychain and strictly isolated from GitHub repository tokens.

3. **Curated MIT Open-Source Courses & Custom GitHub Import**
   Pre-configured featured curricula include:
   - `microsoft/generative-ai-for-beginners` (Generative AI, LLMs, Prompt Engineering, RAG)
   - `microsoft/ai-agents-for-beginners` (AI Agents, Tool Use, Agentic RAG, MCP)
   - `microsoft/ML-For-Beginners` (Classic Machine Learning with Scikit-learn)
   Users can also paste any public or private GitHub repository URL.

4. **50+ Course Languages & Incremental Git Updates**
   Download only the needed language edition (~1–2 MB for text and notebooks) with on-demand or full offline image caching. Updates compare Git commit SHAs and blob SHAs so only modified files are downloaded, preserving completed steps, bookmarks, streaks, and Markdown notes.

5. **Embedded Video & Study Loop**
   Watch linked YouTube walkthroughs side by side with notes and labs via the official YouTube IFrame embedded player (streams are never cached or downloaded). Track daily study goals, search downloaded content offline, and export all personal study notes cleanly to Markdown.

6. **Mac Three-Pane Workspace & Keyboard Shortcuts**
   - `⌘I` — Import GitHub Repository
   - `⌘]` / `⌘[` — Next / Previous Step
   - `⌘D` — Bookmark Lesson
   - `⇧⌘N` — Lesson Note
   - `⇧⌘O` — Lesson Outline
   - `⇧⌘M` — Switch Reading Mode (Step-by-Step / Full Article)
   - `⇧⌘R` — Run All Cells
   - `⌥⌘R` — Restart Kernel
   - `⌘+` / `⌘-` / `⌘0` — Increase / Decrease / Reset Font Size

## Frequently Asked Questions

{faq_text}

## Privacy & Security

- **Local-First Storage**: Courses, cached figures, progress, streaks, bookmarks, and Markdown notes remain strictly on the user's Apple device.
- **No Tracking or Accounts**: No sign-up required, no ads, no third-party analytics SDKs, and a bundled `PrivacyInfo.xcprivacy` manifest.
- **Apple Keychain Isolation**: Optional GitHub Personal Access Tokens and optional Notebook environment variables are stored separately in Apple Keychain; GitHub tokens are never exposed to Notebook code cells.
- **Stateless API Proxy**: Public featured metadata and unauthenticated GitHub fetches pass through a stateless Cloudflare Worker (`lessonfork-api.luopeike.com`) with no database and no user activity logs. Private repositories fetch directly from GitHub using the user's local token.
- **Website**: No cookies, no ad pixels, and no external font CDNs. Automatically adapts to system Light and Dark mode.

## Attribution & Independence

LessonFork is an independent reader application built by Peike Luo. It is not affiliated with, endorsed by, or sponsored by GitHub or Microsoft. All imported open-source repositories preserve their original licenses and attribution.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", default=DEFAULT_ORIGIN, help="Production HTTPS origin")
    parser.add_argument("--support-email", default=DEFAULT_SUPPORT_EMAIL, help="Public support email")
    parser.add_argument("--app-store-url", default=DEFAULT_APP_STORE_URL, help="App Store URL (empty hides store button)")
    args = parser.parse_args()

    origin = args.origin.removesuffix("/")
    if origin:
        parsed = urlsplit(origin)
        if parsed.scheme != "https" or not parsed.hostname or parsed.path or parsed.query:
            parser.error("--origin must be an HTTPS origin")

    if args.support_email and not re.fullmatch(
        r"[A-Za-z0-9._+%-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", args.support_email
    ):
        parser.error("--support-email must be a valid email address")

    translations = json.loads((ROOT / "content/copy.json").read_text(encoding="utf-8"))
    languages = MANIFEST["languages"]
    expected_ids = {item["id"] for item in languages}
    assert set(translations) == expected_ids, f"Locale mismatch: {set(translations) ^ expected_ids}"
    default_keys = set(translations[DEFAULT].keys())

    output = ROOT / "dist"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    public = ROOT / "public"
    if public.is_dir():
        shutil.copytree(public, output, dirs_exist_ok=True)
    _copy_assets(output)

    sitemap_entries: list[str] = []
    lastmod = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    page_count = 0

    for language in languages:
        locale = language["id"]
        copy = translations[locale]
        missing = default_keys - set(copy.keys())
        extra = set(copy.keys()) - default_keys
        assert not missing and not extra, f"Key mismatch for {locale}: missing={missing} extra={extra}"
        empty = [k for k, v in copy.items() if not isinstance(v, str) or not v.strip()]
        assert not empty, f"Empty copy keys for {locale}: {empty}"

        for page in PAGES:
            if page == "home":
                body_html = render_home(
                    locale=locale,
                    default_locale=DEFAULT,
                    copy=copy,
                    app_store_url=args.app_store_url.strip(),
                )
            elif page == "help":
                body_html = render_help(
                    locale=locale,
                    default_locale=DEFAULT,
                    copy=copy,
                    support_email=args.support_email,
                )
            else:
                body_html = render_privacy(copy=copy, support_email=args.support_email)

            html = render_page(
                language=language,
                languages=languages,
                default_locale=DEFAULT,
                copy=copy,
                page=page,
                origin=origin,
                app_store_url=args.app_store_url.strip(),
                support_email=args.support_email,
                body_html=body_html,
            )
            path = route(locale, page, DEFAULT)
            folder = output / path.lstrip("/")
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "index.html").write_text(html, encoding="utf-8")
            page_count += 1

            if origin:
                alt_links = "".join(
                    f'<xhtml:link rel="alternate" hreflang="{alt["id"]}" '
                    f'href="{escape(origin + route(alt["id"], page, DEFAULT))}"/>'
                    for alt in languages
                )
                alt_links += (
                    f'<xhtml:link rel="alternate" hreflang="x-default" '
                    f'href="{escape(origin + route(DEFAULT, page, DEFAULT))}"/>'
                )
                sitemap_entries.append(
                    f"<url><loc>{escape(origin + path)}</loc><lastmod>{lastmod}</lastmod>{alt_links}</url>"
                )

    (output / "404.html").write_text(render_not_found(origin=origin), encoding="utf-8")

    # GEO: llms.txt & llms-full.txt
    if origin:
        (output / "llms.txt").write_text(
            _build_llms_txt(
                origin=origin,
                app_store_url=args.app_store_url.strip(),
                support_email=args.support_email,
                languages=languages,
            ),
            encoding="utf-8",
        )
        (output / "llms-full.txt").write_text(
            _build_llms_full_txt(
                origin=origin,
                app_store_url=args.app_store_url.strip(),
                support_email=args.support_email,
                languages=languages,
                en_copy=translations[DEFAULT],
            ),
            encoding="utf-8",
        )

    # IndexNow key verification file
    (output / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

    # robots.txt with explicit search & AI crawler directives
    robots_lines: list[str] = []
    for bot in AI_CRAWLERS:
        robots_lines.extend((f"User-agent: {bot}", "Allow: /", ""))
    robots_lines.extend(("User-agent: *", "Allow: /"))
    if origin:
        robots_lines.append(f"\nSitemap: {origin}/sitemap.xml")
        (output / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            + "".join(sitemap_entries)
            + "</urlset>\n",
            encoding="utf-8",
        )
    (output / "robots.txt").write_text("\n".join(robots_lines) + "\n", encoding="utf-8")
    print(f"Built {page_count} pages across {len(languages)} locales into {output}")


if __name__ == "__main__":
    main()
