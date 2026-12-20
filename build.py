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

    urls: list[str] = []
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
            urls.append(origin + path)

    (output / "404.html").write_text(render_not_found(origin=origin), encoding="utf-8")

    robots = "User-agent: *\nAllow: /\n"
    if origin:
        robots += f"Sitemap: {origin}/sitemap.xml\n"
        lastmod = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        entries = "".join(
            f"<url><loc>{escape(url)}</loc><lastmod>{lastmod}</lastmod></url>" for url in urls
        )
        (output / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{entries}</urlset>\n',
            encoding="utf-8",
        )
    (output / "robots.txt").write_text(robots, encoding="utf-8")
    print(f"Built {len(urls)} pages across {len(languages)} locales into {output}")


if __name__ == "__main__":
    main()
