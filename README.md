# LessonFork Website

Official website, help & support center, and privacy policy for **LessonFork** — covering all 8 app locales (`en-US`, `fr`, `de`, `es-MX`, `zh-Hans`, `zh-Hant`, `ja`, `ko`).

## Features

- **Zero-dependency Python 3 build** (`build.py`) emitting 24 localized pages across 8 locales, `404.html`, `xhtml:link` `hreflang` `sitemap.xml`, AI-crawler-friendly `robots.txt`, `/llms.txt` & `/llms-full.txt`, IndexNow verification key file, `_redirects`, and `_headers` into `dist/`.
- **SEO & GEO metadata** with structured Schema.org JSON-LD (`SoftwareApplication`, `FAQPage`, `WebSite`, `BreadcrumbList`), Apple Smart App Banner (`app-id=6847926320`), and Open Graph cover (`og-cover.jpg`).
- **System-adaptive Light & Dark mode** (`prefers-color-scheme: light | dark` + `prefers-contrast: more`), including dual-theme `<picture>` product captures for iPhone, iPad, and Mac.
- **3-mode interactive sandbox**: Step-by-Step Reader vs Raw README, Pyodide temperature simulator, and featured GitHub repo / language pack explorer.
- **Zero cookies, zero trackers, zero external font CDNs**.

## Local Build & Preview

```sh
python3 build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

## Production

Deployed on Cloudflare Pages (`lesson-fork` project linked to `qq345386817/lesson-fork`, `main` branch):

- Custom domain: `https://lesson-fork.luopeike.com`
- Default Pages domain `https://lesson-fork.pages.dev` redirects (`301`) to `https://lesson-fork.luopeike.com` preserving path and query string.
- Build command: `python3 build.py`
- Build output directory: `dist`
- Support / Privacy email: `cameoshell09@gmail.com`
