#!/usr/bin/env python3
"""Generate the academic SRS-style project report as a .docx file."""

import os, tempfile
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import cairosvg
from docx.enum.style import WD_STYLE_TYPE

OUTPUT = os.path.join(os.path.dirname(__file__), "..", "docs", "Bangla_News_Aggregator_SRS_Report.docx")

# ── SVG Diagrams ──────────────────────────────────────────────

SYSTEM_ARCH_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 340" width="800" height="340">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,0 L10,5 L0,10 Z" fill="#4b5563"/>
    </marker>
  </defs>
  <rect x="10" y="20" width="180" height="120" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="100" y="50" text-anchor="middle" font-size="13" font-weight="bold" fill="#1e40af">RSS Feeds (3)</text>
  <text x="100" y="72" text-anchor="middle" font-size="10" fill="#3b82f6">Prothom Alo</text>
  <text x="100" y="90" text-anchor="middle" font-size="10" fill="#3b82f6">Jago News24</text>
  <text x="100" y="108" text-anchor="middle" font-size="10" fill="#3b82f6">Ittefaq</text>
  <text x="100" y="130" text-anchor="middle" font-size="9" fill="#6b7280">RSS/XML over HTTPS</text>

  <line x1="190" y1="75" x2="270" y2="75" stroke="#4b5563" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="275" y="20" width="190" height="120" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="370" y="50" text-anchor="middle" font-size="13" font-weight="bold" fill="#92400e">ingest.py</text>
  <text x="370" y="70" text-anchor="middle" font-size="10" fill="#b45309">Per-source fetch</text>
  <text x="370" y="88" text-anchor="middle" font-size="10" fill="#b45309">URL-based dedup</text>
  <text x="370" y="106" text-anchor="middle" font-size="10" fill="#b45309">Isolated error handling</text>
  <text x="370" y="128" text-anchor="middle" font-size="9" fill="#6b7280">feedparser + logging</text>

  <line x1="465" y1="55" x2="560" y2="55" stroke="#4b5563" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="465" y1="95" x2="560" y2="95" stroke="#4b5563" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="565" y="10" width="100" height="50" rx="8" fill="#d1fae5" stroke="#059669" stroke-width="2"/>
  <text x="615" y="32" text-anchor="middle" font-size="11" font-weight="bold" fill="#065f46">SQLite DB</text>
  <text x="615" y="50" text-anchor="middle" font-size="9" fill="#6b7280">articles table</text>

  <rect x="565" y="70" width="100" height="50" rx="8" fill="#f3f4f6" stroke="#6b7280" stroke-width="2"/>
  <text x="615" y="92" text-anchor="middle" font-size="10" fill="#4b5563">runs.log</text>
  <text x="615" y="108" text-anchor="middle" font-size="9" fill="#6b7280">pipe-delimited</text>

  <line x1="665" y1="35" x2="740" y2="35" stroke="#4b5563" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="10" y="170" width="250" height="65" rx="8" fill="#fce7f3" stroke="#db2777" stroke-width="2"/>
  <text x="135" y="196" text-anchor="middle" font-size="13" font-weight="bold" fill="#9d174d">cluster.py</text>
  <text x="135" y="216" text-anchor="middle" font-size="10" fill="#be185d">E5-small embeddings</text>
  <text x="135" y="232" text-anchor="middle" font-size="9" fill="#6b7280">seed-based, threshold 0.86</text>

  <line x1="135" y1="170" x2="135" y2="140" stroke="#4b5563" stroke-width="1.5" stroke-dasharray="4,3"/>
  <line x1="615" y1="120" x2="135" y2="140" stroke="#4b5563" stroke-width="1.5" stroke-dasharray="4,3"/>

  <line x1="260" y1="202" x2="340" y2="202" stroke="#4b5563" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="345" y="170" width="230" height="65" rx="8" fill="#ede9fe" stroke="#7c3aed" stroke-width="2"/>
  <text x="460" y="196" text-anchor="middle" font-size="13" font-weight="bold" fill="#5b21b6">Flask Web UI</text>
  <text x="460" y="216" text-anchor="middle" font-size="10" fill="#7c3aed">/  /grouped  /health  /article/:id</text>
  <text x="460" y="232" text-anchor="middle" font-size="9" fill="#6b7280">English chrome, Bangla content</text>

  <rect x="585" y="160" width="200" height="80" rx="8" fill="#fff" stroke="#d1d5db" stroke-width="1.5"/>
  <text x="685" y="184" text-anchor="middle" font-size="11" font-weight="bold" fill="#1a1a2e">Client Browser</text>
  <text x="685" y="202" text-anchor="middle" font-size="9" fill="#6b7280">nginx :80 → gunicorn :8000</text>
  <text x="685" y="220" text-anchor="middle" font-size="9" fill="#6b7280">SVG icons, glass effects</text>
  <text x="685" y="236" text-anchor="middle" font-size="9" fill="#6b7280">relative timestamps (JS)</text>

  <rect x="10" y="260" width="780" height="65" rx="6" fill="#f9fafb" stroke="#e5e7eb" stroke-width="1"/>
  <text x="400" y="285" text-anchor="middle" font-size="10" fill="#6b7280">Scheduled by cron every 30 min on EC2 · Deployed via GitHub Actions on push · Provisioned by Terraform</text>
  <text x="400" y="305" text-anchor="middle" font-size="10" fill="#6b7280">EC2 t3.small · Ubuntu 22.04 · nginx + gunicorn + systemd · E5 model cached (~500MB) · SQLite on EBS</text>
