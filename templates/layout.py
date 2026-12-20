"""Shared HTML shell, floating pill chrome, dual-theme <picture>, JSON-LD, and 404 page."""

from __future__ import annotations

from html import escape
import json
from typing import Any

from .icons import icon

OG_LOCALE_MAP = {
    "en-US": "en_US",
    "fr": "fr_FR",
    "de": "de_DE",
    "es-MX": "es_MX",
    "zh-Hans": "zh_CN",
    "zh-Hant": "zh_TW",
    "ja": "ja_JP",
    "ko": "ko_KR",
}


def route(locale: str, page: str, default: str = "en-US") -> str:
    parts = ([locale] if locale != default else []) + ([page] if page != "home" else [])
    return "/" + "/".join(parts) + ("/" if parts else "")


def _json_ld_script(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{raw}</script>'


def _build_json_ld(
    *,
    locale: str,
    languages: list[dict[str, Any]],
    default_locale: str,
    copy: dict[str, str],
    page: str,
    origin: str,
    app_store_url: str,
    support_email: str,
) -> str:
    if not origin:
        return ""

    here_url = f"{origin}{route(locale, page, default_locale)}"
    home_url = f"{origin}{route(locale, 'home', default_locale)}"

    if page == "home":
        app_name = copy["title"].split("—")[0].split("|")[0].strip()
        graph: list[dict[str, Any]] = [
            {
                "@type": "WebSite",
                "@id": f"{origin}/#website",
                "url": here_url,
                "name": "LessonFork",
                "inLanguage": locale,
            },
            {
                "@type": "Person",
                "@id": f"{origin}/#author",
                "name": "Peike Luo",
                "url": f"{origin}/",
                "email": support_email,
            },
            {
                "@type": "SoftwareApplication",
                "@id": f"{origin}/#app",
                "name": app_name,
                "alternateName": "LessonFork",
                "applicationCategory": "EducationalApplication",
                "applicationSubCategory": "DeveloperApplication",
                "operatingSystem": "iOS 18.0+, iPadOS 18.0+, macOS 15.0+",
                "softwareVersion": "1.0.0",
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                },
                "downloadUrl": app_store_url,
                "installUrl": app_store_url,
                "url": here_url,
                "image": f"{origin}/assets/media/app-icon-512.png",
                "screenshot": [
                    f"{origin}/assets/media/iphone-light.jpg",
                    f"{origin}/assets/media/ipad-light.jpg",
                    f"{origin}/assets/media/mac-light.jpg",
                ],
                "description": copy["meta_desc"],
                "featureList": [copy[f"feat_{i}_title"] for i in range(1, 7)],
                "inLanguage": [item["id"] for item in languages],
                "author": {"@id": f"{origin}/#author"},
            },
        ]
        return _json_ld_script({"@context": "https://schema.org", "@graph": graph})

    if page == "help":
        faq_keys = ("import", "notebook", "languages", "updates", "notes")
        main_entity = [
            {
                "@type": "Question",
                "name": copy[f"faq_{k}_q"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": copy[f"faq_{k}_a"],
                },
            }
            for k in faq_keys
        ]
        graph = [
            {
                "@type": "FAQPage",
                "@id": f"{here_url}#faq",
                "url": here_url,
                "inLanguage": locale,
                "name": copy["help_title"],
                "description": copy["help_intro"],
                "mainEntity": main_entity,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": copy["nav_home"], "item": home_url},
                    {"@type": "ListItem", "position": 2, "name": copy["nav_help"], "item": here_url},
                ],
            },
        ]
        return _json_ld_script({"@context": "https://schema.org", "@graph": graph})

    graph = [
        {
            "@type": "WebPage",
            "@id": f"{here_url}#webpage",
            "url": here_url,
            "inLanguage": locale,
            "name": copy["privacy_title"],
            "description": copy["privacy_intro"],
            "isPartOf": {"@id": f"{origin}/#website"},
        },
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": copy["nav_home"], "item": home_url},
                {"@type": "ListItem", "position": 2, "name": copy["nav_privacy"], "item": here_url},
            ],
        },
    ]
    return _json_ld_script({"@context": "https://schema.org", "@graph": graph})


