from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).parent
data = json.loads((ROOT / "site_data.json").read_text(encoding="utf-8"))

meta_html = "\n".join(
    f"""        <div class="meta-row">
          <span class="meta-key">{escape(item["key"])}</span>
          <span class="meta-val">{escape(item["val"])}</span>
        </div>"""
    for item in data["meta"]
)

entries_blocks = []
for item in data["entries"]:
    paras = "\n".join(f"          <p>{escape(p)}</p>" for p in item["paragraphs"])
    formula_block = (
        f'\n          <div class="eq-strip">{escape(item["formula"])}</div>'
        if item.get("formula")
        else ""
    )
    specs_html = "\n".join(
        f"""          <div class="spec-item">
            <div class="spec-k">{escape(s["k"])}</div>
            <div class="spec-v">{escape(s["v"])}</div>
          </div>"""
        for s in item["specs"]
    )
    entries_blocks.append(
        f"""      <article class="entry" data-category="{escape(item["category"])}">
        <div class="reg-col">
          <div class="reg-id">{escape(item["reg"])}</div>
          <div>{escape(item["tagLine"])}</div>
        </div>
        <div class="body-col">
          <h2>{escape(item["title"])}</h2>
{paras}{formula_block}
        </div>
        <aside class="spec-box">
{specs_html}
        </aside>
      </article>"""
    )

entries_html = "\n\n".join(entries_blocks)

matrix_html = "\n".join(
    f"""            <tr>
              <td>{escape(row["param"])}</td>
              <td>{escape(row["p1"])}</td>
              <td>{escape(row["p2"])}</td>
              <td>{escape(row["why"])}</td>
            </tr>"""
    for row in data["matrix"]
)

pdfs_html = "\n".join(
    f"""        <article class="pdf-card">
          <div class="reg-id">{escape(pdf["code"])}</div>
          <h3>{escape(pdf["filename"])}</h3>
          <p>{escape(pdf["desc"])}</p>
          <div class="hero-links">
            <a class="btn-link" href="./{escape(pdf["filename"])}" target="_blank" rel="noopener noreferrer">Open PDF</a>
            <a class="btn-link" href="./{escape(pdf["filename"])}" download>Download</a>
          </div>
        </article>"""
    for pdf in data["pdfs"]
)

total_str = f"{len(data['entries']):02d}"