</svg>"""

DEPLOY_ARCH_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 360" width="780" height="360">
  <defs>
    <marker id="arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,0 L10,5 L0,10 Z" fill="#4b5563"/>
    </marker>
  </defs>

  <!-- Developer -->
  <rect x="300" y="5" width="180" height="45" rx="8" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="390" y="22" text-anchor="middle" font-size="12" font-weight="bold" fill="#1e40af">Developer</text>
  <text x="390" y="40" text-anchor="middle" font-size="9" fill="#3b82f6">git push origin master</text>
  <line x1="390" y1="50" x2="390" y2="80" stroke="#2563eb" stroke-width="2" marker-end="url(#arr2)"/>

  <!-- GitHub -->
  <rect x="300" y="85" width="180" height="45" rx="8" fill="#f3f4f6" stroke="#4b5563" stroke-width="2"/>
  <text x="390" y="102" text-anchor="middle" font-size="12" font-weight="bold" fill="#1a1a2e">GitHub</text>
  <text x="390" y="120" text-anchor="middle" font-size="9" fill="#6b7280">Repository + Actions CI/CD</text>
  <line x1="390" y1="130" x2="390" y2="160" stroke="#4b5563" stroke-width="2" marker-end="url(#arr2)"/>

  <!-- GH Actions -->
  <rect x="270" y="165" width="240" height="55" rx="8" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="390" y="185" text-anchor="middle" font-size="12" font-weight="bold" fill="#92400e">GitHub Actions (deploy.yml)</text>
  <text x="390" y="203" text-anchor="middle" font-size="9" fill="#b45309">SSH → git pull → pip install</text>
  <text x="390" y="218" text-anchor="middle" font-size="9" fill="#b45309">→ systemctl restart bangla-news</text>
  <line x1="390" y1="220" x2="390" y2="255" stroke="#d97706" stroke-width="2" marker-end="url(#arr2)"/>

  <!-- EC2 Box -->
  <rect x="40" y="260" width="700" height="95" rx="10" fill="#f0fdf4" stroke="#059669" stroke-width="2"/>
  <text x="390" y="282" text-anchor="middle" font-size="13" font-weight="bold" fill="#065f46">AWS EC2 Instance (t3.small · Ubuntu 22.04 · EBS 20GB)</text>

  <rect x="60" y="295" width="160" height="50" rx="6" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="140" y="315" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">nginx :80</text>
  <text x="140" y="332" text-anchor="middle" font-size="8" fill="#6b7280">reverse proxy</text>

  <rect x="240" y="295" width="160" height="50" rx="6" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="320" y="315" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">gunicorn :8000</text>
  <text x="320" y="332" text-anchor="middle" font-size="8" fill="#6b7280">Flask app (3 workers)</text>

  <rect x="420" y="295" width="120" height="50" rx="6" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="480" y="315" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">cron</text>
  <text x="480" y="332" text-anchor="middle" font-size="8" fill="#6b7280">ingest every 30min</text>

  <rect x="560" y="295" width="160" height="50" rx="6" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="640" y="315" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">/data</text>
  <text x="640" y="332" text-anchor="middle" font-size="8" fill="#6b7280">articles.db + runs.log</text>

  <!-- Terraform -->
  <rect x="40" y="5" width="180" height="45" rx="8" fill="#ede9fe" stroke="#7c3aed" stroke-width="2"/>
  <text x="130" y="22" text-anchor="middle" font-size="12" font-weight="bold" fill="#5b21b6">Terraform</text>
  <text x="130" y="40" text-anchor="middle" font-size="9" fill="#7c3aed">Provisions all AWS infra</text>
  <line x1="130" y1="50" x2="130" y2="260" stroke="#7c3aed" stroke-width="2" stroke-dasharray="6,4"/>
  <line x1="130" y1="260" x2="40" y2="260" stroke="#7c3aed" stroke-width="2"/>

  <!-- Network detail -->
  <rect x="40" y="0" width="700" height="0" rx="0" fill="none" stroke="none"/>
</svg>"""

