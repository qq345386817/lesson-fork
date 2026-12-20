"""Privacy Policy page template with 4-pillar summary strip and numbered legal sections."""

from __future__ import annotations

from html import escape

from .icons import icon


def render_privacy(*, copy: dict[str, str], support_email: str) -> str:
    t = lambda key: escape(copy[key])

    pillars = "".join(
        f"""<div class="privacy-pillar">
          <span class="bento-icon">{icon(ic, size=18)}</span>
          <span>{t(f"privacy_p{idx}")}</span>
        </div>"""
        for idx, ic in (
            (1, "shield"),
            (2, "lock"),
            (3, "key"),
            (4, "check"),
        )
    )

    sections = []
    for idx, key in enumerate(("local", "keychain", "network", "video", "website", "contact"), start=1):
        body = t(f"priv_{key}_body")
        if key == "contact" and support_email:
            body += f' <a href="mailto:{escape(support_email)}">{escape(support_email)}</a>.'
        sections.append(
            f"""<section class="policy-section">
              <span class="step-num">0{idx}</span>
              <div>
                <h2>{t(f"priv_{key}_title")}</h2>
                <p>{body}</p>
              </div>
            </section>"""
        )

    return f"""
<section class="inner-hero">
  <div class="frame">
    <p class="eyebrow">{t("privacy_eyebrow")}</p>
    <h1>{t("privacy_title")}</h1>
    <p class="lead">{t("privacy_intro")}</p>
    <div class="privacy-pillars">{pillars}</div>
  </div>
</section>

<section class="inner-body">
  <div class="frame">
    <article class="policy">{''.join(sections)}</article>
  </div>
</section>
"""
