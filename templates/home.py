"""LessonFork Homepage Template — Interactive 3-Mode Sandbox + Dual-Theme Showcase."""

from __future__ import annotations

from html import escape
import json

from .icons import icon
from .layout import picture, route


def _json_script(payload: dict[str, object]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return raw.replace("</", "<\\/")


def render_home(
    *,
    locale: str,
    default_locale: str,
    copy: dict[str, str],
    app_store_url: str,
) -> str:
    t = lambda key: escape(copy[key])
    privacy_url = route(locale, "privacy", default_locale)
    help_url = route(locale, "help", default_locale)

    sandbox_payload = {
        "btnNext": copy["sb_btn_next"],
        "btnRestart": copy["sb_btn_restart"],
        "defaultPackLang": copy["sb_default_pack_lang"],
        "steps": [
            {
                "eyebrow": copy["sb_step1_eyebrow"],
                "title": copy["sb_step1_title"],
                "body": copy["sb_step1_body"],
                "callout": "",
            },
            {
                "eyebrow": copy["sb_step2_eyebrow"],
                "title": copy["sb_step2_title"],
                "body": copy["sb_step2_body"],
                "callout": copy["sb_step2_callout"],
            },
            {
                "eyebrow": copy["sb_step3_eyebrow"],
                "title": copy["sb_step3_title"],
                "body": copy["sb_step3_body"],
                "callout": "",
                "quiz": {
                    "prompt": copy["sb_quiz_prompt"],
                    "options": [
                        copy["sb_quiz_opt1"],
                        copy["sb_quiz_opt2"],
                        copy["sb_quiz_opt3"],
                    ],
                    "correct": 0,
                    "explanation": copy["sb_quiz_explain"],
                    "retry": copy["sb_quiz_retry"],
                },
            },
        ],
        "repos": [
            {
                "id": "genai",
                "title": "generative-ai-for-beginners",
                "lessons": copy["sb_repo1_lessons"],
                "notebooks": "18 .ipynb",
                "size": "1.6 MB",
                "sha": "commit 7f4d2c9",
            },
            {
                "id": "agents",
                "title": "ai-agents-for-beginners",
                "lessons": copy["sb_repo2_lessons"],
                "notebooks": "12 .ipynb",
                "size": "1.4 MB",
                "sha": "commit 3a91e0b",
            },
            {
                "id": "ml",
                "title": "ML-For-Beginners",
                "lessons": copy["sb_repo3_lessons"],
                "notebooks": "26 .ipynb",
                "size": "2.1 MB",
                "sha": "commit c81b44f",
            },
        ],
    }

    if app_store_url:
        hero_cta = (
            f'<a class="button primary" href="{escape(app_store_url)}" '
            f'target="_blank" rel="noopener noreferrer">{icon("arrow_right", size=17)}<span>{t("cta_store")}</span></a>'
        )
    else:
        hero_cta = (
            f'<a class="button primary" href="#try">{icon("play", size=16)}<span>{t("cta_try")}</span></a>'
        )

    pack_langs = ["EN", "简体中文", "繁體中文", "日本語", "한국어", "Français", "Deutsch", "Español"]
    default_lang_pill = copy["sb_default_pack_lang"]
    lang_pills_html = "".join(
        f'<button type="button" class="lang-pill{" is-active" if lp == default_lang_pill else ""}" '
        f'data-pack-lang="{escape(lp)}">{escape(lp)}</button>'
        for lp in pack_langs
    )

    bento_items = [
        ("layers", "feat_1_title", "feat_1_desc"),
        ("code", "feat_2_title", "feat_2_desc"),
        ("globe", "feat_3_title", "feat_3_desc"),
        ("refresh", "feat_4_title", "feat_4_desc"),
        ("video", "feat_5_title", "feat_5_desc"),
        ("note", "feat_6_title", "feat_6_desc"),
    ]
    bento_html = "".join(
        f"""<article class="bento-card reveal">
          <span class="bento-icon">{icon(ic, size=20)}</span>
          <h3>{t(tk)}</h3>
          <p>{t(dk)}</p>
        </article>"""
        for ic, tk, dk in bento_items
    )

    usecase_html = "".join(
        f"""<article class="usecase-card reveal">
          <span class="eyebrow">{t(f"uc_{idx}_tag")}</span>
          <h3>{t(f"uc_{idx}_title")}</h3>
          <p>{t(f"uc_{idx}_desc")}</p>
        </article>"""
        for idx in (1, 2, 3)
    )

    raw_markdown = (
        "# 04 — Prompt Engineering Fundamentals\n\n"
        "In this lesson you will explore how system prompts, few-shot examples,\n"
        "and sampling parameters change model outputs across 2,800+ words...\n\n"
        "## Prerequisites\n- Python 3.10+\n- Virtual environment & pip install ...\n"
        "## Setup Instructions\n1. Clone repository\n2. Scroll through 14 headings...\n"
        "## Exercise\n> [!TIP]\n> One concise example beats ten negative rules.\n"
    )

    return f"""
<section class="hero">
  <div class="frame hero-inner">
    <div class="hero-badge">
      <span class="hero-badge-dot" aria-hidden="true"></span>
      <span>{t("hero_badge")}</span>
    </div>
    <h1>{t("hero_h1_pre")} <span class="serif-accent">{t("hero_h1_accent")}</span> {t("hero_h1_post")}</h1>
    <p class="lead">{t("hero_lead")}</p>
    <div class="hero-ctas">
      {hero_cta}
      <a class="button secondary" href="#try">{t("cta_sandbox")}</a>
    </div>
    <div class="hero-meta">
      <span>{icon("check", size=15)}{t("meta_free")}</span>
      <span>{icon("check", size=15)}{t("meta_offline")}</span>
      <span>{icon("check", size=15)}{t("meta_platforms")}</span>
    </div>
  </div>
</section>

<section class="sandbox-section" id="try">
  <div class="frame">
    <div class="sandbox-stage reveal" data-sandbox>
      <div class="sandbox-topbar">
        <div class="window-dots" aria-hidden="true"><span></span><span></span><span></span></div>
        <div class="sandbox-tabs" role="tablist" aria-label="{t("sb_label")}">
          <button type="button" role="tab" id="sb-tab-reader" aria-selected="true" aria-controls="sb-panel-reader">
            {icon("book", size=15)}<span>{t("sb_tab_reader")}</span>
          </button>
          <button type="button" role="tab" id="sb-tab-nb" aria-selected="false" aria-controls="sb-panel-nb" tabindex="-1">
            {icon("code", size=15)}<span>{t("sb_tab_nb")}</span>
          </button>
          <button type="button" role="tab" id="sb-tab-repo" aria-selected="false" aria-controls="sb-panel-repo" tabindex="-1">
            {icon("globe", size=15)}<span>{t("sb_tab_repo")}</span>
          </button>
        </div>
        <span class="sandbox-pill">{t("sb_pill")}</span>
      </div>

      <div class="sandbox-body">
        <!-- Tab 1: Step-by-Step Reader -->
        <section id="sb-panel-reader" role="tabpanel" aria-labelledby="sb-tab-reader">
          <div class="sandbox-panel-head">
            <div class="sandbox-mode-switch" role="group" aria-label="{t("sb_tab_reader")}">
              <button type="button" class="seg-btn is-active" data-reader-mode="steps" aria-pressed="true">{t("sb_mode_steps")}</button>
              <button type="button" class="seg-btn" data-reader-mode="raw" aria-pressed="false">{t("sb_mode_raw")}</button>
            </div>
            <div class="step-progress">
              <div class="progress-track" aria-hidden="true"><div class="progress-fill" data-step-fill style="width:33%"></div></div>
              <span data-step-label>1 / 3</span>
            </div>
          </div>

          <div class="reader-card" data-reader-view>
            <div>
              <span class="reader-step-eyebrow" data-step-eyebrow>{t("sb_step1_eyebrow")}</span>
              <h3 data-step-title>{t("sb_step1_title")}</h3>
              <p data-step-body>{t("sb_step1_body")}</p>
              <div class="callout-box" data-step-callout hidden></div>
              <div data-step-quiz hidden></div>
            </div>
            <div class="reader-actions">
              <button type="button" class="button secondary button-sm" data-step-prev disabled>{t("sb_btn_prev")}</button>
              <button type="button" class="button primary button-sm" data-step-next>{t("sb_btn_next")}</button>
            </div>
          </div>

          <pre class="raw-wall" data-raw-view hidden>{escape(raw_markdown)}</pre>
        </section>

        <!-- Tab 2: Live Jupyter Notebook Sandbox -->
        <section id="sb-panel-nb" role="tabpanel" aria-labelledby="sb-tab-nb" hidden>
          <div class="nb-shell">
            <div class="nb-bar">
              <span class="nb-kernel"><span class="nb-dot" aria-hidden="true"></span>Python 3.12 · Pyodide WebAssembly</span>
              <div class="nb-controls">
                <label class="temp-control">
                  <span>temperature=<strong data-temp-val>0.2</strong></span>
                  <input type="range" min="0.2" max="1.6" step="0.1" value="0.2" data-temp-slider>
                </label>
                <button type="button" class="button primary button-sm" data-nb-run>{icon("play", size=13)}<span>{t("sb_nb_run")}</span></button>
              </div>
            </div>
            <div class="nb-editor"><span class="cmt"># {t("sb_nb_comment")}</span>
<span class="kw">import</span> math

logits = [<span class="num">2.6</span>, <span class="num">1.8</span>, <span class="num">1.1</span>, <span class="num">0.7</span>]
temp = <span class="num" data-code-temp>0.2</span>
probs = softmax(logits, temp)
<span class="kw">print</span>(<span class="str">f"top_token=JSON ({{probs[0]}}%)"</span>)</div>
            <div class="nb-output">
              <pre class="nb-stdout" data-nb-stdout></pre>
              <div class="nb-chart" data-nb-chart></div>
            </div>
          </div>
        </section>

        <!-- Tab 3: Featured Repos + 50+ Languages -->
        <section id="sb-panel-repo" role="tabpanel" aria-labelledby="sb-tab-repo" hidden>
          <div class="repo-picker">
            <button type="button" class="repo-chip is-active" data-repo-id="genai">
              <strong>Generative AI for Beginners</strong>
              <span>microsoft/generative-ai-for-beginners</span>
            </button>
            <button type="button" class="repo-chip" data-repo-id="agents">
              <strong>AI Agents for Beginners</strong>
              <span>microsoft/ai-agents-for-beginners</span>
            </button>
            <button type="button" class="repo-chip" data-repo-id="ml">
              <strong>Machine Learning for Beginners</strong>
              <span>microsoft/ML-For-Beginners</span>
            </button>
          </div>
          <div class="lang-row">{lang_pills_html}</div>
          <div class="repo-preview-summary">
            <strong data-pack-title>generative-ai-for-beginners · {escape(default_lang_pill)}</strong>
            <span class="repo-preview-stats" data-pack-stats>{t("sb_repo1_lessons")} · 18 .ipynb · 1.6 MB · commit 7f4d2c9</span>
          </div>
        </section>
      </div>
    </div>
  </div>
</section>

<script type="application/json" id="sandbox-data">{_json_script(sandbox_payload)}</script>

<section class="section-band tinted" id="platforms">
  <div class="frame">
    <div class="section-head reveal">
      <p class="eyebrow">{t("plat_eyebrow")}</p>
      <h2>{t("plat_title")}</h2>
      <p class="lead">{t("plat_lead")}</p>
    </div>

    <div class="platform-tabs-wrap">
      <div class="platform-tabs" role="tablist" aria-label="{t("plat_title")}">
        <button type="button" role="tab" id="plat-tab-iphone" aria-selected="true" aria-controls="plat-panel-iphone">
          {icon("mobile", size=16)}<span>iPhone</span>
        </button>
        <button type="button" role="tab" id="plat-tab-ipad" aria-selected="false" aria-controls="plat-panel-ipad" tabindex="-1">
          {icon("tablet", size=16)}<span>iPad</span>
        </button>
        <button type="button" role="tab" id="plat-tab-mac" aria-selected="false" aria-controls="plat-panel-mac" tabindex="-1">
          {icon("mac", size=16)}<span>Mac</span>
        </button>
      </div>
    </div>

    <div class="device-stage" id="plat-panel-iphone" role="tabpanel" aria-labelledby="plat-tab-iphone">
      <div class="device-frame iphone-frame">
        {picture("iphone-light", t("plat_alt_iphone"), 660, 1434, dark_base="iphone-dark", eager=True)}
      </div>
      <p class="device-caption">{t("plat_cap_iphone")}</p>
    </div>

    <div class="device-stage" id="plat-panel-ipad" role="tabpanel" aria-labelledby="plat-tab-ipad" hidden>
      <div class="device-frame ipad-frame">
        {picture("ipad-light", t("plat_alt_ipad"), 1100, 1466, dark_base="ipad-dark")}
      </div>
      <p class="device-caption">{t("plat_cap_ipad")}</p>
    </div>

    <div class="device-stage" id="plat-panel-mac" role="tabpanel" aria-labelledby="plat-tab-mac" hidden>
      <div class="device-frame mac-frame">
        {picture("mac-light", t("plat_alt_mac"), 1280, 860, dark_base="mac-dark")}
      </div>
      <p class="device-caption">{t("plat_cap_mac")}</p>
    </div>
  </div>
</section>

<section class="section-band" id="features">
  <div class="frame">
    <div class="section-head reveal">
      <p class="eyebrow">{t("feat_eyebrow")}</p>
      <h2>{t("feat_title")}</h2>
      <p class="lead">{t("feat_lead")}</p>
    </div>
    <div class="bento-grid">{bento_html}</div>
  </div>
</section>

<section class="section-band tinted">
  <div class="frame">
    <div class="section-head reveal">
      <p class="eyebrow">{t("uc_eyebrow")}</p>
      <h2>{t("uc_title")}</h2>
    </div>
    <div class="usecase-grid">{usecase_html}</div>
  </div>
</section>

<section class="section-band">
  <div class="frame">
    <div class="privacy-strip reveal">
      <div>
        <p class="eyebrow">{t("priv_strip_eyebrow")}</p>
        <h2>{t("priv_strip_title")}</h2>
        <p class="lead">{t("priv_strip_lead")}</p>
        <a class="text-link" href="{privacy_url}">
          <span>{t("priv_strip_cta")}</span>
          {icon("arrow_right", size=16)}
        </a>
      </div>
      <div class="privacy-points">
        <div class="privacy-point">{icon("shield", size=18)}<span>{t("privacy_p1")}</span></div>
        <div class="privacy-point">{icon("lock", size=18)}<span>{t("privacy_p2")}</span></div>
        <div class="privacy-point">{icon("key", size=18)}<span>{t("privacy_p3")}</span></div>
        <div class="privacy-point">{icon("check", size=18)}<span>{t("privacy_p4")}</span></div>
      </div>
    </div>
  </div>
</section>

<section class="section-band">
  <div class="frame">
    <div class="cta-card reveal">
      <div class="cta-icon">
        <img class="icon-theme-light" src="/assets/media/app-icon-light.png" width="72" height="72" alt="LessonFork">
        <img class="icon-theme-dark" src="/assets/media/app-icon-dark.png" width="72" height="72" alt="LessonFork">
      </div>
      <h2>{t("cta_final_title")}</h2>
      <p class="lead">{t("cta_final_lead")}</p>
      <div class="hero-ctas">
        {hero_cta}
        <a class="button secondary" href="{help_url}">{t("nav_help")}</a>
      </div>
      <p class="attribution-note">{t("cta_attribution")}</p>
    </div>
  </div>
</section>
"""