CLUSTER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 240" width="700" height="240">
  <defs>
    <marker id="arr3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
      <path d="M0,0 L10,5 L0,10 Z" fill="#4b5563"/>
    </marker>
  </defs>

  <!-- Articles -->
  <rect x="10" y="20" width="140" height="50" rx="6" fill="#f3f4f6" stroke="#6b7280" stroke-width="1.5"/>
  <text x="80" y="42" text-anchor="middle" font-size="10" fill="#1a1a2e">Article texts</text>
  <text x="80" y="58" text-anchor="middle" font-size="9" fill="#6b7280">title + summary</text>
  <line x1="150" y1="45" x2="190" y2="45" stroke="#4b5563" stroke-width="2" marker-end="url(#arr3)"/>

  <!-- E5 Model -->
  <rect x="195" y="15" width="170" height="60" rx="6" fill="#dbeafe" stroke="#2563eb" stroke-width="2"/>
  <text x="280" y="38" text-anchor="middle" font-size="11" font-weight="bold" fill="#1e40af">E5-small Model</text>
  <text x="280" y="55" text-anchor="middle" font-size="9" fill="#3b82f6">multilingual embeddings</text>
  <text x="280" y="70" text-anchor="middle" font-size="8" fill="#6b7280">118M params · ~500MB</text>
  <line x1="365" y1="45" x2="410" y2="45" stroke="#4b5563" stroke-width="2" marker-end="url(#arr3)"/>

  <!-- Vectors -->
  <rect x="415" y="15" width="140" height="60" rx="6" fill="#fef3c7" stroke="#d97706" stroke-width="2"/>
  <text x="485" y="38" text-anchor="middle" font-size="10" font-weight="bold" fill="#92400e">Embedding Vectors</text>
  <text x="485" y="55" text-anchor="middle" font-size="9" fill="#b45309">384-dim float arrays</text>
  <text x="485" y="70" text-anchor="middle" font-size="8" fill="#6b7280">cosine similarity</text>
  <line x1="555" y1="45" x2="600" y2="45" stroke="#4b5563" stroke-width="2" marker-end="url(#arr3)"/>

  <!-- Clustering -->
  <rect x="10" y="110" width="680" height="120" rx="8" fill="#f0fdf4" stroke="#059669" stroke-width="2"/>
  <text x="350" y="135" text-anchor="middle" font-size="12" font-weight="bold" fill="#065f46">Seed-Based Single-Pass Greedy Clustering</text>

  <rect x="25" y="150" width="200" height="65" rx="5" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="125" y="172" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">Compare Against Seeds</text>
  <text x="125" y="190" text-anchor="middle" font-size="9" fill="#6b7280">Each cluster stores its first</text>
  <text x="125" y="206" text-anchor="middle" font-size="9" fill="#6b7280">article's embedding as the seed</text>

  <rect x="250" y="150" width="200" height="65" rx="5" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="350" y="172" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">Cosine Similarity ≥ 0.86?</text>
  <text x="350" y="190" text-anchor="middle" font-size="9" fill="#6b7280">Yes → join existing cluster</text>
  <text x="350" y="206" text-anchor="middle" font-size="9" fill="#6b7280">No → create new cluster</text>

  <rect x="475" y="150" width="200" height="65" rx="5" fill="#fff" stroke="#d1d5db" stroke-width="1"/>
  <text x="575" y="172" text-anchor="middle" font-size="10" font-weight="bold" fill="#1a1a2e">Prevents Drift</text>
  <text x="575" y="190" text-anchor="middle" font-size="9" fill="#6b7280">Seed stays fixed — centroid</text>
  <text x="575" y="206" text-anchor="middle" font-size="9" fill="#6b7280">drift cannot pull in noise</text>

  <!-- Model selection note -->
  <rect x="10" y="85" width="680" height="20" rx="3" fill="#f9fafb" stroke="none"/>
  <text x="350" y="99" text-anchor="middle" font-size="8" fill="#9ca3af">Model tested: TF-IDF (noisy) · MiniLM-L12 (no Bangla separation) · distiluse (everything ~0.99) · E5-small ✓ (usable gap at 0.86)</text>
