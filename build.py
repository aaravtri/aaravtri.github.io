#!/usr/bin/env python3
"""
Portfolio Builder for aaravtri
Compiles site_data.json into a motion-heavy, zero-dependency index.html.
Features:
  - Animated splash intro curtain ("aarav.") with counter + spring wipe
  - Interactive Video Showcase (MP4, YouTube auto-embed, or live Canvas propulsion sim)
  - Project cards with image previews, automatic blueprint SVG fallbacks, and 3D tilt
  - Dual-row opposite-direction marquee & color-blocked capability deck
  - Interactive Dossier Modal + one-click Copy Email in Cobalt-Blue Footer
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "site_data.json"
OUTPUT_HTML = ROOT / "index.html"
NOJEKYLL_FILE = ROOT / ".nojekyll"


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def safe_json_embed(obj: object) -> str:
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


def build_intro_letters(brand_name: str) -> str:
    spans = []
    for idx, ch in enumerate(brand_name):
        cls = "intro-char accent-dot" if ch == "." else "intro-char"
        display = "&nbsp;" if ch == " " else esc(ch)
        spans.append(f'<span class="{cls}" style="--i:{idx}">{display}</span>')
    return "".join(spans)


def build_kinetic_letters(text: str) -> str:
    out = []
    for idx, ch in enumerate(text):
        if ch == " ":
            out.append('<span class="k-space">&nbsp;</span>')
        else:
            out.append(f'<span class="k-char" style="--ci:{idx}">{esc(ch)}</span>')
    return "".join(out)


def build_stickers(stickers: list[dict]) -> str:
    parts = []
    for idx, s in enumerate(stickers):
        bg = esc(s.get("bg", "#1B4DFF"))
        fg = esc(s.get("fg", "#FAF6EE"))
        rot = esc(s.get("rotate", "0deg"))
        parts.append(
            f'<span class="sticker-pill" style="--bg:{bg};--fg:{fg};--rot:{rot};--delay:{idx * 0.1:.2f}s">{esc(s.get("text", ""))}</span>'
        )
    return "\n".join(parts)


def build_hero_mini_cards(projects: list[dict]) -> str:
    cards = []
    for idx, p in enumerate(projects[:3]):
        pid = esc(p.get("id", f"p-{idx}"))
        accent = esc(p.get("color", "#1B4DFF"))
        code = esc(p.get("dossier_code", f"0{idx+1}"))
        cat = esc(p.get("category", "BUILD").upper())
        title = esc(p.get("title", ""))
        img = esc(p.get("image", ""))
        rot = ["-2.5deg", "1.5deg", "-1.2deg"][idx % 3]
        img_tag = (
            f'<img src="{img}" alt="{title}" loading="eager" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'grid\';" />'
            if img
            else ""
        )
        fallback_style = 'style="display:none"' if img else ""
        cards.append(f"""
        <button type="button" class="hero-thumb-card" data-jump-project="{pid}" style="--accent:{accent};--rot:{rot}">
          <div class="hero-thumb-media">
            {img_tag}
            <div class="blueprint-fallback mini" {fallback_style}>
              <span>{code}</span>
            </div>
          </div>
          <div class="hero-thumb-info">
            <span class="hero-thumb-cat">{cat}</span>
            <strong>{title}</strong>
          </div>
        </button>
        """)
    return "\n".join(cards)


def build_reel_tabs(reels: list[dict]) -> str:
    tabs = []
    for idx, r in enumerate(reels):
        active = " active" if idx == 0 else ""
        tabs.append(f"""
        <button type="button" class="reel-tab{active}" data-reel-idx="{idx}">
          <span class="reel-tag">{esc(r.get("tag", "CLIP"))}</span>
          <span class="reel-label">{esc(r.get("label", "Preview"))}</span>
        </button>
        """)
    return "\n".join(tabs)


def build_capability_cards(cards: list[dict]) -> str:
    html_cards = []
    for idx, c in enumerate(cards):
        bg = esc(c.get("bg", "#1B4DFF"))
        fg = esc(c.get("fg", "#FAF6EE"))
        rot = esc(c.get("rotate", "0deg"))
        icon_svg = render_icon(c.get("icon", "spark"))
        bullets = "".join(f"<li>{esc(item)}</li>" for item in c.get("items", []))
        html_cards.append(f"""
        <article class="cap-card reveal" style="--card-bg:{bg};--card-fg:{fg};--card-rot:{rot};--stagger:{idx * 80}ms">
          <div class="cap-top">
            <span class="cap-icon">{icon_svg}</span>
            <span class="cap-cat">{esc(c.get("category", ""))}</span>
          </div>
          <h3>{esc(c.get("title", ""))}</h3>
          <ul class="cap-list">{bullets}</ul>
        </article>
        """)
    return "\n".join(html_cards)


def build_love_marquee_row(items: list[dict], reverse: bool = False) -> str:
    if not items:
        return ""
    pills = "".join(
        f'<div class="love-pill"><span class="lp-name">{esc(i.get("name", ""))}</span><span class="lp-role">{esc(i.get("role", ""))}</span></div>'
        for i in items
    )
    direction_cls = " reverse" if reverse else ""
    return f'<div class="marquee-row{direction_cls}"><div class="marquee-track">{pills * 3}</div></div>'


def build_filter_buttons(projects: list[dict]) -> str:
    seen = []
    for p in projects:
        cat = p.get("category", "General")
        if cat not in seen:
            seen.append(cat)
    btns = ['<button class="filter-btn active" type="button" data-filter="all">All Work</button>']
    for cat in seen:
        btns.append(f'<button class="filter-btn" type="button" data-filter="{esc(cat)}">{esc(cat)}</button>')
    return "\n".join(btns)


def build_project_cards(projects: list[dict]) -> str:
    cards = []
    for idx, p in enumerate(projects):
        pid = esc(p.get("id", f"proj-{idx}"))
        cat = esc(p.get("category", "General"))
        accent = esc(p.get("color", "#1B4DFF"))
        code = esc(p.get("dossier_code", f"DOC-0{idx+1}"))
        title = esc(p.get("title", ""))
        img = esc(p.get("image", ""))
        has_video = bool(p.get("video_url"))

        tags_html = "".join(f'<span class="tag-chip">{esc(t)}</span>' for t in p.get("tags", []))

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
                f'<a class="mini-link" href="{esc(p["repo_url"])}" target="_blank" rel="noopener">GitHub ↗</a>'
            )

        img_tag = (
            f'<img class="project-img" src="{img}" alt="{title}" loading="lazy" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'grid\';" />'
            if img
            else ""
        )
        fallback_style = 'style="display:none"' if img else ""
        video_badge = '<span class="video-pill">▶ VIDEO</span>' if has_video else ""

        cards.append(f"""
        <article class="project-card tilt-card reveal" data-category="{cat}" data-project-id="{pid}" style="--accent:{accent};--stagger:{idx * 75}ms" tabindex="0" role="button" aria-label="Inspect {title}">
          <div class="project-media">
            {img_tag}
            <div class="blueprint-fallback" {fallback_style}>
              <svg viewBox="0 0 240 130" fill="none" aria-hidden="true">
                <path d="M16 65 H224 M120 12 V118" stroke="currentColor" stroke-opacity="0.22" stroke-dasharray="4 4"/>
                <circle cx="120" cy="65" r="36" stroke="currentColor" stroke-width="2" stroke-opacity="0.65"/>
                <path d="M68 42 L106 54 L134 54 L172 34 V96 L134 76 L106 76 L68 88 Z" stroke="currentColor" stroke-width="2.2" fill="currentColor" fill-opacity="0.1"/>
              </svg>
              <span class="bp-label">{code} // {esc(cat.upper())}</span>
            </div>
            <span class="media-status-badge">{esc(p.get("status", "Concept"))}</span>
            {video_badge}
          </div>

          <div class="project-body">
            <div class="project-meta">
              <span class="dossier-code">{code} • {esc(p.get("year", "2026"))}</span>
              <span class="cat-badge">{cat}</span>
            </div>
            <h3 class="project-title">{title}</h3>
            <p class="project-summary">{esc(p.get("summary", ""))}</p>
            <div class="tag-row">{tags_html}</div>
            <div class="project-footer">
              <span class="open-dossier-cta">Open Dossier →</span>
              <div class="quick-links">{"".join(quick_links)}</div>
            </div>
          </div>
        </article>
        """)
    return "\n".join(cards)


def build_footer_links(links: list[dict], email: str) -> str:
    items = []
    if email:
        items.append(
            f'<a class="footer-pill primary-pill" href="mailto:{esc(email)}">Email Me ↗</a>'
        )
        items.append(
            f'<button type="button" class="footer-pill copy-email-btn" data-email="{esc(email)}">Copy Email 📋</button>'
        )
    for item in links:
        items.append(
            f'<a class="footer-pill" href="{esc(item.get("url", "#"))}" target="_blank" rel="noopener">{esc(item.get("label", "Link"))} ↗</a>'
        )
    items.append('<button type="button" class="footer-pill ghost-pill" id="replayIntroBtn">Replay Intro ↺</button>')
    return "\n".join(items)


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
      --card: #FFFDF8;
      --ink: #141414;
      --ink-soft: #4A4843;
      --cobalt: #1B4DFF;
      --cobalt-dark: #1032B5;
      --gold: #F7C948;
      --coral: #FF6B4A;
      --mint: #2CC894;
      --border: 2px solid #141414;
      --shadow: 6px 6px 0px #141414;
      --shadow-sm: 3px 3px 0px #141414;
      --radius: 22px;
      --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
      --ease-curtain: cubic-bezier(0.77, 0, 0.175, 1);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }

    body {
      background-color: var(--cream);
      background-image: radial-gradient(rgba(20, 20, 20, 0.085) 1px, transparent 1px);
      background-size: 24px 24px;
      color: var(--ink);
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, sans-serif;
      line-height: 1.55;
      overflow-x: hidden;
    }

    body.intro-lock {
      overflow: hidden;
    }

    .container {
      width: min(1160px, 92vw);
      margin: 0 auto;
    }

    /* ---------- TOP SCROLL PROGRESS BAR ---------- */
    .scroll-progress {
      position: fixed;
      top: 0;
      left: 0;
      height: 4px;
      width: 0%;
      background: linear-gradient(90deg, var(--cobalt), var(--coral), var(--gold));
      z-index: 90;
      transition: width 0.08s linear;
    }

    /* ---------- ANIMATED INTRO SPLASH CURTAIN ---------- */
    .intro-curtain {
      position: fixed;
      inset: 0;
      z-index: 9999;
      background: var(--cobalt);
      color: var(--cream);
      display: grid;
      place-items: center;
      padding: 24px;
      cursor: pointer;
      transform: translateY(0%);
      transition: transform 0.92s var(--ease-curtain), border-radius 0.92s var(--ease-curtain);
      will-change: transform;
    }

    .intro-curtain::before {
      content: "";
      position: absolute;
      inset: 0;
      background-image: radial-gradient(rgba(250, 246, 238, 0.12) 1px, transparent 1px);
      background-size: 26px 26px;
      pointer-events: none;
    }

    .intro-curtain.is-exit {
      transform: translateY(-108%);
      border-bottom-left-radius: 48px;
      border-bottom-right-radius: 48px;
      pointer-events: none;
    }

    .intro-curtain.is-done {
      display: none;
    }

    .intro-inner {
      position: relative;
      z-index: 2;
      text-align: center;
      display: grid;
      gap: 18px;
      justify-items: center;
    }

    .intro-badge {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.1em;
      padding: 6px 14px;
      border-radius: 999px;
      background: var(--gold);
      color: var(--ink);
      border: 2px solid var(--ink);
      box-shadow: 3px 3px 0 var(--ink);
      opacity: 0;
      transform: translateY(10px) rotate(-2deg);
      animation: introBadgeIn 0.55s var(--ease-spring) 0.08s forwards;
    }

    .intro-wordmark {
      font-family: "Plus Jakarta Sans", sans-serif;
      font-size: clamp(4.2rem, 13vw, 9.5rem);
      font-weight: 800;
      letter-spacing: -0.05em;
      line-height: 0.95;
      display: inline-flex;
      overflow: hidden;
      padding: 8px 6px;
    }

    .intro-char {
      display: inline-block;
      transform: translateY(115%);
      opacity: 0;
      animation: introCharRise 0.72s var(--ease-spring) calc(0.14s + var(--i) * 0.055s) forwards;
    }

    .intro-char.accent-dot {
      color: var(--gold);
    }

    .intro-tagline {
      font-family: "Instrument Serif", Georgia, serif;
      font-style: italic;
      font-size: clamp(1.3rem, 3vw, 2rem);
      color: rgba(250, 246, 238, 0.92);
      opacity: 0;
      animation: introFadeUp 0.6s var(--ease-spring) 0.42s forwards;
    }

    .intro-meter {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-top: 6px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.8rem;
      font-weight: 700;
      color: rgba(250, 246, 238, 0.88);
      opacity: 0;
      animation: introFadeUp 0.5s ease 0.35s forwards;
    }

    .intro-bar {
      width: 150px;
      height: 8px;
      border-radius: 999px;
      background: rgba(250, 246, 238, 0.22);
      border: 1.5px solid var(--ink);
      overflow: hidden;
    }

    .intro-bar-fill {
      height: 100%;
      width: 0%;
      background: var(--gold);
      transition: width 0.06s linear;
    }

    .intro-skip-hint {
      position: absolute;
      bottom: 24px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.74rem;
      letter-spacing: 0.08em;
      opacity: 0.68;
      text-transform: uppercase;
    }

    @keyframes introCharRise {
      to { transform: translateY(0%); opacity: 1; }
    }
    @keyframes introBadgeIn {
      to { opacity: 1; transform: translateY(0) rotate(-2deg); }
    }
    @keyframes introFadeUp {
      from { opacity: 0; transform: translateY(12px); }
      to { opacity: 1; transform: translateY(0); }
    }

    /* ---------- STICKY PILL NAVBAR ---------- */
    .topbar {
      position: sticky;
      top: 14px;
      z-index: 50;
      width: min(1160px, 92vw);
      margin: 16px auto 0;
      background: rgba(255, 253, 248, 0.92);
      backdrop-filter: blur(12px);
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
      gap: 9px;
      text-decoration: none;
      color: var(--ink);
      font-weight: 800;
      letter-spacing: -0.03em;
      font-size: 1.15rem;
    }

    .brand-dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: var(--cobalt);
      border: 2px solid var(--ink);
      animation: dotPulse 2.4s ease-in-out infinite;
    }

    @keyframes dotPulse {
      0%, 100% { transform: scale(1); background: var(--cobalt); }
      50% { transform: scale(1.24); background: var(--coral); }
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
      padding: 8px 14px;
      border-radius: 999px;
      transition: background 0.2s ease, transform 0.22s var(--ease-spring);
    }

    .nav-links a:hover {
      background: var(--cream-deep);
      transform: translateY(-2px);
    }

    .nav-cta {
      background: var(--cobalt) !important;
      color: var(--cream) !important;
      border: 2px solid var(--ink);
      box-shadow: 2px 2px 0 var(--ink);
    }

    .nav-cta:hover {
      background: var(--cobalt-dark) !important;
    }

    /* ---------- HERO ---------- */
    .hero {
      position: relative;
      padding: 68px 0 42px;
      display: grid;
      grid-template-columns: minmax(0, 1.25fr) minmax(280px, 0.75fr);
      gap: 36px;
      align-items: center;
    }

    .doodle {
      position: absolute;
      pointer-events: none;
      user-select: none;
      z-index: 1;
    }

    .doodle-star {
      top: 18px;
      left: 52%;
      width: 64px;
      animation: floatGentle 5.4s ease-in-out infinite;
    }

    .doodle-cursor {
      bottom: 24px;
      left: 46%;
      width: 56px;
      animation: floatGentle 6.4s ease-in-out infinite reverse;
    }

    @keyframes floatGentle {
      0%, 100% { transform: translateY(0px) rotate(-5deg); }
      50% { transform: translateY(-11px) rotate(6deg); }
    }

    .hero-eyebrow-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      margin-bottom: 20px;
    }

    .mono-pill {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.76rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      background: var(--card);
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
      font-size: clamp(2.6rem, 5.8vw, 4.9rem);
      font-weight: 800;
      line-height: 1.03;
      letter-spacing: -0.038em;
      margin-bottom: 18px;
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
      bottom: 3px;
      height: 11px;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 16' preserveAspectRatio='none'%3E%3Cpath d='M3 11 Q 50 2, 100 10 T 197 8' fill='none' stroke='%23F7C948' stroke-width='5' stroke-linecap='round'/%3E%3C/svg%3E") no-repeat center / 100% 100%;
      z-index: -1;
    }

    .kinetic-ribbon {
      display: inline-flex;
      flex-wrap: wrap;
      margin-bottom: 16px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--cobalt);
      background: var(--card);
      border: 1.5px dashed var(--ink);
      border-radius: 12px;
      padding: 6px 12px;
    }

    .k-char {
      display: inline-block;
      transition: transform 0.2s var(--ease-spring), color 0.15s ease;
      cursor: default;
    }

    .k-char:hover {
      transform: translateY(-5px) scale(1.25) rotate(-6deg);
      color: var(--coral);
    }

    .hero-sub {
      font-size: clamp(1rem, 1.65vw, 1.18rem);
      color: var(--ink-soft);
      max-width: 54ch;
      margin-bottom: 24px;
    }

    .sticker-row {
      display: flex;
      flex-wrap: wrap;
      gap: 11px;
      margin-bottom: 28px;
    }

    .sticker-pill {
      display: inline-block;
      background: var(--bg);
      color: var(--fg);
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      font-size: 0.76rem;
      letter-spacing: 0.05em;
      padding: 8px 14px;
      border: var(--border);
      border-radius: 12px;
      box-shadow: var(--shadow-sm);
      transform: rotate(var(--rot));
      transition: transform 0.25s var(--ease-spring), box-shadow 0.25s ease;
      cursor: default;
    }

    .sticker-pill:hover {
      transform: rotate(0deg) translateY(-5px) scale(1.06);
      box-shadow: 6px 6px 0 var(--ink);
    }

    .hero-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
    }

    .btn-primary, .btn-secondary {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      text-decoration: none;
      font-weight: 800;
      font-size: 0.96rem;
      padding: 13px 22px;
      border-radius: 14px;
      border: var(--border);
      box-shadow: var(--shadow-sm);
      transition: transform 0.22s var(--ease-spring), box-shadow 0.22s ease;
      cursor: pointer;
    }

    .btn-primary {
      background: var(--cobalt);
      color: var(--cream);
    }

    .btn-secondary {
      background: var(--card);
      color: var(--ink);
    }

    .btn-primary:hover, .btn-secondary:hover {
      transform: translate(-2px, -3px);
      box-shadow: 6px 6px 0 var(--ink);
    }

    /* Hero Right Floating Stack */
    .hero-preview-stack {
      display: grid;
      gap: 14px;
      position: relative;
      z-index: 2;
    }

    .stack-hint {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--ink-soft);
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }

    .hero-thumb-card {
      width: 100%;
      text-align: left;
      background: var(--card);
      border: var(--border);
      border-radius: 18px;
      box-shadow: var(--shadow-sm);
      padding: 10px;
      display: grid;
      grid-template-columns: 88px 1fr;
      gap: 12px;
      align-items: center;
      cursor: pointer;
      transform: rotate(var(--rot));
      transition: transform 0.26s var(--ease-spring), box-shadow 0.26s ease;
    }

    .hero-thumb-card:hover {
      transform: rotate(0deg) translate(-3px, -4px) scale(1.02);
      box-shadow: 7px 7px 0 var(--ink);
    }

    .hero-thumb-media {
      height: 62px;
      border-radius: 11px;
      border: 1.5px solid var(--ink);
      overflow: hidden;
      background: var(--accent);
      position: relative;
    }

    .hero-thumb-media img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }

    .hero-thumb-info {
      display: grid;
      gap: 2px;
    }

    .hero-thumb-cat {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.68rem;
      font-weight: 700;
      color: var(--cobalt);
    }

    .hero-thumb-info strong {
      font-size: 0.96rem;
      color: var(--ink);
      line-height: 1.2;
    }

    /* ---------- SECTION HEADERS ---------- */
    .section {
      padding: 44px 0 64px;
    }

    .section-head {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 18px;
      margin-bottom: 28px;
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
      font-size: clamp(2rem, 4.2vw, 3.2rem);
      font-weight: 800;
      letter-spacing: -0.032em;
      line-height: 1.06;
    }

    .section-title em {
      font-family: "Instrument Serif", Georgia, serif;
      font-weight: 400;
      font-style: italic;
      color: var(--cobalt);
    }

    .section-sub {
      max-width: 48ch;
      color: var(--ink-soft);
      font-size: 0.96rem;
    }

    /* ---------- VIDEO SHOWCASE MONITOR ---------- */
    .video-shell {
      background: var(--ink);
      color: var(--cream);
      border: var(--border);
      border-radius: 26px;
      box-shadow: 9px 9px 0 var(--cobalt);
      overflow: hidden;
    }

    .video-topbar {
      padding: 13px 18px;
      background: #1D1D1D;
      border-bottom: 2px solid #2F2F2F;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .window-dots {
      display: flex;
      align-items: center;
      gap: 7px;
    }

    .w-dot {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      border: 1.5px solid #000;
    }
    .w-dot.r { background: var(--coral); }
    .w-dot.y { background: var(--gold); }
    .w-dot.g { background: var(--mint); }

    .monitor-title {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.06em;
      color: rgba(250, 246, 238, 0.82);
    }

    .video-stage {
      position: relative;
      aspect-ratio: 16 / 9;
      width: 100%;
      background: #0D101B;
      overflow: hidden;
    }

    .video-stage iframe,
    .video-stage video,
    .video-stage canvas {
      width: 100%;
      height: 100%;
      display: block;
      border: 0;
      object-fit: cover;
    }

    .sim-hud-badge {
      position: absolute;
      left: 16px;
      bottom: 16px;
      background: rgba(20, 20, 20, 0.82);
      border: 1.5px solid rgba(250, 246, 238, 0.35);
      color: var(--cream);
      font-family: "JetBrains Mono", monospace;
      font-size: 0.74rem;
      padding: 7px 12px;
      border-radius: 10px;
      backdrop-filter: blur(6px);
      pointer-events: none;
    }

    .video-footer-bar {
      padding: 18px 20px;
      background: var(--card);
      color: var(--ink);
      border-top: var(--border);
      display: grid;
      gap: 14px;
    }

    .reel-tabs {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }

    .reel-tab {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 14px;
      border-radius: 12px;
      border: var(--border);
      background: var(--cream);
      color: var(--ink);
      font-family: "Plus Jakarta Sans", sans-serif;
      font-weight: 700;
      font-size: 0.88rem;
      cursor: pointer;
      box-shadow: 2px 2px 0 var(--ink);
      transition: transform 0.2s var(--ease-spring), background 0.2s ease, color 0.2s ease;
    }

    .reel-tab:hover {
      transform: translateY(-2px);
    }

    .reel-tab.active {
      background: var(--cobalt);
      color: var(--cream);
      box-shadow: 4px 4px 0 var(--ink);
    }

    .reel-tag {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.68rem;
      padding: 2px 7px;
      border-radius: 6px;
      background: var(--gold);
      color: var(--ink);
      border: 1.5px solid var(--ink);
    }

    .reel-caption {
      font-size: 0.95rem;
      color: var(--ink-soft);
      font-weight: 500;
    }

    /* ---------- CAPABILITY DECK ("CALL ME IF YOU NEED") ---------- */
    .cap-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(245px, 1fr));
      gap: 20px;
    }

    .cap-card {
      background: var(--card-bg);
      color: var(--card-fg);
      border: var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 24px;
      transform: rotate(var(--card-rot));
      transition: transform 0.28s var(--ease-spring), box-shadow 0.28s ease;
    }

    .cap-card:hover {
      transform: rotate(0deg) translateY(-8px) scale(1.02);
      box-shadow: 9px 9px 0 var(--ink);
    }

    .cap-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 16px;
    }

    .cap-icon {
      width: 44px;
      height: 44px;
      border-radius: 12px;
      background: rgba(255, 255, 255, 0.2);
      border: 2px solid currentColor;
      display: grid;
      place-items: center;
    }

    .cap-icon svg {
      width: 22px;
      height: 22px;
    }

    .cap-cat {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.7rem;
      font-weight: 700;
      padding: 4px 9px;
      border-radius: 999px;
      border: 1.5px solid currentColor;
    }

    .cap-card h3 {
      font-size: 1.32rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      margin-bottom: 12px;
    }

    .cap-list {
      list-style: none;
      display: grid;
      gap: 6px;
      font-size: 0.93rem;
      font-weight: 500;
    }

    .cap-list li::before {
      content: "→ ";
      font-weight: 800;
    }

    /* ---------- DUAL-ROW OPPOSING MARQUEE ---------- */
    .marquee-band {
      margin: 24px 0 56px;
      padding: 28px 0;
      background: var(--ink);
      color: var(--cream);
      border-top: var(--border);
      border-bottom: var(--border);
      overflow: hidden;
      display: grid;
      gap: 14px;
    }

    .marquee-kicker {
      text-align: center;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.76rem;
      font-weight: 700;
      letter-spacing: 0.12em;
      color: var(--gold);
      margin-bottom: 4px;
    }

    .marquee-row {
      overflow: hidden;
      width: 100%;
    }

    .marquee-track {
      display: flex;
      gap: 14px;
      width: max-content;
      animation: marqueeLeft 26s linear infinite;
    }

    .marquee-row.reverse .marquee-track {
      animation: marqueeRight 28s linear infinite;
    }

    .marquee-band:hover .marquee-track {
      animation-play-state: paused;
    }

    .love-pill {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      padding: 10px 16px;
      border-radius: 999px;
      background: #1F1F1F;
      border: 1.5px solid rgba(250, 246, 238, 0.25);
      white-space: nowrap;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .love-pill:hover {
      transform: translateY(-2px);
      border-color: var(--gold);
    }

    .lp-name {
      font-weight: 800;
      font-size: 0.95rem;
      color: var(--cream);
    }

    .lp-role {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.68rem;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--cobalt);
      color: var(--cream);
    }

    .marquee-row.reverse .lp-role {
      background: var(--gold);
      color: var(--ink);
    }

    @keyframes marqueeLeft {
      from { transform: translateX(0); }
      to { transform: translateX(-33.333%); }
    }

    @keyframes marqueeRight {
      from { transform: translateX(-33.333%); }
      to { transform: translateX(0); }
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
      background: var(--card);
      color: var(--ink);
      cursor: pointer;
      box-shadow: 2px 2px 0 var(--ink);
      transition: transform 0.2s var(--ease-spring), background 0.2s ease, color 0.2s ease;
    }

    .filter-btn:hover { transform: translateY(-2px); }

    .filter-btn.active {
      background: var(--cobalt);
      color: var(--cream);
      box-shadow: 4px 4px 0 var(--ink);
    }

    .project-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
      gap: 24px;
    }

    .project-card {
      background: var(--card);
      border: var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      cursor: pointer;
      transform-style: preserve-3d;
      transition: transform 0.22s var(--ease-spring), box-shadow 0.22s ease;
    }

    .project-card:hover,
    .project-card:focus-visible {
      box-shadow: 10px 10px 0 var(--ink);
      outline: none;
    }

    .project-card.hidden { display: none; }

    .project-media {
      position: relative;
      aspect-ratio: 16 / 10;
      width: 100%;
      background: var(--accent);
      border-bottom: var(--border);
      overflow: hidden;
    }

    .project-img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
      transition: transform 0.45s var(--ease-spring);
    }

    .project-card:hover .project-img {
      transform: scale(1.06);
    }

    .blueprint-fallback {
      width: 100%;
      height: 100%;
      display: grid;
      place-items: center;
      position: relative;
      background:
        linear-gradient(rgba(255,255,255,0.12) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.12) 1px, transparent 1px),
        var(--accent);
      background-size: 20px 20px;
      color: #FAF6EE;
    }

    .blueprint-fallback.mini {
      font-family: "JetBrains Mono", monospace;
      font-weight: 700;
      font-size: 0.78rem;
    }

    .blueprint-fallback svg {
      width: 78%;
      max-width: 240px;
    }

    .bp-label {
      position: absolute;
      left: 12px;
      bottom: 10px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.7rem;
      font-weight: 700;
      background: rgba(20, 20, 20, 0.72);
      color: var(--cream);
      padding: 3px 8px;
      border-radius: 6px;
    }

    .media-status-badge {
      position: absolute;
      top: 12px;
      left: 12px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.72rem;
      font-weight: 700;
      background: var(--cream);
      color: var(--ink);
      border: 1.5px solid var(--ink);
      padding: 4px 10px;
      border-radius: 999px;
      box-shadow: 2px 2px 0 var(--ink);
    }

    .video-pill {
      position: absolute;
      top: 12px;
      right: 12px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.7rem;
      font-weight: 700;
      background: var(--coral);
      color: var(--cream);
      border: 1.5px solid var(--ink);
      padding: 4px 9px;
      border-radius: 999px;
    }

    .project-body {
      padding: 20px 22px 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      flex-grow: 1;
    }

    .project-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .dossier-code {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--ink-soft);
    }

    .cat-badge {
      font-family: "JetBrains Mono", monospace;
      font-size: 0.7rem;
      font-weight: 700;
      background: var(--cream-deep);
      border: 1.5px solid var(--ink);
      padding: 2px 9px;
      border-radius: 999px;
    }

    .project-title {
      font-size: 1.4rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 1.2;
    }

    .project-summary {
      font-size: 0.95rem;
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
      gap: 7px;
    }

    .mini-link {
      text-decoration: none;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.73rem;
      font-weight: 700;
      color: var(--ink);
      background: var(--cream-deep);
      border: 1.5px solid var(--ink);
      padding: 4px 9px;
      border-radius: 8px;
      transition: background 0.18s ease, transform 0.18s ease;
    }

    .mini-link.pdf-link { background: var(--gold); }
    .mini-link:hover {
      background: var(--cobalt);
      color: var(--cream);
      transform: translateY(-2px);
    }

    /* ---------- COBALT-BLUE FOOTER ---------- */
    .cobalt-footer {
      margin-top: 56px;
      background: var(--cobalt);
      color: var(--cream);
      border-top: var(--border);
      border-radius: 40px 40px 0 0;
      padding: 72px 0 40px;
      position: relative;
      overflow: hidden;
    }

    .footer-inner {
      position: relative;
      z-index: 2;
      display: grid;
      gap: 20px;
    }

    .footer-eyebrow {
      display: inline-block;
      width: fit-content;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.76rem;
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
      font-size: clamp(2.5rem, 5.6vw, 4.5rem);
      line-height: 1.03;
      max-width: 15ch;
    }

    .footer-sub {
      max-width: 52ch;
      font-size: 1.04rem;
      color: rgba(250, 246, 238, 0.9);
    }

    .footer-email-display {
      font-family: "JetBrains Mono", monospace;
      font-size: clamp(0.95rem, 2vw, 1.25rem);
      font-weight: 700;
      color: var(--gold);
      text-decoration: underline;
      text-underline-offset: 5px;
      width: fit-content;
    }

    .footer-links {
      display: flex;
      flex-wrap: wrap;
      gap: 11px;
      margin-top: 4px;
    }

    .footer-pill {
      text-decoration: none;
      background: var(--cream);
      color: var(--ink);
      font-family: "Plus Jakarta Sans", sans-serif;
      font-weight: 800;
      font-size: 0.92rem;
      padding: 11px 18px;
      border-radius: 999px;
      border: var(--border);
      box-shadow: 3px 3px 0 var(--ink);
      cursor: pointer;
      transition: transform 0.22s var(--ease-spring), background 0.2s ease;
    }

    .footer-pill.primary-pill {
      background: var(--gold);
    }

    .footer-pill.ghost-pill {
      background: transparent;
      color: var(--cream);
      border-color: var(--cream);
      box-shadow: none;
    }

    .footer-pill:hover {
      background: var(--gold);
      color: var(--ink);
      transform: translate(-2px, -3px);
    }

    .footer-giant-mark {
      font-size: clamp(4.5rem, 15vw, 11rem);
      font-weight: 800;
      letter-spacing: -0.055em;
      line-height: 0.85;
      color: rgba(250, 246, 238, 0.16);
      margin-top: 18px;
      user-select: none;
    }

    .footer-bottom {
      padding-top: 18px;
      border-top: 1.5px solid rgba(250, 246, 238, 0.28);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 12px;
      font-size: 0.84rem;
      color: rgba(250, 246, 238, 0.86);
      font-family: "JetBrains Mono", monospace;
    }

    /* ---------- MODAL ---------- */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(20, 20, 20, 0.65);
      backdrop-filter: blur(6px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 18px;
      z-index: 120;
    }

    .modal-backdrop.open { display: flex; }

    .modal-card {
      width: min(680px, 96vw);
      max-height: 90vh;
      overflow-y: auto;
      background: var(--cream);
      border: var(--border);
      border-radius: 24px;
      box-shadow: 10px 10px 0 var(--ink);
      padding: 24px;
      animation: modalPop 0.28s var(--ease-spring) both;
    }

    @keyframes modalPop {
      from { opacity: 0; transform: scale(0.92) translateY(14px); }
      to { opacity: 1; transform: scale(1) translateY(0); }
    }

    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      margin-bottom: 14px;
    }

    .modal-close {
      width: 38px;
      height: 38px;
      border-radius: 12px;
      border: var(--border);
      background: var(--card);
      font-size: 1.35rem;
      font-weight: 800;
      cursor: pointer;
      box-shadow: 2px 2px 0 var(--ink);
    }

    .modal-close:hover {
      background: var(--coral);
      color: var(--cream);
    }

    .modal-media-box {
      width: 100%;
      aspect-ratio: 16 / 9;
      border-radius: 16px;
      border: var(--border);
      overflow: hidden;
      margin-bottom: 16px;
      background: #101423;
      display: none;
    }

    .modal-media-box.has-media { display: block; }
    .modal-media-box img,
    .modal-media-box video,
    .modal-media-box iframe {
      width: 100%;
      height: 100%;
      object-fit: cover;
      border: 0;
      display: block;
    }

    .modal-title {
      font-size: 1.85rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      margin-bottom: 10px;
    }

    .modal-body-text {
      color: var(--ink-soft);
      margin-bottom: 16px;
    }

    .modal-highlights {
      list-style: none;
      display: grid;
      gap: 9px;
      margin-bottom: 20px;
    }

    .modal-highlights li {
      background: var(--card);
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

    /* ---------- TOAST ---------- */
    .toast {
      position: fixed;
      right: 20px;
      bottom: 20px;
      z-index: 150;
      background: var(--ink);
      color: var(--cream);
      border: 2px solid var(--gold);
      border-radius: 12px;
      padding: 10px 16px;
      font-family: "JetBrains Mono", monospace;
      font-size: 0.82rem;
      font-weight: 700;
      box-shadow: 4px 4px 0 var(--cobalt);
      opacity: 0;
      transform: translateY(14px);
      pointer-events: none;
      transition: opacity 0.25s ease, transform 0.25s var(--ease-spring);
    }

    .toast.show {
      opacity: 1;
      transform: translateY(0);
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

    .cap-card.reveal.in-view {
      transform: rotate(var(--card-rot));
    }

    .cap-card.reveal.in-view:hover {
      transform: rotate(0deg) translateY(-8px) scale(1.02);
    }

    @media (max-width: 900px) {
      .hero {
        grid-template-columns: 1fr;
        padding: 46px 0 32px;
      }
      .doodle { display: none; }
    }

    @media (max-width: 680px) {
      .topbar { padding: 9px 14px; }
      .nav-links a:not(.nav-cta) { display: none; }
      .cobalt-footer { border-radius: 28px 28px 0 0; padding: 54px 0 32px; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation: none !important;
        transition: none !important;
      }
      .intro-curtain { display: none !important; }
      .reveal { opacity: 1; transform: none; }
    }
  </style>
</head>
<body class="intro-lock">
  <div class="scroll-progress" id="scrollProgress"></div>

  <!-- ANIMATED INTRO CURTAIN -->
  <div class="intro-curtain" id="introCurtain" role="dialog" aria-label="Welcome intro">
    <div class="intro-inner">
      <span class="intro-badge">__INTRO_BADGE__</span>
      <div class="intro-wordmark" aria-label="__INTRO_BRAND_PLAIN__">__INTRO_LETTERS__</div>
      <p class="intro-tagline">__INTRO_TAGLINE__</p>
      <div class="intro-meter">
        <div class="intro-bar"><div class="intro-bar-fill" id="introBarFill"></div></div>
        <span id="introPercent">00%</span>
      </div>
    </div>
    <span class="intro-skip-hint">Click anywhere to enter</span>
  </div>

  <!-- NAVBAR -->
  <header class="topbar">
    <a class="brand" href="#top">
      <span class="brand-dot" aria-hidden="true"></span>
      <span>__BRAND_MARK__</span>
    </a>
    <nav class="nav-links" aria-label="Main navigation">
      <a href="#previews">Videos</a>
      <a href="#capabilities">Skills</a>
      <a href="#work">Work</a>
      <a class="nav-cta" href="#contact">Say Hello</a>
    </nav>
  </header>

  <main id="top">
    <!-- HERO -->
    <section class="hero container">
      <svg class="doodle doodle-star" data-parallax="18" viewBox="0 0 100 100" fill="none" aria-hidden="true">
        <path d="M50 6 L61 36 L93 39 L67 59 L75 91 L50 72 L25 91 L33 59 L7 39 L39 36 Z" fill="#F7C948" stroke="#141414" stroke-width="4" stroke-linejoin="round"/>
      </svg>
      <svg class="doodle doodle-cursor" data-parallax="-16" viewBox="0 0 80 80" fill="none" aria-hidden="true">
        <path d="M16 12 L64 34 L42 42 L34 64 Z" fill="#FF6B4A" stroke="#141414" stroke-width="4" stroke-linejoin="round"/>
      </svg>

      <div>
        <div class="hero-eyebrow-row">
          <span class="mono-pill">__HERO_EYEBROW__</span>
          <span class="status-live">__STATUS_BADGE__</span>
        </div>

        <h1>
          __HERO_LINE_1__
          <span class="serif-accent">__HERO_ITALIC__</span>
          __HERO_LINE_2__
        </h1>

        <div class="kinetic-ribbon" aria-label="__KINETIC_PLAIN__">__KINETIC_RIBBON__</div>

        <p class="hero-sub">__HERO_SUBTEXT__</p>

        <div class="sticker-row">__HERO_STICKERS__</div>

        <div class="hero-actions">
          <a class="btn-primary" href="#work">Explore Projects ↓</a>
          <a class="btn-secondary" href="#previews">Watch Demos ▶</a>
        </div>
      </div>

      <aside class="hero-preview-stack" aria-label="Featured builds quick jump">
        <span class="stack-hint">✦ Click a build to inspect</span>
        __HERO_MINI_CARDS__
      </aside>
    </section>

    <!-- VIDEO SHOWCASE -->
    <section id="previews" class="section container">
      <div class="section-head">
        <div>
          <div class="section-kicker">__VIDEO_KICKER__</div>
          <h2 class="section-title">__VIDEO_TITLE_PREFIX__ <em>__VIDEO_TITLE_ITALIC__</em></h2>
        </div>
        <p class="section-sub">__VIDEO_SUBTITLE__</p>
      </div>

      <div class="video-shell reveal">
        <div class="video-topbar">
          <div class="window-dots" aria-hidden="true">
            <span class="w-dot r"></span>
            <span class="w-dot y"></span>
            <span class="w-dot g"></span>
          </div>
          <span class="monitor-title" id="monitorTitle">LAB MONITOR // ACTIVE FEED</span>
        </div>

        <div class="video-stage" id="videoStage"></div>

        <div class="video-footer-bar">
          <div class="reel-tabs" role="tablist" aria-label="Choose video preview">
            __REEL_TABS__
          </div>
          <p class="reel-caption" id="reelCaption"></p>
        </div>
      </div>
    </section>

    <!-- CAPABILITIES ("CALL ME IF YOU NEED") -->
    <section id="capabilities" class="section container">
      <div class="section-head">
        <div>
          <div class="section-kicker">__CAP_KICKER__</div>
          <h2 class="section-title">__CAP_TITLE_PREFIX__ <em>__CAP_TITLE_ITALIC__</em></h2>
        </div>
      </div>
      <div class="cap-grid">__CAP_CARDS__</div>
    </section>

    <!-- DUAL-ROW OPPOSING MARQUEE -->
    <div class="marquee-band" aria-label="Technologies and interests">
      <div class="marquee-kicker">✦ __MARQUEE_KICKER__ ✦</div>
      __MARQUEE_ROW_1__
      __MARQUEE_ROW_2__
    </div>

    <!-- PROJECT DOSSIERS -->
    <section id="work" class="section container">
      <div class="section-head">
        <div>
          <div class="section-kicker">03 // SELECTED WORK &amp; DOSSIERS</div>
          <h2 class="section-title">Things I've <em>built &amp; shipped</em></h2>
        </div>
        <div class="filter-bar" role="tablist" aria-label="Filter projects">
          __FILTER_BUTTONS__
        </div>
      </div>

      <div class="project-grid" id="projectGrid">__PROJECT_CARDS__</div>
    </section>
  </main>

  <!-- COBALT-BLUE FOOTER -->
  <footer id="contact" class="cobalt-footer">
    <div class="container footer-inner">
      <span class="footer-eyebrow">__FOOTER_EYEBROW__</span>
      <h2>__FOOTER_HEADLINE__</h2>
      <p class="footer-sub">__FOOTER_SUBTEXT__</p>
      <a class="footer-email-display" href="mailto:__EMAIL__">__EMAIL__</a>
      <div class="footer-links">__FOOTER_LINKS__</div>
      <div class="footer-giant-mark" aria-hidden="true">__BRAND_MARK__</div>
      <div class="footer-bottom">
        <span>__FOOTER_CREDIT__</span>
        <span>__LOCATION__</span>
      </div>
    </div>
  </footer>

  <!-- PROJECT DOSSIER MODAL -->
  <div class="modal-backdrop" id="dossierModal" aria-hidden="true">
    <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
      <div class="modal-head">
        <div>
          <span class="mono-pill" id="modalCode">DOC</span>
          <span class="cat-badge" id="modalStatus" style="margin-left:8px;">Status</span>
        </div>
        <button class="modal-close" id="modalClose" type="button" aria-label="Close modal">&times;</button>
      </div>
      <div class="modal-media-box" id="modalMediaBox"></div>
      <h3 class="modal-title" id="modalTitle"></h3>
      <p class="modal-body-text" id="modalDetails"></p>
      <ul class="modal-highlights" id="modalHighlights"></ul>
      <div class="modal-actions" id="modalActions"></div>
    </div>
  </div>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script id="projects-data" type="application/json">__PROJECTS_JSON__</script>
  <script id="reels-data" type="application/json">__REELS_JSON__</script>
  <script>
    (function () {
      const projects = JSON.parse(document.getElementById("projects-data").textContent || "[]");
      const reels = JSON.parse(document.getElementById("reels-data").textContent || "[]");
      const projectMap = new Map(projects.map((p) => [p.id, p]));

      // ---------- 1. ANIMATED INTRO CURTAIN ----------
      const curtain = document.getElementById("introCurtain");
      const barFill = document.getElementById("introBarFill");
      const percentEl = document.getElementById("introPercent");
      let introTimer = null;
      let introProgress = 0;

      function dismissIntro() {
        if (!curtain || curtain.classList.contains("is-exit")) return;
        clearInterval(introTimer);
        if (barFill) barFill.style.width = "100%";
        if (percentEl) percentEl.textContent = "100%";
        curtain.classList.add("is-exit");
        document.body.classList.remove("intro-lock");
        setTimeout(() => {
          curtain.classList.add("is-done");
        }, 950);
      }

      function playIntro() {
        if (!curtain) return;
        clearInterval(introTimer);
        introProgress = 0;
        curtain.classList.remove("is-done", "is-exit");
        document.body.classList.add("intro-lock");
        if (barFill) barFill.style.width = "0%";
        if (percentEl) percentEl.textContent = "00%";

        introTimer = setInterval(() => {
          introProgress += Math.floor(Math.random() * 11) + 6;
          if (introProgress >= 100) {
            introProgress = 100;
            if (barFill) barFill.style.width = "100%";
            if (percentEl) percentEl.textContent = "100%";
            clearInterval(introTimer);
            setTimeout(dismissIntro, 240);
          } else {
            if (barFill) barFill.style.width = introProgress + "%";
            if (percentEl) percentEl.textContent = String(introProgress).padStart(2, "0") + "%";
          }
        }, 70);
      }

      if (curtain) {
        curtain.addEventListener("click", dismissIntro);
        playIntro();
      }

      const replayBtn = document.getElementById("replayIntroBtn");
      if (replayBtn) {
        replayBtn.addEventListener("click", () => {
          window.scrollTo({ top: 0, behavior: "instant" });
          playIntro();
        });
      }

      // ---------- 2. SCROLL PROGRESS BAR ----------
      const scrollBar = document.getElementById("scrollProgress");
      window.addEventListener("scroll", () => {
        const docH = document.documentElement.scrollHeight - window.innerHeight;
        const pct = docH > 0 ? (window.scrollY / docH) * 100 : 0;
        if (scrollBar) scrollBar.style.width = Math.min(100, Math.max(0, pct)) + "%";
      }, { passive: true });

      // ---------- 3. SCROLL REVEAL ----------
      const revealEls = document.querySelectorAll(".reveal");
      if ("IntersectionObserver" in window) {
        const io = new IntersectionObserver((entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add("in-view");
              io.unobserve(entry.target);
            }
          });
        }, { threshold: 0.1 });
        revealEls.forEach((el) => io.observe(el));
      } else {
        revealEls.forEach((el) => el.classList.add("in-view"));
      }

      // ---------- 4. VIDEO SHOWCASE (MP4 / YOUTUBE / LIVE CANVAS DEMO) ----------
      const videoStage = document.getElementById("videoStage");
      const monitorTitle = document.getElementById("monitorTitle");
      const reelCaption = document.getElementById("reelCaption");
      const reelTabs = document.querySelectorAll(".reel-tab");
      let canvasRaf = null;

      function extractYouTubeId(url) {
        if (!url) return "";
        const m = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([A-Za-z0-9_-]{11})/);
        return m ? m[1] : "";
      }

      function stopCanvasSim() {
        if (canvasRaf) {
          cancelAnimationFrame(canvasRaf);
          canvasRaf = null;
        }
      }

      function startInteractiveSim(canvas, mode) {
        const ctx = canvas.getContext("2d");
        let w = (canvas.width = canvas.clientWidth || 960);
        let h = (canvas.height = canvas.clientHeight || 540);
        let t = 0;

        const particles = Array.from({ length: 85 }, () => ({
          x: Math.random() * w,
          y: h * 0.5 + (Math.random() - 0.5) * 44,
          vx: 3 + Math.random() * 6,
          r: 1.5 + Math.random() * 3,
          hue: Math.random() > 0.35 ? "#F7C948" : "#FF6B4A"
        }));

        function draw() {
          t += 0.03;
          ctx.fillStyle = "#0D101B";
          ctx.fillRect(0, 0, w, h);

          // Blueprint grid
          ctx.strokeStyle = "rgba(27, 77, 255, 0.18)";
          ctx.lineWidth = 1;
          for (let gx = 0; gx < w; gx += 36) {
            ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, h); ctx.stroke();
          }
          for (let gy = 0; gy < h; gy += 36) {
            ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(w, gy); ctx.stroke();
          }

          if (mode === "orbit") {
            const cx = w / 2, cy = h / 2;
            for (let i = 1; i <= 3; i++) {
              ctx.beginPath();
              ctx.strokeStyle = i === 2 ? "rgba(247, 201, 72, 0.45)" : "rgba(44, 200, 148, 0.35)";
              ctx.lineWidth = 2;
              ctx.ellipse(cx, cy, 70 * i, 28 * i, Math.sin(t * 0.3) * 0.25, 0, Math.PI * 2);
              ctx.stroke();
              const ang = t * (1.2 / i) + i * 2;
              const px = cx + Math.cos(ang) * 70 * i;
              const py = cy + Math.sin(ang) * 28 * i;
              ctx.beginPath();
              ctx.fillStyle = i === 1 ? "#FF6B4A" : i === 2 ? "#F7C948" : "#1B4DFF";
              ctx.arc(px, py, 7, 0, Math.PI * 2);
              ctx.fill();
            }
          } else {
            // Nozzle + supersonic plume / ion stream
            const nx = w * 0.28, cy = h * 0.5;
            ctx.strokeStyle = "#FAF6EE";
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(nx - 120, cy - 42);
            ctx.lineTo(nx - 30, cy - 42);
            ctx.lineTo(nx, cy - 18);
            ctx.lineTo(nx + 75, cy - 48);
            ctx.moveTo(nx - 120, cy + 42);
            ctx.lineTo(nx - 30, cy + 42);
            ctx.lineTo(nx, cy + 18);
            ctx.lineTo(nx + 75, cy + 48);
            ctx.stroke();

            // Shock diamonds for shockwave mode
            if (mode === "shockwave") {
              for (let d = 0; d < 4; d++) {
                const dx = nx + 100 + d * 78 + Math.sin(t * 6) * 4;
                ctx.strokeStyle = "rgba(247, 201, 72, 0.65)";
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.moveTo(dx - 24, cy);
                ctx.lineTo(dx, cy - 22 + d * 3);
                ctx.lineTo(dx + 24, cy);
                ctx.lineTo(dx, cy + 22 - d * 3);
                ctx.closePath();
                ctx.stroke();
              }
            }

            particles.forEach((p) => {
              p.x += p.vx * (mode === "shockwave" ? 1.55 : 1.1);
              p.y += Math.sin(t * 5 + p.x * 0.04) * 0.8;
              if (p.x > w + 20) {
                p.x = nx + 55;
                p.y = cy + (Math.random() - 0.5) * 54;
              }
              ctx.beginPath();
              ctx.fillStyle = mode === "thruster" ? "#4DA3FF" : p.hue;
              ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
              ctx.fill();
            });
          }

          // HUD text
          ctx.fillStyle = "rgba(250, 246, 238, 0.8)";
          ctx.font = "700 13px 'JetBrains Mono', monospace";
          ctx.fillText("LIVE INTERACTIVE PREVIEW // MODE: " + mode.toUpperCase(), 20, 30);

          canvasRaf = requestAnimationFrame(draw);
        }
        draw();
      }

      function renderReel(idx) {
        const reel = reels[idx];
        if (!reel || !videoStage) return;
        stopCanvasSim();
        videoStage.innerHTML = "";
        if (monitorTitle) monitorTitle.textContent = "LAB MONITOR // " + (reel.label || "PREVIEW").toUpperCase();
        if (reelCaption) reelCaption.textContent = reel.caption || "";

        const ytId = extractYouTubeId(reel.video_url);
        if (ytId) {
          const iframe = document.createElement("iframe");
          iframe.src = "https://www.youtube.com/embed/" + ytId + "?rel=0";
          iframe.title = reel.label || "Project video";
          iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
          iframe.allowFullscreen = true;
          videoStage.appendChild(iframe);
        } else if (reel.video_url) {
          const video = document.createElement("video");
          video.src = reel.video_url;
          if (reel.poster) video.poster = reel.poster;
          video.controls = true;
          video.playsInline = true;
          video.muted = true;
          video.loop = true;
          videoStage.appendChild(video);
        } else {
          const canvas = document.createElement("canvas");
          videoStage.appendChild(canvas);
          const badge = document.createElement("div");
          badge.className = "sim-hud-badge";
          badge.textContent = "Add your .mp4 or YouTube URL in site_data.json → video_showcase.reels";
          videoStage.appendChild(badge);
          startInteractiveSim(canvas, reel.demo_mode || "thruster");
        }
      }

      reelTabs.forEach((btn) => {
        btn.addEventListener("click", () => {
          reelTabs.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          renderReel(Number(btn.dataset.reelIdx || 0));
        });
      });
      if (reels.length) renderReel(0);

      // ---------- 5. CATEGORY FILTERING ----------
      const filterBtns = document.querySelectorAll(".filter-btn");
      const cards = document.querySelectorAll(".project-card");
      filterBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          const target = btn.dataset.filter;
          filterBtns.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          cards.forEach((card) => {
            card.classList.toggle("hidden", target !== "all" && card.dataset.category !== target);
          });
        });
      });

      // ---------- 6. 3D MOUSE TILT ON PROJECT CARDS ----------
      document.querySelectorAll(".tilt-card").forEach((card) => {
        card.addEventListener("mousemove", (e) => {
          const r = card.getBoundingClientRect();
          const x = (e.clientX - r.left) / r.width - 0.5;
          const y = (e.clientY - r.top) / r.height - 0.5;
          card.style.transform = `perspective(900px) rotateX(${(-y * 6).toFixed(2)}deg) rotateY(${(x * 6).toFixed(2)}deg) translateY(-5px)`;
        });
        card.addEventListener("mouseleave", () => {
          card.style.transform = "";
        });
      });

      // ---------- 7. PROJECT DOSSIER MODAL ----------
      const modal = document.getElementById("dossierModal");
      const modalClose = document.getElementById("modalClose");
      const modalCode = document.getElementById("modalCode");
      const modalStatus = document.getElementById("modalStatus");
      const modalMediaBox = document.getElementById("modalMediaBox");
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

        modalMediaBox.innerHTML = "";
        modalMediaBox.classList.remove("has-media");
        const ytId = extractYouTubeId(p.video_url);
        if (ytId) {
          const ifr = document.createElement("iframe");
          ifr.src = "https://www.youtube.com/embed/" + ytId + "?rel=0";
          ifr.allowFullscreen = true;
          modalMediaBox.appendChild(ifr);
          modalMediaBox.classList.add("has-media");
        } else if (p.video_url) {
          const v = document.createElement("video");
          v.src = p.video_url;
          v.controls = true;
          v.playsInline = true;
          modalMediaBox.appendChild(v);
          modalMediaBox.classList.add("has-media");
        } else if (p.image) {
          const img = document.createElement("img");
          img.src = p.image;
          img.alt = p.title || "";
          img.onerror = () => modalMediaBox.classList.remove("has-media");
          modalMediaBox.appendChild(img);
          modalMediaBox.classList.add("has-media");
        }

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
        modalMediaBox.innerHTML = "";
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

      document.querySelectorAll("[data-jump-project]").forEach((btn) => {
        btn.addEventListener("click", () => openDossier(btn.dataset.jumpProject));
      });

      modalClose.addEventListener("click", closeDossier);
      modal.addEventListener("click", (e) => {
        if (e.target === modal) closeDossier();
      });
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && modal.classList.contains("open")) closeDossier();
      });

      // ---------- 8. COPY EMAIL + TOAST ----------
      const toast = document.getElementById("toast");
      let toastTimer = null;
      function showToast(msg) {
        if (!toast) return;
        toast.textContent = msg;
        toast.classList.add("show");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toast.classList.remove("show"), 2600);
      }

      document.querySelectorAll(".copy-email-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const email = btn.dataset.email || "";
          try {
            await navigator.clipboard.writeText(email);
            showToast("Copied " + email);
          } catch {
            showToast("Email: " + email);
          }
        });
      });

      // ---------- 9. SUBTLE MOUSE PARALLAX ON HERO DOODLES ----------
      const doodles = document.querySelectorAll("[data-parallax]");
      window.addEventListener("mousemove", (e) => {
        const rx = e.clientX / window.innerWidth - 0.5;
        const ry = e.clientY / window.innerHeight - 0.5;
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
    intro = data.get("intro", {})
    hero = data.get("hero", {})
    video = data.get("video_showcase", {})
    caps = data.get("capabilities", {})
    marquee = data.get("love_marquee", {})
    projects = data.get("projects", [])
    footer = data.get("footer", {})

    email = meta.get("email", "")
    brand_mark = meta.get("brand_mark", "aarav.")
    intro_brand = intro.get("brand_name", brand_mark)
    kinetic_text = hero.get("kinetic_ribbon", "")

    replacements = {
        "__SITE_TITLE__": esc(meta.get("site_title", "Portfolio")),
        "__BRAND_MARK__": esc(brand_mark),
        "__STATUS_BADGE__": esc(meta.get("status_badge", "")),
        "__LOCATION__": esc(meta.get("location", "")),
        "__EMAIL__": esc(email),
        "__INTRO_BADGE__": esc(intro.get("badge", "PORTFOLIO")),
        "__INTRO_BRAND_PLAIN__": esc(intro_brand),
        "__INTRO_LETTERS__": build_intro_letters(intro_brand),
        "__INTRO_TAGLINE__": esc(intro.get("tagline", "")),
        "__HERO_EYEBROW__": esc(hero.get("eyebrow", "")),
        "__HERO_LINE_1__": esc(hero.get("headline_line_1", "")),
        "__HERO_ITALIC__": esc(hero.get("headline_italic", "")),
        "__HERO_LINE_2__": esc(hero.get("headline_line_2", "")),
        "__KINETIC_PLAIN__": esc(kinetic_text),
        "__KINETIC_RIBBON__": build_kinetic_letters(kinetic_text),
        "__HERO_SUBTEXT__": esc(hero.get("subtext", "")),
        "__HERO_STICKERS__": build_stickers(hero.get("stickers", [])),
        "__HERO_MINI_CARDS__": build_hero_mini_cards(projects),
        "__VIDEO_KICKER__": esc(video.get("kicker", "PROJECT PREVIEWS")),
        "__VIDEO_TITLE_PREFIX__": esc(video.get("title_prefix", "Watch")),
        "__VIDEO_TITLE_ITALIC__": esc(video.get("title_italic", "in action")),
        "__VIDEO_SUBTITLE__": esc(video.get("subtitle", "")),
        "__REEL_TABS__": build_reel_tabs(video.get("reels", [])),
        "__CAP_KICKER__": esc(caps.get("kicker", "")),
        "__CAP_TITLE_PREFIX__": esc(caps.get("title_prefix", "")),
        "__CAP_TITLE_ITALIC__": esc(caps.get("title_italic", "")),
        "__CAP_CARDS__": build_capability_cards(caps.get("cards", [])),
        "__MARQUEE_KICKER__": esc(marquee.get("kicker", "BUILT AROUND WHAT I LOVE")),
        "__MARQUEE_ROW_1__": build_love_marquee_row(marquee.get("row_1", []), reverse=False),
        "__MARQUEE_ROW_2__": build_love_marquee_row(marquee.get("row_2", []), reverse=True),
        "__FILTER_BUTTONS__": build_filter_buttons(projects),
        "__PROJECT_CARDS__": build_project_cards(projects),
        "__FOOTER_EYEBROW__": esc(footer.get("eyebrow", "")),
        "__FOOTER_HEADLINE__": esc(footer.get("headline", "")),
        "__FOOTER_SUBTEXT__": esc(footer.get("subtext", "")),
        "__FOOTER_LINKS__": build_footer_links(footer.get("links", []), email),
        "__FOOTER_CREDIT__": esc(footer.get("credit", "")),
        "__PROJECTS_JSON__": safe_json_embed(projects),
        "__REELS_JSON__": safe_json_embed(video.get("reels", [])),
    }

    output = HTML_TEMPLATE
    for token, value in replacements.items():
        output = output.replace(token, value)

    OUTPUT_HTML.write_text(output, encoding="utf-8")
    NOJEKYLL_FILE.touch(exist_ok=True)
    print(f"Built {OUTPUT_HTML.name} with {len(projects)} projects and {len(video.get('reels', []))} video reels.")


if __name__ == "__main__":
    main()
