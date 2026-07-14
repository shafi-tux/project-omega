# Bangla News Aggregator — Lab Project

See @docs/requirements.md for full requirements and feature list.
See @docs/ARCHITECTURE.md for the current system structure — keep this file updated whenever a major component is added or changed.

## Who you're working with
I do not write or read code myself. After finishing any step, explain in plain language what you built and how it connects to the rest of the system — not code comments, an actual explanation I can read. If something is ambiguous, ask me one direct question rather than guessing.

## Build order — one step at a time
All 8 original steps complete. Project is feature-complete and production-ready.
1. SQLite schema for articles ✓
2. One RSS source, end to end (parse, dedupe, store) ✓
3. Minimal UI to view what's stored ✓
4. Add the remaining 2 sources ✓
5. Embedding-based clustering for same-event grouping ✓
6. Grouped view in the UI ✓
7. Scheduled run via GitHub Actions → now cron on EC2 ✓
8. Basic run logging ✓
9. UI overhaul (cards, source colors, responsive) ✓
10. UI polish (English labels, SVG icons, glass effects) ✓
11. Production readiness (gunicorn, nginx, env vars, logging) ✓
12. CI/CD (GitHub Actions → EC2 deploy, Terraform IaC) ✓

## Rules
- Python + SQLite. Don't introduce a new framework or database without asking first.
- Each news source's ingestion logic is its own isolated module. One source breaking must never take down the others.
- Bangla (UTF-8) text must round-trip correctly. After any change touching article text, show a printed sample.
- When something breaks, fix that specific thing — don't restate or redo unrelated working steps.

## Commands
- Run ingestion: `python ingest.py`
- Run clustering: `python cluster.py`
- Run UI: `python app.py` (serves at http://localhost:5000)
- Run full pipeline: `python ingest.py && python cluster.py`
- Deploy: push to master → GitHub Actions deploys to EC2 automatically
- Provision infra: `cd terraform && terraform apply`

## First-Time Setup (local dev)
- Core deps: `TMPDIR=/home/shafi/tmp python3 -m pip install --no-cache-dir -r requirements.txt`
- PyTorch (CPU-only): `TMPDIR=/home/shafi/tmp python3 -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch`
- Sentence-transformers: `TMPDIR=/home/shafi/tmp python3 -m pip install --no-cache-dir sentence-transformers`
- First clustering run downloads ~500MB model (E5-small) to `~/.cache/huggingface/`

## Notes from Implementation
- Original RSS sources Jugantor and Kaler Kantho were dead (403/404). Replaced with Jago News24 + Ittefaq.
- `TMPDIR` workaround needed because `/tmp` is a tmpfs with 1.5GB quota. PyTorch CUDA downloads exceed this.
- Clustering uses `intfloat/multilingual-e5-small` with `"passage:"` prefix, threshold 0.86, seed-based algorithm.
- Three other models tested and rejected: MiniLM (no Bangla discrimination), distiluse (everything scores 0.99), TF-IDF (too noisy).
- TF-IDF fallback preserved in `cluster_tfidf.py`.
- Jago News24 has no RSS categories — UI handles this by simply not rendering the category pill.
- UI chrome is English, news content remains Bangla. SVG icons (no emojis). Glass header with backdrop-filter.
- Production: EC2 + nginx + gunicorn + systemd + cron. Terraform provisions the instance. GitHub Actions handles CI/CD deploys via SSH.
- pip.conf on EC2 sets the CPU PyTorch index permanently — deploy script doesn't need per-run flags.
- GitHub Secrets needed for deploy: `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`.
