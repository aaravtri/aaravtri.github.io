#!/usr/bin/env python3
"""
Static portfolio generator for aaravtri.
Reads site_data.json and compiles a single-file, motion-rich index.html.
Zero third-party dependencies required.
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "site_data.json"
OUTPUT_HTML = ROOT / "index.html"
NOJEKYLL_FILE = ROOT / ".nojekyll"


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def safe_json_embed(obj: object) -> str:
    """Safely serialize JSON for embedding inside a <script> tag."""
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def render_icon(name: str) -> str:
    icons = {
        "rocket": """
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/>
                <path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>
                <path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/>
                <path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/>
            </svg>
        """,
        "spark": """
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
            </svg>
        """,
        "code": """
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <polyline points="16 18 22 12 16 6"/>
                <polyline points="8 6 2 12 8 18"/>
            </svg>
        """,
        "star": """
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M12 2l2.9 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l7.1-1.01L12 2z"/>
            </svg>
        """,
    }
    return icons.get(name, icons["spark"]).strip()


def build_stickers(stickers: list[dict]) -> str:
    parts = []
    for idx, s in enumerate(stickers):
        bg = esc(s.get("bg", "#1B4DFF"))
        fg = esc(s.get("text_color", "#FAF6EE"))
        rot = esc(s.get("rotate", "0deg"))
        text = esc(s.get("text", ""))
        parts.append(
            f'<span class="sticker-pill" style="--bg:{bg};--fg:{fg};--rot:{rot};--delay:{idx * 0.12:.2f}s">{text}</span>'
        )
    return "\n".join(parts)


def build_marquee(items: list[str]) -> str:
    if not items:
        return ""
    single_track = "".join(
        f'<span class="marquee-item">{esc(item)}</span><span class="marquee-dot" aria-hidden="true">✦</span>'
        for item in items
    )
    # Repeat 3x for seamless infinite horizontal scrolling
    return f'<div class="marquee-track">{single_track * 3}</div>'


def build_love_grid(tiles: list[dict]) -> str:
    cards = []
    for idx, tile in enumerate(tiles):
        bg = esc(tile.get("bg", "#1B4DFF"))
        fg = esc(tile.get("text_color", "#FAF6EE"))
        rot = esc(tile.get("rotate", "0deg"))
        icon_svg = render_icon(tile.get("icon", "spark"))
        cards.append(f"""
        <article class="love-card reveal" style="--card-bg:{bg};--card-fg:{fg};--card-rot:{rot};--stagger:{idx * 80}ms">
          <div class="love-card-top">
            <span class="love-icon">{icon_svg}</span>
            <span class="love-sub">{esc(tile.get("subtitle", ""))}</span>
          </div>
          <h3>{esc(tile.get("title", ""))}</h3>
          <p>{esc(tile.get("description", ""))}</p>
        </article>
        """)
    return "\n".join(cards)


def build_filter_buttons(projects: list[dict]) -> str:
    categories = []
    for p in projects:
        cat = p.get("category", "General")
        if cat not in categories:
            categories.append(cat)

    buttons = ['<button class="filter-btn active" type="button" data-filter="all">All Dossiers</button>']
    for cat in categories:
        buttons.append(
            f'<button class="filter-btn" type="button" data-filter="{esc(cat)}">{esc(cat)}</button>'
        )
    return "\n".join(buttons)


def build_project_cards(projects: list[dict]) -> str:
    cards = []
    for idx, p in enumerate(projects):
        pid = esc(p.get("id", f"proj-{idx}"))
        cat = esc(p.get("category", "General"))
        accent = esc(p.get("color", "#1B4DFF"))
        tags_html = "".join(
            f'<span class="tag-chip">{esc(t)}</span>' for t in p.get("tags", [])
        )

        quick_links = []
        if p.get("pdf_url"):
            quick_links.append(
                f'<a class="mini-link pdf-link" href="{esc(p["pdf_url"])}" target="_blank" rel="noopener">PDF ↗</a>'
            )
        if p.get("live_url"):
            quick_links.append(
                f'<a class="mini-link" href="{esc(p["live_url"])}" target="_blank" rel="noopener">Live ↗</a>'
            )
        if p.get("repo_url"):
            quick_links.append(
                f'<a class="mini-link" href="{esc(p["repo_url"])}" target="_blank" rel="noopener">Code ↗</a>'
            )

        cards.append(f"""
        <article class="project-card reveal" data-category="{cat}" data-project-id="{pid}" style="--accent:{accent};--stagger:{idx * 75}ms" tabindex="0" role="button" aria-label="Open dossier for {esc(p.get('title', ''))}">
          <div class="project-accent-bar"></div>
          <div class="project-meta">
            <span class="dossier-code">{esc(p.get("dossier_code", "DOC"))}</span>
            <span class="status-pill">{esc(p.get("status", "Concept"))}</span>
          </div>
          <h3 class="project-title">{esc(p.get("title", ""))}</h3>
          <p class="project-summary">{esc(p.get("summary", ""))}</p>
          <div class="tag-row">{tags_html}</div>
          <div class="project-footer">
            <span class="open-dossier-cta">Inspect Dossier →</span>
            <div class="quick-links">{"".join(quick_links)}</div>
          </div>
        </article>
        """)
    return "\n".join(cards)


def build_footer_links(links: list[dict]) -> str:
    return "\n".join(
        f'<a class="footer-pill" href="{esc(item.get("url", "#"))}" target="_blank" rel="noopener">{esc(item.get("label", "Link"))} ↗</a>'
        for item in links
    )


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__SITE_TITLE__</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --cream: #FAF6EE;
      --cream-deep: #F1E9D9;
      --ink: #141414;
      --ink-soft: #4A4843;
      --cobalt: #1B4DFF;
      --cobalt-dark: #1236BA;
      --gold: #F7C948;
      --coral: #FF6B4A;
      --mint: #2CC894;
      --card-bg: #FFFDF8;
      --border: 2px solid #141414;
      --shadow: 5px 5px 0px #141414;
      --shadow-sm: 3px 3px 0px #141414;
      --radius: 20px;
      --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }

    body {
      background-color: var(--cream);
      background-image: radial-gradient(rgba(20, 20, 20, 0.08) 1px, transparent 1px);
      background-size: 24px 24px;
      color: var(--ink);
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, sans-serif;
      line-height: 1.55;
      overflow-x: hidden;
    }

    .container {
      width: min(1140px, 92vw);
      margin: 0 auto;
    }

    /* ---------- NAVBAR ---------- */
    .topbar {
      position: sticky;
      top: 14px;
      z-index: 40;
      width: min(1140px, 92vw);
      margin: 16px auto 0;
      background: rgba(255, 253, 248, 0.92);
      backdrop-filter: blur(10px);
      border: var(--border);
      border-radius: 999px;
      box-shadow: var(--shadow-sm);
      padding: 10px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .brand {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      text-decoration: none;
      color: var(--ink);
      font-weight: 800;
      letter-spacing: -0.02em;
      font-size: 1rem;
    }

    .brand-dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: var(--cobalt);
      border: 2px solid var(--ink);
      display: inline-block;
      animation: pulseDot 2.2s ease-in-out infinite;
    }

    @keyframes pulseDot {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.22); background: var(--coral); }
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .nav-links a {
      text-decoration: none;
      color: var(--ink);
      font-weight: 700;
      font-size: 0.9rem;
      padding: 7px 14px;
      border-radius: 999px;
      transition: background 0.2s ease, transform 0.2s var(--ease-spring);
    }

    .nav-links a:hover {
      background: var(--cream-deep);
      transform: translateY(-2px);
    }

    .nav-cta {
      background: var(--cobalt) !important;
      color: var(--cream) !important;
      border: 2px solid var(--ink);
    }

    .nav-cta:hover {
      background: var(--cobalt-dark) !important;
    }

    /* ---------- HERO ---------- */
    .hero {
      position: relative;
      padding: 76px 0 56px;
    }

    .doodle {
      position: absolute;
      pointer-events: none;
      user-select: none;
      z-index: 1;
      transition: transform 0.25s ease-out;
    }

    .doodle-star {
      top: 34px;
      right: 4%;
      width: 78px;
      animation: floatY 5.5s ease-in-out infinite;
    }

    .doodle-orbit {
      bottom: 24px;
      right: 14%;
      width: 110px;
      animation: floatY 6.8s ease-in-out infinite reverse;
    }

    @keyframes floatY {
      0%, 100% { transform: translateY(0px) rotate(-4deg); }
      50% { transform: translateY(-12px) rotate(5deg); }
    }

    .hero-eyebrow-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      margin-bottom: 22px;
    }

    .mono-pill {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      background: var(--card-bg);
      border: var(--border);
      padding: 6px 12px;
      border-radius: 999px;
      box-shadow: 2px 2px 0 var(--ink);
    }

    .status-live {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 0.84rem;
      font-weight: 700;
      color: var(--ink-soft);
    }

    .status-live::before {
      content: "";
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--mint);
      border: 1.5px solid var(--ink);
    }

    .hero h1 {
      position: relative;
      z-index: 2;
      font-size: clamp(2.65rem, 6.4vw, 5.2rem);
      font-weight: 800;
      line-height: 1.03;
      letter-spacing: -0.035em;
      max-width: 16ch;
      margin-bottom: 24px;
      animation: heroRise 0.8s var(--ease-spring) both;
    }

    .serif-accent {
      font-family: "Instrument Serif", Georgia, serif;
      font-style: italic;
      font-weight: 400;
      color: var(--cobalt);
      letter-spacing: -0.01em;
      position: relative;
      display: inline-block;
    }

    .serif-accent::after {
      content: "";
      position: absolute;
      left: 0;
      right: 0;
      bottom: 4px;
      height: 10px;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 16' preserveAspectRatio='none'%3E%3Cpath d='M3 11 Q 50 2, 100 10 T 197 8' fill='none' stroke='%23F7C948' stroke-width='5' stroke-linecap='round'/%3E%3C/svg%3E") no-repeat center / 100% 100%;
      z-index: -1;
    }

    .hero-sub {
      position: relative;
      z-index: 2;
      font-size: clamp(1.02rem, 1.8vw, 1.24rem);
      color: var(--ink-soft);
      max-width: 58ch;
      margin-bottom: 28px;
      animation: heroRise 0.9s var(--ease-spring) 0.08s both;
    }

    .sticker-row {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 34px;
    }

    .sticker-pill {
      display: inline-block;
      background: var(--bg);
      color: var(--fg);
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      font-size: 0.78rem;
      letter-spacing: 0.05em;
      padding: 8px 14px;
      border: var(--border);
      border-radius: 12px;
      box-shadow: var(--shadow-sm);
      transform: rotate(var(--rot));
      transition: transform 0.25s var(--ease-spring), box-shadow 0.25s ease;
      animation: popIn 0.6s var(--ease-spring) var(--delay) both;
      cursor: default;
    }

    .sticker-pill:hover {
      transform: rotate(0deg) translateY(-5px) scale(1.05);
      box-shadow: 6px 6px 0 var(--ink);
    }

    .hero-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      animation: heroRise 0.95s var(--ease-spring) 0.16s both;
    }

    .btn-primary, .btn-secondary {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      text-decoration: none;
      font-weight: 800;
      font-size: 0.98rem;
      padding: 13px 22px;
      border-radius: 14px;
      border: var(--border);
      box-shadow: var(--shadow-sm);
      transition: transform 0.22s var(--ease-spring), box-shadow 0.22s ease;
    }

    .btn-primary {
      background: var(--cobalt);
      color: var(--cream);
    }

    .btn-secondary {
      background: var(--card-bg);
      color: var(--ink);
    }

    .btn-primary:hover, .btn-secondary:hover {
      transform: translate(-2px, -3px);
      box-shadow: 6px 6px 0 var(--ink);
    }

    @keyframes heroRise {
      from { opacity: 0; transform: translateY(22px); }
      to { opacity: 1; transform: translateY(0); }
    }

    @keyframes popIn {
      from { opacity: 0; transform: scale(0.84) rotate(0deg); }
      to { opacity: 1; transform: scale(1) rotate(var(--rot)); }
    }

    /* ---------- MARQUEE ---------- */
    .marquee-wrap {
      margin: 18px 0 64px;
      background: var(--ink);
      color: var(--cream);
      border-top: var(--border);
      border-bottom: var(--border);
      padding: 13px 0;
      overflow: hidden;
      transform: rotate(-0.8deg) scale(1.02);
    }

    .marquee-track {
      display: flex;
      align-items: center;
      width: max-content;
      gap: 24px;
      animation: marqueeScroll 24s linear infinite;
    }

    .marquee-wrap:hover .marquee-track {
      animation-play-state: paused;
    }

    .marquee-item {
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      font-size: 0.88rem;
      letter-spacing: 0.08em;
      white-space: nowrap;
    }

    .marquee-dot {
      color: var(--gold);
      font-size: 1rem;
    }

    @keyframes marqueeScroll {
      from { transform: translateX(0); }
      to { transform: translateX(-33.333%); }
    }

    /* ---------- SECTION HEADINGS ---------- */
    .section {
      padding: 36px 0 64px;
    }

    .section-head {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 18px;
      margin-bottom: 30px;
    }

    .section-kicker {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--cobalt);
      letter-spacing: 0.08em;
      text-transform: uppercase;
      margin-bottom: 6px;
    }

    .section-title {
      font-size: clamp(2rem, 4vw, 3.1rem);
      font-weight: 800;
      letter-spacing: -0.03em;
      line-height: 1.08;
    }

    .section-title em {
      font-family: "Instrument Serif", Georgia, serif;
      font-weight: 400;
      font-style: italic;
      color: var(--cobalt);
    }

    /* ---------- WHAT I LOVE GRID ---------- */
    .love-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 20px;
    }

    .love-card {
      background: var(--card-bg);
      background-color: var(--card-bg);
      background: var(--card-bg);
      border: var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 24px;
      background: var(--card-bg);
      background-color: var(--card-bg);
      /* Apply color-block background */
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    .love-card {
      background: var(--card-bg);
      background-color: var(--card-bg);
      /* Intentional override to tile color */
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    .love-grid .love-card {
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    .love-grid > .love-card {
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    article.love-card {
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    /* Clean color-blocked style */
    .love-grid article.love-card {
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }

    .love-grid article.love-card.reveal {
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
      background: var(--card-bg);
    }
  </style>
  <style>
    /* Color-block overrides for What I Love cards */
    .love-card {
      background: var(--card-bg) !important;
      color: var(--card-fg);
      transform: rotate(var(--card-rot));
      transition: transform 0.3s var(--ease-spring), box-shadow 0.3s ease;
    }

    .love-card[style*="--card-bg"] {
      background: var(--card-bg) !important;
    }

    .love-card:hover {
      transform: rotate(0deg) translateY(-8px) scale(1.02);
      box-shadow: 8px 8px 0 var(--ink);
    }

    .love-card-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 18px;
    }

    .love-icon {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.22);
      border: 2px solid currentColor;
      display: grid;
      place-items: center;
    }

    .love-icon svg {
      width: 22px;
      height: 22px;
    }

    .love-sub {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.74rem;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1.5px solid currentColor;
    }

    .love-card h3 {
      font-size: 1.32rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      margin-bottom: 8px;
    }

    .love-card p {
      font-size: 0.95rem;
      opacity: 0.94;
    }

    /* ---------- FILTERABLE PROJECT DOSSIERS ---------- */
    .filter-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }

    .filter-btn {
      font-family: "Plus Jakarta Sans", sans-serif;
      font-weight: 700;
      font-size: 0.88rem;
      padding: 9px 16px;
      border-radius: 999px;
      border: var(--border);
      background: var(--card-bg);
      color: var(--ink);
      cursor: pointer;
      box-shadow: 2px 2px 0 var(--ink);
      transition: transform 0.2s var(--ease-spring), background 0.2s ease, color 0.2s ease;
    }

    .filter-btn:hover {
      transform: translateY(-2px);
    }

    .filter-btn.active {
      background: var(--cobalt);
      color: var(--cream);
      box-shadow: 4px 4px 0 var(--ink);
    }

    .project-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 22px;
    }

    .project-card {
      position: relative;
      background: var(--card-bg);
      border: var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      cursor: pointer;
      overflow: hidden;
      transition: transform 0.28s var(--ease-spring), box-shadow 0.28s ease;
    }

    .project-card:hover,
    .project-card:focus-visible {
      transform: translate(-3px, -6px);
      box-shadow: 9px 9px 0 var(--ink);
      outline: none;
    }

    .project-card.hidden {
      display: none;
    }

    .project-accent-bar {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 8px;
      background: var(--accent);
      border-bottom: 2px solid var(--ink);
    }

    .project-meta {
      margin-top: 6px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .dossier-code {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--ink-soft);
    }

    .status-pill {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.72rem;
      font-weight: 700;
      background: var(--cream-deep);
      border: 1.5px solid var(--ink);
      padding: 3px 10px;
      border-radius: 999px;
    }

    .project-title {
      font-size: 1.42rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 1.2;
    }

    .project-summary {
      font-size: 0.96rem;
      color: var(--ink-soft);
      flex-grow: 1;
    }

    .tag-row {
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
    }

    .tag-chip {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 9px;
      border-radius: 8px;
      background: var(--cream);
      border: 1.5px solid var(--ink);
    }

    .project-footer {
      padding-top: 12px;
      border-top: 1.5px dashed rgba(20, 20, 20, 0.25);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .open-dossier-cta {
      font-weight: 800;
      font-size: 0.9rem;
      color: var(--cobalt);
    }

    .quick-links {
      display: flex;
      gap: 8px;
    }

    .mini-link {
      text-decoration: none;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink);
      background: var(--cream-deep);
      border: 1.5px solid var(--ink);
      padding: 4px 9px;
      border-radius: 8px;
      transition: background 0.18s ease, transform 0.18s ease;
    }

    .mini-link.pdf-link {
      background: var(--gold);
    }

    .mini-link:hover {
      background: var(--cobalt);
      color: var(--cream);
      transform: translateY(-2px);
    }

    /* ---------- COBALT BLUE FOOTER ---------- */
    .cobalt-footer {
      margin-top: 56px;
      background: var(--cobalt);
      color: var(--cream);
      border-top: var(--border);
      border-radius: 36px 36px 0 0;
      padding: 68px 0 42px;
      position: relative;
      overflow: hidden;
    }

    .footer-inner {
      position: relative;
      z-index: 2;
      display: grid;
      gap: 22px;
    }

    .footer-eyebrow {
      display: inline-block;
      width: fit-content;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      background: var(--gold);
      color: var(--ink);
      border: var(--border);
      padding: 6px 12px;
      border-radius: 10px;
      transform: rotate(-2deg);
      box-shadow: 3px 3px 0 var(--ink);
    }

    .cobalt-footer h2 {
      font-family: "Instrument Serif", Georgia, serif;
      font-weight: 400;
      font-size: clamp(2.4rem, 5.5vw, 4.4rem);
      line-height: 1.04;
      max-width: 16ch;
    }

    .footer-sub {
      max-width: 50ch;
      font-size: 1.05rem;
      color: rgba(250, 246, 238, 0.88);
    }

    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 6px;
    }

    .footer-pill {
      text-decoration: none;
      background: var(--cream);
      color: var(--ink);
      font-weight: 800;
      font-size: 0.94rem;
      padding: 11px 18px;
      border-radius: 999px;
      border: var(--border);
      box-shadow: 3px 3px 0 var(--ink);
      transition: transform 0.22s var(--ease-spring), background 0.2s ease;
    }

    .footer-pill:hover {
      background: var(--gold);
      transform: translate(-2px, -3px);
    }

    .footer-bottom {
      margin-top: 32px;
      padding-top: 20px;
      border-top: 1.5px solid rgba(250, 246, 238, 0.28);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 12px;
      font-size: 0.86rem;
      color: rgba(250, 246, 238, 0.85);
      font-family: "JetBrains Mono", monospace;
    }

    /* ---------- MODAL ---------- */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(20, 20, 20, 0.62);
      backdrop-filter: blur(6px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }

    .modal-backdrop.open {
      display: flex;
    }

    .modal-card {
      width: min(640px, 95vw);
      max-height: 88vh;
      overflow-y: auto;
      background: var(--cream);
      border: var(--border);
      border-radius: 24px;
      box-shadow: 10px 10px 0 var(--ink);
      padding: 28px;
      animation: modalPop 0.28s var(--ease-spring) both;
    }

    @keyframes modalPop {
      from { opacity: 0; transform: scale(0.92) translateY(14px); }
      to { opacity: 1; transform: scale(1) translateY(0); }
    }

    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 14px;
    }

    .modal-close {
      width: 38px;
      height: 38px;
      border-radius: 12px;
      border: var(--border);
      background: var(--card-bg);
      font-size: 1.3rem;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 2px 2px 0 var(--ink);
    }

    .modal-close:hover {
      background: var(--coral);
      color: var(--cream);
    }

    .modal-title {
      font-size: 1.8rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      margin-bottom: 10px;
    }

    .modal-body-text {
      color: var(--ink-soft);
      margin-bottom: 18px;
    }

    .modal-highlights {
      list-style: none;
      display: grid;
      gap: 9px;
      margin-bottom: 22px;
    }

    .modal-highlights li {
      background: var(--card-bg);
      border: 1.5px solid var(--ink);
      border-radius: 12px;
      padding: 10px 14px;
      font-size: 0.93rem;
      font-weight: 500;
    }

    .modal-highlights li::before {
      content: "✦ ";
      color: var(--cobalt);
      font-weight: 800;
    }

    .modal-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }

    /* ---------- SCROLL REVEAL ---------- */
    .reveal {
      opacity: 0;
      transform: translateY(24px);
    }

    .reveal.in-view {
      opacity: 1;
      transform: translateY(0);
      transition: opacity 0.65s var(--ease-spring) var(--stagger, 0ms),
                  transform 0.65s var(--ease-spring) var(--stagger, 0ms);
    }

    .love-card.reveal.in-view {
      transform: rotate(var(--card-rot));
    }

    .love-card.reveal.in-view:hover {
      transform: rotate(0deg) translateY(-8px) scale(1.02);
    }

    @media (max-width: 720px) {
      .topbar { padding: 9px 14px; }
      .nav-links a:not(.nav-cta) { display: none; }
      .hero { padding: 54px 0 42px; }
      .doodle { display: none; }
      .cobalt-footer { border-radius: 26px 26px 0 0; padding: 52px 0 34px; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation: none !important;
        transition: none !important;
      }
      .reveal { opacity: 1; transform: none; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <a class="brand" href="#top">
      <span class="brand-dot" aria-hidden="true"></span>
      <span>__HANDLE__</span>
    </a>
    <nav class="nav-links" aria-label="Main navigation">
      <a href="#love">What I Love</a>
      <a href="#dossiers">Dossiers</a>
      <a class="nav-cta" href="#contact">Connect</a>
    </nav>
  </header>

  <main id="top">
    <section class="hero container">
      <!-- Hand-drawn doodle stickers -->
      <svg class="doodle doodle-star" data-parallax="18" viewBox="0 0 100 100" fill="none" aria-hidden="true">
        <path d="M50 6 L61 36 L93 39 L67 59 L75 91 L50 72 L25 91 L33 59 L7 39 L39 36 Z" fill="#F7C948" stroke="#141414" stroke-width="4" stroke-linejoin="round"/>
      </svg>
      <svg class="doodle doodle-orbit" data-parallax="-14" viewBox="0 0 140 90" fill="none" aria-hidden="true">
        <ellipse cx="70" cy="45" rx="60" ry="22" transform="rotate(-14 70 45)" stroke="#1B4DFF" stroke-width="4" stroke-dasharray="9 8"/>
        <circle cx="115" cy="24" r="9" fill="#FF6B4A" stroke="#141414" stroke-width="3.5"/>
      </svg>

      <div class="hero-eyebrow-row">
        <span class="mono-pill">__HERO_EYEBROW__</span>
        <span class="status-live">__STATUS_BADGE__</span>
      </div>

      <h1>
        __HEADLINE_PREFIX__
        <span class="serif-accent">__HEADLINE_ITALIC__</span>
        __HEADLINE_SUFFIX__
      </h1>

      <p class="hero-sub">__HERO_SUBTEXT__</p>

      <div class="sticker-row">
        __HERO_STICKERS__
      </div>

      <div class="hero-actions">
        <a class="btn-primary" href="#dossiers">Explore Research Dossiers ↓</a>
        <a class="btn-secondary" href="__GITHUB_URL__" target="_blank" rel="noopener">GitHub Profile ↗</a>
      </div>
    </section>

    <div class="marquee-wrap" aria-hidden="true">
      __MARQUEE_HTML__
    </div>

    <section id="love" class="section container">
      <div class="section-head">
        <div>
          <div class="section-kicker">01 // CAPABILITIES</div>
          <h2 class="section-title">What I <em>love</em> building</h2>
        </div>
      </div>
      <div class="love-grid">
        __LOVE_GRID__
      </div>
    </section>

    <section id="dossiers" class="section container">
      <div class="section-head">
        <div>
          <div class="section-kicker">02 // RESEARCH &amp; BUILDS</div>
          <h2 class="section-title">Project <em>Dossiers</em></h2>
        </div>
        <div class="filter-bar" role="tablist" aria-label="Filter projects by category">
          __FILTER_BUTTONS__
        </div>
      </div>

      <div class="project-grid" id="projectGrid">
        __PROJECT_CARDS__
      </div>
    </section>
  </main>

  <footer id="contact" class="cobalt-footer">
    <div class="container footer-inner">
      <span class="footer-eyebrow">__FOOTER_EYEBROW__</span>
      <h2>__FOOTER_HEADLINE__</h2>
      <p class="footer-sub">__FOOTER_SUBTEXT__</p>
      <div class="footer-links">
        __FOOTER_LINKS__
      </div>
      <div class="footer-bottom">
        <span>__FOOTER_COPYRIGHT__</span>
        <span>__LOCATION__</span>
      </div>
    </div>
  </footer>

  <!-- Interactive Dossier Modal -->
  <div class="modal-backdrop" id="dossierModal" aria-hidden="true">
    <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
      <div class="modal-head">
        <div>
          <span class="mono-pill" id="modalCode">DOC</span>
          <span class="status-pill" id="modalStatus" style="margin-left:8px;">Status</span>
        </div>
        <button class="modal-close" id="modalClose" type="button" aria-label="Close dossier">&times;</button>
      </div>
      <h3 class="modal-title" id="modalTitle"></h3>
      <p class="modal-body-text" id="modalDetails"></p>
      <ul class="modal-highlights" id="modalHighlights"></ul>
      <div class="modal-actions" id="modalActions"></div>
    </div>
  </div>

  <script id="projects-data" type="application/json">__PROJECTS_JSON__</script>
  <script>
    (function () {
      const projects = JSON.parse(document.getElementById("projects-data").textContent || "[]");
      const projectMap = new Map(projects.map((p) => [p.id, p]));

      // 1. Scroll Reveal
      const revealEls = document.querySelectorAll(".reveal");
      if ("IntersectionObserver" in window) {
        const io = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("in-view");
              io.unobserve(entry.target);
            }
          });
        }, { threshold: 0.12 });
        revealEls.forEach((el) => io.observe(el));
      } else {
        revealEls.forEach((el) => el.classList.add("in-view"));
      }

      // 2. Category Filtering
      const filterBtns = document.querySelectorAll(".filter-btn");
      const cards = document.querySelectorAll(".project-card");
      filterBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          const target = btn.dataset.filter;
          filterBtns.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          cards.forEach((card) => {
            const match = target === "all" || card.dataset.category === target;
            card.classList.toggle("hidden", !match);
          });
        });
      });

      // 3. Project Dossier Modal
      const modal = document.getElementById("dossierModal");
      const modalClose = document.getElementById("modalClose");
      const modalCode = document.getElementById("modalCode");
      const modalStatus = document.getElementById("modalStatus");
      const modalTitle = document.getElementById("modalTitle");
      const modalDetails = document.getElementById("modalDetails");
      const modalHighlights = document.getElementById("modalHighlights");
      const modalActions = document.getElementById("modalActions");

      function openDossier(id) {
        const p = projectMap.get(id);
        if (!p) return;
        modalCode.textContent = (p.dossier_code || "DOC") + " • " + (p.year || "");
        modalStatus.textContent = p.status || "";
        modalTitle.textContent = p.title || "";
        modalDetails.textContent = p.details || p.summary || "";

        modalHighlights.innerHTML = "";
        (p.highlights || []).forEach((item) => {
          const li = document.createElement("li");
          li.textContent = item;
          modalHighlights.appendChild(li);
        });

        modalActions.innerHTML = "";
        const addAction = (label, url, primary) => {
          if (!url) return;
          const a = document.createElement("a");
          a.href = url;
          a.target = "_blank";
          a.rel = "noopener";
          a.className = primary ? "btn-primary" : "btn-secondary";
          a.textContent = label;
          modalActions.appendChild(a);
        };
        addAction("Open PDF Dossier ↗", p.pdf_url, true);
        addAction("Launch Live Demo ↗", p.live_url, !p.pdf_url);
        addAction("View Source Code ↗", p.repo_url, false);

        modal.classList.add("open");
        modal.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
      }

      function closeDossier() {
        modal.classList.remove("open");
        modal.setAttribute("aria-hidden", "true");
        document.body.style.overflow = "";
      }

      cards.forEach((card) => {
        card.addEventListener("click", (e) => {
          if (e.target.closest("a")) return;
          openDossier(card.dataset.projectId);
        });
        card.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            openDossier(card.dataset.projectId);
          }
        });
      });

      modalClose.addEventListener("click", closeDossier);
      modal.addEventListener("click", (e) => {
        if (e.target === modal) closeDossier();
      });
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.classList.contains("open")) closeDossier();
      });

      // 4. Subtle Mouse Parallax on Hero Doodles
      const doodles = document.querySelectorAll("[data-parallax]");
      window.addEventListener("mousemove", (e) => {
        const rx = (e.clientX / window.innerWidth - 0.5);
        const ry = (e.clientY / window.innerHeight - 0.5);
        doodles.forEach((el) => {
          const depth = Number(el.dataset.parallax || 12);
          el.style.transform = `translate(${rx * depth}px, ${ry * depth}px)`;
        });
      }, { passive: true });
    })();
  </script>
</body>
</html>
"""