html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escape(data["name"])} — Dossier AKT-2026</title>
  <meta name="description" content="{escape(data["summary"])}" />
  <style>
    :root {{
      --paper: #f7f4ed;
      --paper-2: #efeae0;
      --ink: #16181c;
      --muted: #525866;
      --rule: #d6d0c4;
      --rule-strong: #1c1f24;
      --accent: #b8291e;
      --grid-line: rgba(22, 24, 28, 0.045);
      --max: 1120px;
      --serif: "Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif;
      --sans: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      font-family: var(--sans);
      background-color: var(--paper);
      background-image:
        linear-gradient(var(--grid-line) 1px, transparent 1px),
        linear-gradient(90deg, var(--grid-line) 1px, transparent 1px);
      background-size: 32px 32px;
      color: var(--ink);
      line-height: 1.62;
    }}
    a {{ color: var(--ink); text-decoration: underline; text-underline-offset: 3px; }}
    a:hover {{ color: var(--accent); }}
    .wrap {{ max-width: var(--max); margin: 0 auto; padding: 20px 24px 88px; }}
    .topbar {{
      display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap;
      font-family: var(--mono); font-size: 0.76rem; letter-spacing: 0.06em; text-transform: uppercase;
      padding: 12px 0 14px; border-bottom: 2px solid var(--rule-strong);
    }}
    .topbar-left, .topbar-right {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
    .sq-dot {{ width: 9px; height: 9px; background: var(--accent); display: inline-block; }}
    .coord-box {{ background: var(--paper-2); border: 1px solid var(--rule); padding: 2px 8px; }}
    .masthead {{
      display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr); gap: 36px;
      padding: 36px 0 32px; border-bottom: 2px solid var(--rule-strong); align-items: start;
    }}
    .hero-title {{
      font-family: var(--serif); font-size: clamp(2.8rem, 6.2vw, 4.6rem); font-weight: 500;
      line-height: 0.98; letter-spacing: -0.025em; margin-bottom: 20px;
    }}
    .hero-summary {{ font-size: 1.02rem; color: var(--muted); max-width: 58ch; margin-bottom: 20px; }}
    .hero-links {{ display: flex; flex-wrap: wrap; gap: 10px; font-family: var(--mono); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; }}
    .btn-link {{ display: inline-block; padding: 7px 12px; border: 1px solid var(--rule-strong); background: var(--paper); text-decoration: none; }}
    .btn-link:hover {{ background: var(--rule-strong); color: var(--paper); }}
    .meta-rail {{ border-left: 2px solid var(--rule-strong); padding-left: 24px; }}
    .meta-row {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding: 11px 0; border-bottom: 1px solid var(--rule); font-size: 0.9rem; }}
    .meta-row:last-child {{ border-bottom: none; }}
    .meta-key {{ font-family: var(--mono); font-size: 0.74rem; letter-spacing: 0.07em; text-transform: uppercase; color: var(--muted); }}
    .meta-val {{ font-weight: 600; text-align: right; }}
    .filter-bar {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; padding: 18px 0; border-bottom: 1px solid var(--rule); }}
    .filter-buttons {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .filter-btn {{
      font-family: var(--mono); font-size: 0.76rem; letter-spacing: 0.06em; text-transform: uppercase;
      padding: 8px 14px; border: 1px solid var(--rule-strong); background: transparent; color: var(--ink); cursor: pointer;
    }}
    .filter-btn.active {{ background: var(--rule-strong); color: var(--paper); }}
    .index-count {{ font-family: var(--mono); font-size: 0.76rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }}
    .entry {{
      display: grid; grid-template-columns: 150px minmax(0, 1.45fr) minmax(240px, 0.85fr);
      gap: 28px; padding: 34px 0; border-bottom: 1px solid var(--rule); align-items: start;
    }}
    .entry.hidden {{ display: none; }}
    .reg-col {{ font-family: var(--mono); font-size: 0.76rem; letter-spacing: 0.05em; text-transform: uppercase; color: var(--muted); }}
    .reg-id {{ font-weight: 700; font-size: 0.86rem; color: var(--accent); margin-bottom: 6px; }}
    .body-col h2 {{ font-family: var(--serif); font-size: clamp(1.55rem, 2.8vw, 2.1rem); font-weight: 500; line-height: 1.15; margin-bottom: 12px; }}
    .body-col p {{ color: var(--muted); font-size: 0.96rem; margin-bottom: 12px; }}
    .eq-strip {{ font-family: var(--mono); font-size: 0.82rem; background: var(--paper-2); border-left: 3px solid var(--accent); padding: 9px 12px; margin-top: 8px; overflow-x: auto; }}
    .spec-box {{ background: var(--paper-2); border: 1px solid var(--rule); padding: 16px 18px; }}
    .spec-item {{ padding: 8px 0; border-bottom: 1px solid var(--rule); }}
    .spec-item:last-child {{ border-bottom: none; padding-bottom: 0; }}
    .spec-item:first-child {{ padding-top: 0; }}
    .spec-k {{ font-family: var(--mono); font-size: 0.7rem; letter-spacing: 0.07em; text-transform: uppercase; color: var(--muted); margin-bottom: 2px; }}
    .spec-v {{ font-family: var(--mono); font-size: 0.84rem; font-weight: 600; }}
    .sub-section {{ padding: 40px 0 8px; }}
    .sub-head {{ font-family: var(--mono); font-size: 0.78rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); margin-bottom: 8px; }}
    .sub-title {{ font-family: var(--serif); font-size: 1.75rem; font-weight: 500; margin-bottom: 16px; }}
    .table-scroll {{ overflow-x: auto; border: 1px solid var(--rule-strong); background: var(--paper); margin-bottom: 28px; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 680px; font-size: 0.9rem; }}
    th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid var(--rule); vertical-align: top; }}
    th {{ font-family: var(--mono); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; background: var(--paper-2); border-bottom: 1px solid var(--rule-strong); }}
    tr:last-child td {{ border-bottom: none; }}
    td:first-child {{ font-family: var(--mono); font-size: 0.82rem; font-weight: 600; }}
    td {{ color: var(--muted); }}
    .pdf-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 18px; }}
    .pdf-card {{ background: var(--paper); border: 1px solid var(--rule-strong); padding: 20px; }}
    .pdf-card h3 {{ font-family: var(--mono); font-size: 0.92rem; margin: 8px 0; }}
    .pdf-card p {{ font-size: 0.92rem; color: var(--muted); margin-bottom: 14px; }}
    footer {{
      margin-top: 56px; padding-top: 18px; border-top: 2px solid var(--rule-strong);
      display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;
      font-family: var(--mono); font-size: 0.75rem; color: var(--muted);
    }}
    @media (max-width: 860px) {{
      .masthead {{ grid-template-columns: 1fr; }}
      .meta-rail {{ border-left: none; border-top: 1px solid var(--rule); padding-left: 0; padding-top: 16px; }}
      .entry {{ grid-template-columns: 1fr; gap: 14px; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="topbar">
      <div class="topbar-left">
        <span class="sq-dot" aria-hidden="true"></span>
        <span>{escape(data["dossierCode"])}</span>
      </div>
      <div class="topbar-right">
        <span>{escape(data["locationText"])}</span>
        <span>|</span>
        <span class="coord-box">{escape(data["coordinates"])}</span>
      </div>
    </div>

    <header class="masthead">
      <div>
        <h1 class="hero-title">Aarav Kumar<br />Tripathy</h1>
        <p class="hero-summary">{escape(data["summary"])}</p>
        <div class="hero-links">
          <a class="btn-link" href="#matrix">Spec Matrix</a>
          <a class="btn-link" href="#pdfs">Proposal PDFs</a>
          <a class="btn-link" href="https://github.com/{escape(data["handle"])}" target="_blank" rel="noopener noreferrer">GitHub (@{escape(data["handle"])})</a>
        </div>
      </div>
      <aside class="meta-rail">
{meta_html}
      </aside>
    </header>

    <div class="filter-bar">
      <div class="filter-buttons" role="group" aria-label="Filter indexed records">
        <button class="filter-btn active" data-filter="all">ALL ({total_str})</button>
        <button class="filter-btn" data-filter="propulsion">PROPULSION &amp; MHD</button>
        <button class="filter-btn" data-filter="aero">AERO &amp; COSMOLOGY</button>
        <button class="filter-btn" data-filter="software">SOFTWARE &amp; BUILDS</button>
      </div>
      <div class="index-count" id="indexCount">SHOWING {total_str} INDEXED RECORDS</div>
    </div>

    <main id="records">
{entries_html}
    </main>

    <section class="sub-section" id="matrix">
      <div class="sub-head">07 // Comparative Specification Matrix</div>
      <h2 class="sub-title">Phase I (Mach 3) vs. Phase II (Mach 32)</h2>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Parameter</th>
              <th>Phase I Prototype</th>
              <th>Phase II Strategic Concept</th>
              <th>Physics &amp; Aero Justification</th>
            </tr>
          </thead>
          <tbody>
{matrix_html}
          </tbody>
        </table>
      </div>
    </section>

    <section class="sub-section" id="pdfs">
      <div class="sub-head">08 // Attached Technical Documents</div>
      <h2 class="sub-title">Proposal PDFs in Repository Root</h2>
      <div class="pdf-grid">
{pdfs_html}
      </div>
    </section>

    <footer>
      <span>DOSSIER AKT-2026 // AARAV KUMAR TRIPATHY (@AARAVTRI)</span>
      <span>{escape(data["coordinates"])} // CONCEPTUAL RESEARCH (TRL 1–2)</span>
    </footer>
  </div>

  <script>
    (function () {{
      const buttons = document.querySelectorAll(".filter-btn");
      const entries = document.querySelectorAll(".entry");
      const counter = document.getElementById("indexCount");

      buttons.forEach((btn) => {{
        btn.addEventListener("click", () => {{
          const filter = btn.getAttribute("data-filter");
          buttons.forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");

          let visible = 0;
          entries.forEach((entry) => {{
            const match = filter === "all" || entry.getAttribute("data-category") === filter;
            entry.classList.toggle("hidden", !match);
            if (match) visible += 1;
          }});

          counter.textContent = `SHOWING ${{String(visible).padStart(2, "0")}} INDEXED RECORDS`;
        }});
      }});
    }})();
  </script>
</body>
</html>
"""

(ROOT / "index.html").write_text(html_out, encoding="utf-8")
print(f"Built index.html with {len(data['entries'])} entries.")
