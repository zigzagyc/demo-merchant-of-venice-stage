#!/usr/bin/env python3
"""Injects projector-grade layout & typography polish into index.html."""
from pathlib import Path

POLISH_CSS = """
<style id="venice-projector-polish">
  /* 1. Zero overlap: keep stage-header & time-pill strictly below #hudBar / #btnShowConsole */
  /* Safe-zone spacing is handled dynamically by stage_template.html (--hdr-top / --stage-top-safe) */

  /* 2. Far-distance projector legibility */
  .act-pill {
    font-size: clamp(18px, 1.8vw, 26px) !important;
    padding: 8px 24px !important;
  }
  .act-title {
    font-size: clamp(24px, 2.7vw, 42px) !important;
  }
  .time-pill {
    font-size: clamp(16px, 1.5vw, 24px) !important;
    padding: 8px 20px !important;
  }
  .quote-card {
    width: min(1160px, 92vw) !important;
    padding: 26px 40px !important;
  }
  .quote-text,
  body.has-bottom-dock .quote-text {
    font-size: clamp(21px, 2.3vw, 34px) !important;
    line-height: 1.52 !important;
    text-align: left !important;
  }
  .quote-ref,
  body.has-bottom-dock .quote-ref {
    font-size: clamp(16px, 1.45vw, 22px) !important;
    margin-top: 12px !important;
  }
  .tp-line {
    font-size: clamp(22px, 2.45vw, 36px) !important;
    line-height: 1.48 !important;
  }
  .live-sub-text {
    font-size: clamp(24px, 2.7vw, 40px) !important;
    line-height: 1.38 !important;
  }
  #liveSubtitleBar.is-long .live-sub-text {
    font-size: clamp(21px, 2.3vw, 34px) !important;
  }
  .cast-card-role {
    font-size: clamp(20px, 2.0vw, 28px) !important;
  }
  .cast-card-tag {
    font-size: clamp(14px, 1.25vw, 18px) !important;
  }
  .bottom-summary-bar {
    font-size: clamp(18px, 1.7vw, 25px) !important;
    padding: 14px 28px !important;
  }

  /* 3. Clean mobile spacing */
  @media (max-width: 680px) {
    .quote-text,
    body.has-bottom-dock .quote-text {
      font-size: 18px !important;
    }
    .tp-line {
      font-size: 20px !important;
    }
  }
</style>
"""

def main():
    p = Path(__file__).resolve().parent / "index.html"
    html = p.read_text(encoding="utf-8")
    if 'id="venice-projector-polish"' in html:
        import re
        html = re.sub(r'<style id="venice-projector-polish">.*?</style>', POLISH_CSS.strip(), html, flags=re.S)
    else:
        html = html.replace("</head>", POLISH_CSS + "</head>", 1)
    p.write_text(html, encoding="utf-8")
    print("Injected venice-projector-polish into", p)

if __name__ == "__main__":
    main()