</svg>"""

# ── Document Builder ────────────────────────────────────────

doc = Document()

# Page setup
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.15

# Heading styles
for level, size in [(1, 16), (2, 13), (3, 11.5)]:
    h = doc.styles[f"Heading {level}"]
    h.font.size = Pt(size)
    h.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

def add_heading(text, level=1):
    doc.add_heading(text, level=level)

def add_para(text, bold=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    return p

def add_bullet(text):
    doc.add_paragraph(text, style="List Bullet")

def add_table(headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            table.rows[r + 1].cells[c].text = str(val)
    doc.add_paragraph()

def add_svg(svg_str, width_inches=5.8):
    """Convert SVG to PNG via cairosvg and embed in document."""
    with tempfile.NamedTemporaryFile(suffix=".svg", delete=False) as f_svg:
        f_svg.write(svg_str.encode("utf-8"))
        f_svg.flush()
        svg_path = f_svg.name

    png_path = svg_path + ".png"
    cairosvg.svg2png(url=svg_path, write_to=png_path)

    doc.add_picture(png_path, width=Inches(width_inches))
    os.unlink(svg_path)
    os.unlink(png_path)

    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ── Title Page ──────────────────────────────────────────────

doc.add_paragraph()
doc.add_paragraph()
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Bangla News Aggregator")
run.bold = True
run.font.size = Pt(26)
run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("Software Requirements Specification\n& Project Report")
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x6b, 0x72, 0x80)

doc.add_paragraph()
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run("Lab Project — CSE Thesis Track\n").font.size = Pt(11)
meta.add_run("July 2026\n").font.size = Pt(11)
meta.add_run("Python · SQLite · Flask · E5 Embeddings · AWS EC2 · Terraform").font.size = Pt(10)

doc.add_page_break()

# ── 1. Introduction ─────────────────────────────────────────

add_heading("1. Introduction", 1)

add_para("The Bangla News Aggregator is a web-based system that automatically collects, stores, "
         "clusters, and displays news articles from multiple Bangladeshi news sources. It addresses "
         "the fragmentation of the Bangla-language online news ecosystem by pulling articles from "
         "disparate RSS feeds, identifying when different outlets are covering the same event, and "
         "presenting them side by side in a unified interface.")

add_para("The system is designed as a self-contained, deployable application that runs on a cloud "
         "instance with zero manual intervention after initial provisioning. News ingestion and "
         "clustering run on a recurring schedule, and the web interface updates automatically as "
         "new articles arrive.")

add_heading("1.1 Scope", 2)
add_para("This project is scoped as a lab demonstration — a working, demoable slice of a larger "
         "thesis concept. The core objective is to prove that automated cross-source news clustering "
         "for Bangla-language content is feasible using off-the-shelf multilingual embedding models "
         "and lightweight infrastructure.")

add_heading("1.2 Key Features", 2)
add_bullet("Automated ingestion from 3 Bangla RSS feeds (Prothom Alo, Jago News24, Ittefaq)")
add_bullet("URL-based deduplication in SQLite")
add_bullet("Semantic clustering via multilingual sentence embeddings (E5-small model)")
add_bullet("Cross-source grouped view — same event, multiple outlets side by side")
add_bullet("Category-based filtering using native RSS categories")
add_bullet("Scheduled ingestion every 30 minutes via cron")
add_bullet("CI/CD pipeline: GitHub Actions deploys to AWS EC2 on every push")
add_bullet("Infrastructure-as-Code via Terraform (VPC, EC2, EIP, security groups)")
add_bullet("Run logging with a health dashboard")
add_bullet("Responsive, modern web UI with English chrome and Bangla content")

# ── 2. Problem Statement ────────────────────────────────────

add_heading("2. Problem Statement", 1)

add_para("Bangladesh has a vibrant online news ecosystem with dozens of Bangla-language outlets. "
         "However, readers face several challenges:")

add_bullet("Fragmentation: The same event is reported by multiple outlets, but there is no easy way "
           "to see all coverage side by side. A reader must manually visit each site.")
add_bullet("Language barrier for NLP tools: Most off-the-shelf NLP models are trained primarily on "
           "English and high-resource languages. Bangla-language news clustering presents unique "
           "challenges due to limited training data in multilingual models.")
add_bullet("Infrastructure complexity: Small-scale academic projects often remain on a developer's "
           "laptop. Making the system run autonomously on cloud infrastructure requires solving "
           "deployment, scheduling, and persistence challenges.")
add_bullet("Data quality variance: RSS feeds vary in quality — some provide rich metadata (categories, "
           "timestamps), while others provide only titles and links. The system must handle these "
           "gaps gracefully.")

add_para("This project addresses these challenges by building an end-to-end pipeline: automated "
         "RSS ingestion, semantic clustering using the best available multilingual model, a polished "
         "web interface, and a fully automated cloud deployment.")

# ── 3. System Architecture ──────────────────────────────────

add_heading("3. System Architecture", 1)

add_para("The system follows a layered architecture with clear separation between data ingestion, "
         "processing, storage, and presentation layers.", bold=True)

add_heading("3.1 Architectural Diagram", 2)
add_svg(SYSTEM_ARCH_SVG)
add_para("Figure 1: System architecture — data flow from RSS feeds through ingestion, storage, "
         "clustering, and web presentation.", bold=False)

add_heading("3.2 Component Descriptions", 2)

add_table(
    ["Component", "Technology", "Responsibility"],
    [
        ["RSS Ingestion", "Python + feedparser", "Fetch and parse RSS/XML from 3 sources; normalize fields; isolate failures per source"],
        ["Database", "SQLite", "Store articles with URL-based dedup; schema: id, source, title, summary, url, published_at, category, cluster_id"],
        ["Clustering Engine", "Python + E5-small + sentence-transformers", "Generate 384-dim embeddings; seed-based greedy clustering at cosine threshold 0.86"],
        ["Web Server", "nginx", "Reverse proxy on port 80; serves /static/ directly; proxies API requests to gunicorn"],
        ["Application Server", "gunicorn + Flask", "3 WSGI workers; routes: /, /grouped, /health, /article/:id"],
        ["Frontend", "HTML + CSS + vanilla JS", "English-chrome UI with SVG icons; card-based responsive layout; glass-blur header; relative timestamps"],
        ["Scheduler", "cron (EC2)", "Runs python ingest.py && python cluster.py every 30 minutes"],
        ["CI/CD", "GitHub Actions", "On push to master: SSH into EC2, git pull, pip install, restart gunicorn"],
        ["Infrastructure", "Terraform", "Provisions VPC, public subnet, IGW, security group, EC2, Elastic IP"],
        ["Logging", "Python logging + text file", "Pipe-delimited runs.log; health dashboard at /health"],
    ]
)

add_heading("3.3 Data Model", 2)
add_para("The articles table is the sole persistent data structure:")
add_table(
    ["Column", "Type", "Constraint", "Description"],
    [
        ["id", "INTEGER", "PRIMARY KEY AUTOINCREMENT", "Unique article identifier"],
        ["source", "TEXT", "NOT NULL", "News outlet name (e.g., 'Prothom Alo')"],
        ["title", "TEXT", "NOT NULL", "Article headline in Bangla UTF-8"],
        ["summary", "TEXT", "", "RSS description/snippet, HTML tags stripped"],
        ["url", "TEXT", "NOT NULL UNIQUE", "Canonical URL; used for deduplication"],
        ["published_at", "TEXT", "", "ISO 8601 datetime from RSS pubDate"],
        ["category", "TEXT", "", "RSS category tag (empty for Jago News24)"],
        ["cluster_id", "INTEGER", "", "Assigned by cluster.py; NULL if unclustered"],
    ]
)

# ── 4. Code Logic and Main Functions ────────────────────────

add_heading("4. Code Logic and Main Functions", 1)

add_heading("4.1 config.py — Central Configuration", 2)
add_para("All operational parameters are defined here. Every path and setting supports environment "
         "variable overrides (BNEWS_DB_PATH, BNEWS_LOG_FILE, BNEWS_MODEL, BNEWS_THRESHOLD), enabling "
         "the same code to run in local development and on EC2 without modification. The SOURCES "
         "dictionary maps source keys to display names and RSS URLs.")

add_heading("4.2 db.py — Database Layer", 2)
add_para("All SQLite operations are encapsulated in this module. Key functions:")
add_table(
    ["Function", "Signature", "Purpose"],
    [
        ["init_db", "init_db()", "CREATE TABLE IF NOT EXISTS; called at startup by ingest and app"],
        ["insert_article", "insert_article(dict) → bool", "INSERT OR IGNORE using URL UNIQUE constraint; returns True if actually inserted"],
        ["get_articles", "get_articles(category, limit) → list[dict]", "SELECT with optional WHERE category filter; newest first; default limit 200"],
        ["get_clusters", "get_clusters() → list[dict]", "SELECT all clustered articles, group by cluster_id, sort by recency"],
        ["get_unclustered_articles", "get_unclustered_articles() → list[dict]", "WHERE cluster_id IS NULL; used by cluster.py"],
        ["set_cluster_id", "set_cluster_id(id, cid)", "UPDATE cluster_id for a single article"],
        ["get_categories", "get_categories() → list[str]", "SELECT DISTINCT category; used for filter pills in UI"],
    ]
)

add_heading("4.3 sources/ — RSS Feed Modules", 2)
add_para("Each source is a 6-line module following an identical pattern. The shared fetch_articles() "
         "in __init__.py handles feedparser parsing, HTML tag stripping, ISO-8601 date conversion, "
         "and category extraction. Each source module is wrapped in try/except in ingest.py — "
         "one source failing never takes down the others (NFR3).")
add_table(
    ["Source", "Key", "RSS URL", "Articles/run", "Categories"],
    [
        ["Prothom Alo", "prothomalo", "https://www.prothomalo.com/feed/", "~80–95", "Yes, rich categories"],
        ["Jago News24", "jagonews24", "https://www.jagonews24.com/rss/rss.xml", "50", "No (empty field)"],
        ["Ittefaq", "ittefaq", "https://www.ittefaq.com.bd/feed/", "100", "Yes, rich categories"],
    ]
)

add_heading("4.4 ingest.py — Ingestion Runner", 2)
add_para("The main entry point for news collection. Iterates the source list, calls each fetch "
         "function, stores results via db.insert_article(), and logs outcomes. Structured logging "
         "(Python logging module) writes to both stdout (captured by journald on EC2) and runs.log. "
         "A SUMMARY log entry marks the end of each complete run for aggregate statistics.")

add_heading("4.5 cluster.py — Clustering Engine", 2)
add_para("The most architecturally significant component. Uses the intfloat/multilingual-e5-small "
         "model (118M parameters, 384-dimensional embeddings) to compute semantic similarity between "
         "articles. The algorithm:")
add_bullet("Prepend \"passage: \" to each article text (required by E5 models)")
add_bullet("Encode all unclustered articles in batches of 32")
add_bullet("For each article, compute cosine similarity against the seed embedding of every existing cluster")
add_bullet("If max similarity ≥ 0.86: assign to that cluster; otherwise: create a new cluster with this article as the seed")
add_bullet("Seed-based comparison prevents centroid drift — clusters don't accumulate noise over time")

add_para("Model selection: Four approaches were tested. TF-IDF char n-grams produced noisy clusters "
         "(false merges). MiniLM-L12-v2 and distiluse-multilingual both failed to discriminate "
         "Bangla news topics (random articles scored 0.49–0.99, indistinguishable from same-event "
         "pairs). E5-small was the only model with a usable separation gap between same-event "
         "(0.88–0.92) and random pairs (0.74–0.82).")

add_heading("4.6 app.py — Flask Web Application", 2)
add_para("Four routes serve the web interface. A context processor injects source_class() and "
         "source_colors into all templates, enabling per-source color coding (Prothom Alo = red, "
         "Jago News24 = green, Ittefaq = amber).")
add_table(
    ["Route", "Template", "Purpose"],
    [
        ["/", "index.html", "Article cards in responsive grid; category pill filter; stats bar"],
        ["/article/<id>", "article.html", "Source-colored hero card; summary; link to original"],
        ["/grouped", "grouped.html", "Story clusters — 'This story from N sources' with side-by-side cards"],
        ["/health", "health.html", "Per-source status; run history; collapsible log table"],
    ]
)

add_heading("4.7 log.py — Run Logging", 2)
add_para("A lightweight logging module using pipe-delimited text format. Each line records: "
         "timestamp | success (1/0) | source name | articles fetched | new articles inserted | "
         "error message (if any). Functions: log_entry(), get_recent_runs(), "
         "get_last_run_per_source(), get_summary_stats(). The health dashboard reads from this log.")

add_heading("4.8 Frontend — static/ and templates/", 2)
add_para("The UI uses HTML5 + CSS3 + vanilla JavaScript with no frameworks or build steps. "
         "Design features include: CSS Grid card layouts, source-colored left borders, SVG inline "
         "icons (no emoji), backdrop-filter: blur() glass header, CSS @keyframes card entrance "
         "animations, relative timestamps via JavaScript, and a responsive breakpoint at 700px "
         "for mobile compatibility.")

# ── 5. Clustering Methodology ───────────────────────────────

add_heading("5. Clustering Methodology", 1)

add_svg(CLUSTER_SVG)
add_para("Figure 2: Clustering pipeline — from article text through embeddings to cluster assignment.")

add_heading("5.1 Why Embedding-Based Clustering?", 2)
add_para("Traditional keyword-overlap methods (TF-IDF, Jaccard similarity) fail for short news "
         "snippets because they only capture surface-level character overlap. Two articles about "
         "completely different events can share common Bangla words and script patterns, producing "
         "false matches. Conversely, two articles about the same event written with different "
         "vocabulary may score low. Semantic embeddings solve this by encoding meaning rather than "
         "character sequences.")

add_heading("5.2 Model Selection", 2)
add_table(
    ["Model", "Same-Event Range", "Random Pair Range", "Usable Gap?", "Verdict"],
    [
        ["TF-IDF (char 2-4 gram)", "0.50–0.75", "0.01–0.25", "Yes, but noisy clusters", "Rejected"],
        ["MiniLM-L12-v2 (multilingual)", "0.64–0.71", "0.49–0.89", "No — complete overlap", "Rejected"],
        ["distiluse-multilingual-cased", "0.81–0.99", "0.70–0.96", "No — everything ~0.99", "Rejected"],
        ["E5-small (multilingual)", "0.88–0.92", "0.74–0.82", "Yes — clean gap at 0.86", "Selected ✓"],
    ]
)

add_heading("5.3 Threshold Selection", 2)
add_para("The cosine similarity threshold of 0.86 was selected empirically by testing known "
         "same-event pairs (HSC exam coverage across Prothom Alo and Ittefaq, Ukraine-Russia "
         "attacks across Jago News24 and Ittefaq, Brahmanbaria clashes across sources) against "
         "known random pairs. The threshold balances recall (capturing genuine cross-source "
         "matches) against precision (avoiding false merges). At 0.86, the system produces "
         "approximately 21 cross-source clusters from 240 articles.")

# ── 6. Deployment Architecture ──────────────────────────────

add_heading("6. Deployment Architecture", 1)

add_svg(DEPLOY_ARCH_SVG)
add_para("Figure 3: Deployment architecture — Terraform provisions, GitHub Actions deploys, EC2 runs.")

add_heading("6.1 Infrastructure (Terraform)", 2)
add_para("All AWS resources are defined as code in terraform/main.tf. The configuration creates:")
add_bullet("VPC (10.0.0.0/24) with DNS hostnames enabled")
add_bullet("Public subnet (10.0.0.0/26) with auto-assign public IP")
add_bullet("Internet Gateway with a route table sending 0.0.0.0/0 → IGW")
add_bullet("Security group allowing ingress on 22 (SSH), 80 (HTTP), 443 (HTTPS) and all egress")
add_bullet("EC2 instance (t3.small, Ubuntu 22.04, 20GB gp3 EBS)")
add_bullet("Elastic IP for a stable public address")
add_bullet("AWS key pair from the local machine's SSH public key")
add_bullet("User-data script (setup.sh) that bootstraps the instance on first launch")

add_heading("6.2 Instance Bootstrapping", 2)
add_para("On first boot, the user-data script (templated from terraform/templates/setup.sh.tpl with "
         "the GitHub repo URL) executes the following sequence:")
add_bullet("1. Install system packages: python3, pip, nginx, git")
add_bullet("2. Clone the GitHub repository to /opt/bangla-news")
add_bullet("3. Configure pip to use the CPU-only PyTorch index (avoids CUDA bloat)")
add_bullet("4. Install Python dependencies: torch (CPU), sentence-transformers, flask, gunicorn, etc.")
add_bullet("5. Pre-download the E5-small model (~500MB) to ~/.cache/huggingface/")
add_bullet("6. Initialize the SQLite database at /data/articles.db")
add_bullet("7. Run the first ingestion and clustering")
add_bullet("8. Install and start the systemd service (gunicorn on 127.0.0.1:8000)")
add_bullet("9. Configure nginx as a reverse proxy on port 80")
add_bullet("10. Add a cron job for ingest+cluster every 30 minutes")

add_heading("6.3 Continuous Deployment", 2)
add_para("Every git push to the master branch triggers the deploy.yml GitHub Actions workflow. "
         "The workflow uses the appleboy/ssh-action to connect to the EC2 instance via SSH, "
         "executing: cd /opt/bangla-news && git pull origin master && pip install -r requirements.txt "
         "&& sudo systemctl restart bangla-news. The pip install step is a near-instant no-op "
         "when dependencies haven't changed, because the CPU PyTorch index was permanently "
         "configured during setup. Typical deployment time: 15–30 seconds.")

add_heading("6.4 Runtime Scheduling", 2)
add_para("A crontab entry on the EC2 instance triggers ingestion and clustering every 30 minutes: "
         "cd /opt/bangla-news && python3 ingest.py && python3 cluster.py. "
         "The SQLite database and run log persist at /data/ on the EBS root volume, accumulating "
         "articles across runs. The GitHub Actions workflow file (ingest.yml) from the development "
         "phase was removed — it could not persist the database between runs.")

# ── 7. Non-Functional Requirements ──────────────────────────

add_heading("7. Non-Functional Requirements", 1)

add_table(
    ["ID", "Requirement", "Implementation"],
    [
        ["NFR1", "Bangla Unicode (UTF-8) must render correctly everywhere", "Verified at each build step; SQLite stores UTF-8 natively; Flask sets charset=utf-8"],
        ["NFR2", "Respect robots.txt; don't hammer servers", "RSS feeds polled once per 30 min; no HTML scraping; 3 sources, one request each per run"],
        ["NFR3", "One source failing must not take down others", "Each source in try/except; fetch_articles() returns [] on error; per-source logging"],
        ["NFR4", "Log every run: timestamp, source, articles, errors", "Pipe-delimited runs.log; structured Python logging to stdout + file; /health dashboard"],
        ["NFR5", "Run without requiring a laptop to be on 24/7", "EC2 instance with cron scheduling; GitHub Actions CI/CD; Terraform IaC"],
    ]
)

# ── 8. Known Limitations ────────────────────────────────────

add_heading("8. Known Limitations", 1)
add_bullet("Jago News24 provides no RSS categories — approximately one-third of articles have empty "
           "category fields. The UI handles this by not rendering category pills for those articles.")
add_bullet("General multilingual embedding models (MiniLM, distiluse) failed to discriminate Bangla "
           "news topics. E5-small is the best model found, but a Bangla-specific model (e.g., "
           "BanglaBERT fine-tuned for semantic similarity) would likely improve clustering further.")
add_bullet("Only title and RSS snippet are used for clustering. Full article bodies might improve "
           "accuracy but require HTML scraping, which is out of scope for the lab.")
add_bullet("Single EC2 instance — no high availability. If the instance goes down, the site is "
           "offline until restarted or re-provisioned via Terraform.")
add_bullet("The nginx configuration is HTTP-only. HTTPS via Let's Encrypt/Certbot is a recommended "
           "future upgrade but not implemented in the current scope.")

# ── 9. Conclusion ────────────────────────────────────────────

add_heading("9. Conclusion", 1)
add_para("The Bangla News Aggregator successfully demonstrates that automated cross-source news "
         "clustering for Bangla-language content is feasible using current multilingual embedding "
         "technology. The project progressed through 14 implementation steps — from a bare SQLite "
         "schema to a fully automated, cloud-deployed web application with modern UI design.")

add_para("Key technical achievements include: (1) identifying E5-small as the only multilingual "
         "model among four tested that produces usable embedding separation for Bangla news; "
         "(2) building a seed-based clustering algorithm that prevents centroid drift; (3) creating "
         "a fully automated deployment pipeline with Terraform, GitHub Actions, and systemd; and "
         "(4) designing a polished, responsive web interface that gracefully handles data gaps like "
         "missing categories.")

add_para("The system currently serves 21 cross-source story clusters from approximately 240 articles "
         "across 3 major Bangladeshi news outlets, updating automatically every 30 minutes.")

# ── Save ────────────────────────────────────────────────────

doc.save(OUTPUT)
print(f"Report saved to: {OUTPUT}")