def picture(
    light_base: str,
    alt: str,
    width: int,
    height: int,
    *,
    dark_base: str | None = None,
    eager: bool = False,
    img_class: str = "",
) -> str:
    """Responsive dual-theme WebP/JPEG <picture> that follows prefers-color-scheme live."""
    sources: list[str] = []
    if dark_base:
        sources.append(
            f'<source srcset="/assets/media/{dark_base}.webp" '
            f'media="(prefers-color-scheme: dark)" type="image/webp">'
        )
        sources.append(
            f'<source srcset="/assets/media/{light_base}.webp" '
            f'media="(prefers-color-scheme: light)" type="image/webp">'
        )
        sources.append(
            f'<source srcset="/assets/media/{dark_base}.jpg" '
            f'media="(prefers-color-scheme: dark)">'
        )
    else:
        sources.append(f'<source srcset="/assets/media/{light_base}.webp" type="image/webp">')
    loading = "eager" if eager else "lazy"
    cls_attr = f' class="{img_class}"' if img_class else ""
    img = (
        f'<img{cls_attr} src="/assets/media/{light_base}.jpg" '
        f'width="{width}" height="{height}" '
        f'alt="{escape(alt)}" loading="{loading}" decoding="async">'
    )
    return f"<picture>{''.join(sources)}{img}</picture>"


def brand_icon_markup() -> str:
    return (
        '<span class="brand-icon">'
        '<img class="icon-theme-light" src="/assets/media/app-icon-light.png" width="30" height="30" alt="" aria-hidden="true">'
        '<img class="icon-theme-dark" src="/assets/media/app-icon-dark.png" width="30" height="30" alt="" aria-hidden="true">'
        "</span>"
    )


