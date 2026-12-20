"""Help & Support page template with quick-jump pills, FAQ accordion, and contact card."""

from __future__ import annotations

from html import escape

from .icons import icon
from .layout import route


def render_help(
    *,
    locale: str,
    default_locale: str,
    copy: dict[str, str],
    support_email: str,
) -> str:
    t = lambda key: escape(copy[key])
    privacy_url = route(locale, "privacy", default_locale)

    faq_keys = [
        ("import", "key"),
        ("notebook", "code"),
        ("languages", "globe"),
        ("updates", "refresh"),
        ("notes", "note"),
    ]

    jump_pills = "".join(
        f'<a class="jump-pill" href="#q-{k}" data-faq-jump="q-{k}">{icon(ic, size=15)}<span>{t(f"faq_jump_{k}")}</span></a>'
        for k, ic in faq_keys
    )

    items = "".join(
        f"""<details class="faq-item" id="q-{k}"{' open' if idx == 0 else ''}>
          <summary>
            <span>{t(f"faq_{k}_q")}</span>
            <span class="faq-chevron" aria-hidden="true">{icon("chevron", size=18)}</span>
          </summary>
          <div class="faq-body"><p>{t(f"faq_{k}_a")}</p></div>
        </details>"""
        for idx, (k, _) in enumerate(faq_keys)
    )

    contact_html = (
        f'<div class="support-link"><a href="mailto:{escape(support_email)}">{icon("mail", size=16)}<span>{escape(support_email)}</span></a></div>'
        if support_email
        else ""
    )

    return f"""
<section class="inner-hero">
  <div class="frame">
    <p class="eyebrow">{t("help_eyebrow")}</p>
    <h1>{t("help_title")}</h1>
    <p class="lead">{t("help_intro")}</p>
    <nav class="jump-pills" aria-label="{t("help_title")}">{jump_pills}</nav>
  </div>
</section>

<section class="inner-body">
  <div class="frame help-layout">
    <div class="faq">{items}</div>
    <aside class="policy-card">
      <div class="policy-card-head">
        <span class="bento-icon">{icon("shield", size=20)}</span>
        <h2>{t("nav_privacy")}</h2>
      </div>
      <p>{t("privacy_intro")}</p>
      <a class="text-link" href="{privacy_url}">
        <span>{t("privacy_title")}</span>
        {icon("arrow_right", size=16)}
      </a>
      {contact_html}
    </aside>
  </div>
</section>
"""