def main() -> None:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Missing {DATA_FILE}")

    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    meta = data.get("meta", {})
    hero = data.get("hero", {})
    love_tiles = data.get("what_i_love", [])
    projects = data.get("projects", [])
    footer = data.get("footer", {})

    replacements = {
        "__SITE_TITLE__": esc(meta.get("site_title", "Portfolio")),
        "__HANDLE__": esc(meta.get("handle", "aaravtri")),
        "__STATUS_BADGE__": esc(meta.get("status_badge", "")),
        "__GITHUB_URL__": esc(meta.get("github_url", "#")),
        "__LOCATION__": esc(meta.get("location", "")),
        "__HERO_EYEBROW__": esc(hero.get("eyebrow", "PORTFOLIO")),
        "__HEADLINE_PREFIX__": esc(hero.get("headline_prefix", "")),
        "__HEADLINE_ITALIC__": esc(hero.get("headline_italic", "")),
        "__HEADLINE_SUFFIX__": esc(hero.get("headline_suffix", "")),
        "__HERO_SUBTEXT__": esc(hero.get("subtext", "")),
        "__HERO_STICKERS__": build_stickers(hero.get("stickers", [])),
        "__MARQUEE_HTML__": build_marquee(hero.get("marquee", [])),
        "__LOVE_GRID__": build_love_grid(love_tiles),
        "__FILTER_BUTTONS__": build_filter_buttons(projects),
        "__PROJECT_CARDS__": build_project_cards(projects),
        "__FOOTER_EYEBROW__": esc(footer.get("eyebrow", "")),
        "__FOOTER_HEADLINE__": esc(footer.get("headline", "")),
        "__FOOTER_SUBTEXT__": esc(footer.get("subtext", "")),
        "__FOOTER_LINKS__": build_footer_links(footer.get("links", [])),
        "__FOOTER_COPYRIGHT__": esc(footer.get("copyright", "")),
        "__PROJECTS_JSON__": safe_json_embed(projects),
    }

    output = HTML_TEMPLATE
    for token, value in replacements.items():
        output = output.replace(token, value)

    OUTPUT_HTML.write_text(output, encoding="utf-8")
    NOJEKYLL_FILE.touch(exist_ok=True)
    print(f"Built {OUTPUT_HTML.name} successfully with {len(projects)} project dossiers.")


if __name__ == "__main__":
    main()