def render_page(
    *,
    language: dict[str, Any],
    languages: list[dict[str, Any]],
    default_locale: str,
    copy: dict[str, str],
    page: str,
    origin: str,
    app_store_url: str,
    support_email: str,
    body_html: str,
) -> str:
    locale = language["id"]
    direction = language["direction"]
    t = lambda key: escape(copy[key])

    title_keys = {"home": "title", "help": "help_title", "privacy": "privacy_title"}
    desc_keys = {"home": "meta_desc", "help": "help_intro", "privacy": "privacy_intro"}
    page_title = t(title_keys[page])
    page_desc = t(desc_keys[page])

    home_url = route(locale, "home", default_locale)
    help_url = route(locale, "help", default_locale)
    privacy_url = route(locale, "privacy", default_locale)
    here = route(locale, page, default_locale)
    current = ' aria-current="page"'

    if page == "home":
        nav_items = [
            ("#try", t("nav_try"), "", "try"),
            ("#platforms", t("nav_platforms"), "", "platforms"),
            ("#features", t("nav_features"), "", "features"),
            (help_url, t("nav_help"), "", ""),
            (privacy_url, t("nav_privacy"), "", ""),
        ]
    else:
        nav_items = [
            (home_url, t("nav_home"), "", ""),
            (f"{home_url}#try", t("nav_try"), "", ""),
            (help_url, t("nav_help"), current if page == "help" else "", ""),
            (privacy_url, t("nav_privacy"), current if page == "privacy" else "", ""),
        ]

    nav_links = "".join(
        f'<a href="{href}"{curr}'
        f'{f" data-nav-section={chr(34)}{sec}{chr(34)}" if sec else ""}>{label}</a>'
        for href, label, curr, sec in nav_items
    )
    drawer_links = "".join(
        f'<a href="{href}"{curr}>{label}</a>' for href, label, curr, _ in nav_items
    )

    lang_options = "".join(
        f'<li><a href="{route(item["id"], page, default_locale)}" '
        f'lang="{item["id"]}" hreflang="{item["id"]}"'
        f'{current if item["id"] == locale else ""}>{escape(item["name"])}</a></li>'
        for item in languages
    )

    footer_langs = "".join(
        f'<a href="{route(item["id"], page, default_locale)}" '
        f'lang="{item["id"]}" hreflang="{item["id"]}"'
        f'{current if item["id"] == locale else ""}>{escape(item["name"])}</a>'
        for item in languages
    )

    footer_nav = "".join(
        f'<a href="{route(locale, key, default_locale)}"{current if page == key else ""}>{t(lbl)}</a>'
        for key, lbl in (("home", "nav_home"), ("help", "nav_help"), ("privacy", "nav_privacy"))
    )

    if app_store_url:
        cta_btn = (
            f'<a class="button primary button-sm" href="{escape(app_store_url)}" '
            f'target="_blank" rel="noopener noreferrer">{t("cta_store_short")}</a>'
        )
    else:
        try_href = "#try" if page == "home" else f"{home_url}#try"
        cta_btn = f'<a class="button primary button-sm" href="{try_href}">{t("cta_try_short")}</a>'

    head_meta: list[str] = []
    if app_store_url:
        head_meta.append('<meta name="apple-itunes-app" content="app-id=6847926320">')

    og_locale = OG_LOCALE_MAP.get(locale, locale.replace("-", "_"))
    head_meta.append(f'<meta property="og:locale" content="{og_locale}">')
    for item in languages:
        if item["id"] != locale:
            alt_og = OG_LOCALE_MAP.get(item["id"], item["id"].replace("-", "_"))
            head_meta.append(f'<meta property="og:locale:alternate" content="{alt_og}">')

    if origin:
        alternates = "".join(
            f'<link rel="alternate" hreflang="{item["id"]}" href="{origin}{route(item["id"], page, default_locale)}">'
            for item in languages
        )
        alternates += (
            f'<link rel="alternate" hreflang="x-default" '
            f'href="{origin}{route(default_locale, page, default_locale)}">'
        )
        head_meta.append(f'<link rel="canonical" href="{origin}{here}">')
        head_meta.append(alternates)
        head_meta.append(
            f'<link rel="alternate" type="text/markdown" href="{origin}/llms.txt" title="LessonFork LLM Context">'
        )
        head_meta.append(f'<meta property="og:url" content="{origin}{here}">')
        head_meta.append(f'<meta property="og:image" content="{origin}/assets/media/og-cover.jpg">')
        head_meta.append('<meta property="og:image:width" content="1200">')
        head_meta.append('<meta property="og:image:height" content="630">')
        head_meta.append(f'<meta property="og:image:alt" content="{page_title}">')
        head_meta.append(f'<meta name="twitter:image" content="{origin}/assets/media/og-cover.jpg">')
        head_meta.append(f'<meta name="twitter:image:alt" content="{page_title}">')

    json_ld_block = _build_json_ld(
        locale=locale,
        languages=languages,
        default_locale=default_locale,
        copy=copy,
        page=page,
        origin=origin,
        app_store_url=app_store_url,
        support_email=support_email,
    )
    if json_ld_block:
        head_meta.append(json_ld_block)

    meta_block = "\n  ".join(head_meta)
    email_link = (
        f'<a href="mailto:{escape(support_email)}">{escape(support_email)}</a>'
        if support_email
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="{locale}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#FAF7F2" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#111216" media="(prefers-color-scheme: dark)">
  <title>{page_title}</title>
  <meta name="description" content="{page_desc}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="LessonFork">
  <meta property="og:title" content="{page_title}">
  <meta property="og:description" content="{page_desc}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{page_title}">
  <meta name="twitter:description" content="{page_desc}">
  <link rel="icon" type="image/png" href="/favicon.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  {meta_block}
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <a class="skip-link" href="#main">{t("skip_content")}</a>

  <header class="site-header">
    <div class="header-pill">
      <a class="brand" href="{home_url}">
        {brand_icon_markup()}
        <span>LessonFork</span>
      </a>
      <nav class="site-nav" aria-label="Primary">{nav_links}</nav>
      <div class="header-actions">
        <div class="lang-picker">
          <button type="button" class="lang-toggle" data-lang-toggle aria-expanded="false" aria-controls="lang-menu" aria-label="{t("lang_label")}">
            {icon("globe", size=15)}
            <span>{escape(language["short"])}</span>
            {icon("chevron", size=13)}
          </button>
          <ul class="lang-menu" id="lang-menu" data-lang-menu hidden>{lang_options}</ul>
        </div>
        {cta_btn}
        <button type="button" class="menu-toggle" data-menu-toggle aria-expanded="false" aria-controls="mobile-drawer" aria-label="Menu">
          {icon("menu", size=18)}
        </button>
      </div>
    </div>
    <nav class="mobile-drawer" id="mobile-drawer" data-mobile-drawer hidden aria-label="Mobile">{drawer_links}</nav>
  </header>

  <main id="main">
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="frame">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand" href="{home_url}">
            {brand_icon_markup()}
            <span>LessonFork</span>
          </a>
          <p>{t("footer_tagline")}</p>
        </div>
        <div class="footer-col">
          <h3>{t("footer_pages")}</h3>
          <div class="footer-links">{footer_nav}</div>
        </div>
        <div class="footer-col">
          <h3>{t("lang_label")}</h3>
          <div class="footer-langs">{footer_langs}</div>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 Peike Luo · {t("footer_independent")}</span>
        <span>{t("footer_contact")}: {email_link}</span>
      </div>
    </div>
  </footer>

  <script src="/assets/site.js" defer></script>
</body>
</html>
"""


def render_not_found(*, origin: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en-US">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <meta name="color-scheme" content="light dark">
  <title>Page Not Found — LessonFork</title>
  <link rel="icon" type="image/png" href="/favicon.png">
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <main class="not-found-wrap">
    <p class="eyebrow">404</p>
    <h1>Page not found</h1>
    <p class="lead">That LessonFork page could not be found. Return to the homepage to explore open-source courses natively on Apple devices.</p>
    <a class="button primary" href="{origin or '/'}">Back to LessonFork</a>
  </main>
</body>
</html>
"""
