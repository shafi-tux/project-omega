# Bangla News Aggregator — Architecture

Last updated: 2026-07-13

## System Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  RSS Feeds (3)  │────▶│  ingest.py       │────▶│  SQLite (DB)    │
│  - Prothom Alo  │     │  - per-source     │     │  /data/articles  │
│  - Jago News24  │     │  - URL dedup      │     │  + URL UNIQUE   │
│  - Ittefaq      │     │  - isolated errs  │     │  + cluster_id   │
└─────────────────┘     │  - logs to file   │     └───────┬─────────┘
                        └────────┬──────────┘             │
                                 │                        ▼
                        ┌────────▼──────────┐  ┌─────────────────────┐
                        │  runs.log         │  │  cluster.py         │
                        │  (pipe-delimited) │  │  - E5-small model   │
                        └───────────────────┘  │  - cosine sim       │
                                               │  - seed-based       │
                        ┌───────────────────┐  │  - threshold 0.86   │
                        │  cron (EC2)       │  └─────────────────────┘
                        │  */30 min         │
                        └───────────────────┘
                                │
┌──────────────────────────────────────────────────────┐
│  EC2 Instance (t3.small)                             │
│  ┌──────────────────────────────────────────────┐    │
│  │  nginx :80  ──▶  gunicorn :8000  ──▶  Flask  │    │
│  │  /static/* served directly by nginx           │    │
│  │  /, /grouped, /health, /article/<id>         │    │
│  └──────────────────────────────────────────────┘    │
│  systemd: bangla-news (auto-restart)                 │
└──────────────────────────────────────────────────────┘
```

## Deployment Architecture

```
Developer pushes to GitHub
        │
        ▼
┌──────────────────────────────────────┐
│  GitHub Actions: deploy.yml          │
│  SSH → git pull → pip install →      │
│  systemctl restart bangla-news       │
└──────────────────┬───────────────────┘
                   │
                   ▼
┌──────────────────────────────────────┐
│  AWS EC2 (provisioned by Terraform)  │
│  /opt/bangla-news  (cloned repo)     │
│  /data/articles.db (persistent)      │
│  ~/.cache/huggingface/ (E5 model)    │
│  cron: ingest+cluster every 30 min   │
└──────────────────────────────────────┘
```

## Component Reference

### `config.py` — Central Configuration
All paths and settings overridable via environment variables:

| Env var | Default | Purpose |
|---|---|---|
| `BNEWS_DB_PATH` | `./articles.db` | SQLite database location |
| `BNEWS_LOG_FILE` | `./runs.log` | Run log location |
| `BNEWS_MODEL` | `intfloat/multilingual-e5-small` | Embedding model |
| `BNEWS_THRESHOLD` | `0.86` | Cosine similarity cutoff |

Also defines the 3 RSS source URLs in a `SOURCES` dict.

### `db.py` — Database Layer
All SQLite operations. No other file touches the DB directly (except one ID lookup in `app.py`).

| Function | Purpose |
|---|---|
| `init_db()` | CREATE TABLE IF NOT EXISTS |
| `insert_article(dict)` | INSERT OR IGNORE (URL dedup), returns bool |
| `get_articles(category, limit)` | List articles, optional filter, newest first |
| `get_categories()` | Distinct categories |
| `get_unclustered_articles()` | `WHERE cluster_id IS NULL` |
| `get_clusters()` | All clusters with articles, grouped, sorted by recency |
| `set_cluster_id(id, cid)` | Assign article to cluster |
| `get_next_cluster_id()` | MAX(cluster_id) + 1 |
| `article_count()` | COUNT(*) |

### `ingest.py` — Ingestion Runner
- Iterates 3 source modules, each in try/except (failure isolation, NFR3)
- Calls `db.insert_article()` per article (URL dedup in DB layer)
- Logs per-source results via `log.log_entry()` and structured `logging` module
- Structured logging writes to both stdout (journalctl capture) and `runs.log`

### `cluster.py` — Clustering Engine
- **Model**: `intfloat/multilingual-e5-small` (E5), prepended with `"passage: "` prefix
- **Algorithm**: Single-pass greedy, seed-based (compare against first article in each cluster, not a centroid). Prevents cluster drift.
- **Threshold**: 0.86 cosine similarity
- **Model selection history**: TF-IDF (noisy), MiniLM (no Bangla discrimination), distiluse (worse), E5-small (only one with usable gap between same-event and random pairs)

### `cluster_tfidf.py` — TF-IDF Fallback
Original char-ngram TF-IDF implementation. Kept as backup if the neural model needs troubleshooting.

### `log.py` — Run Logging
Pipe-delimited text log: `timestamp|success|source|fetched|inserted|error`

| Function | Purpose |
|---|---|
| `log_entry(...)` | Append one line, creates file if needed |
| `get_recent_runs(n)` | Last N parsed entries |
| `get_last_run_per_source()` | Per-source last status for health page |
| `get_summary_stats()` | Aggregate: total runs, success/fail, last run time |

### `app.py` — Flask Web UI
English-chrome UI (news content remains Bangla). SVG icons, card-based layout, glass header.

| Route | Purpose |
|---|---|
| `/` | Article cards in responsive grid, category pill filter, stats bar |
| `/article/<id>` | Source-colored hero card, summary, original link |
| `/grouped` | Story clusters — "This story from N sources" cards |
| `/health` | Per-source status cards, run history, collapsible log |

Context processor injects `source_class()` and `source_colors` into all templates.

### `wsgi.py` — Gunicorn Entry Point
```python
from app import app
```

### `sources/` — RSS Feed Modules
Each source is a 6-line module:
```python
from sources import fetch_articles
from config import SOURCES
def get_articles():
    source = SOURCES["key"]
    return fetch_articles(source["url"], source["name"])
```

`__init__.py` provides `fetch_articles()` — feedparser, HTML strip, ISO dates, category extraction. Never raises (returns empty list on error).

| Source | Key | URL | Articles/run | Category support |
|---|---|---|---|---|
| Prothom Alo | `prothomalo` | `https://www.prothomalo.com/feed/` | ~80-95 | Yes |
| Jago News24 | `jagonews24` | `https://www.jagonews24.com/rss/rss.xml` | 50 | No (empty) |
| Ittefaq | `ittefaq` | `https://www.ittefaq.com.bd/feed/` | 100 | Yes |

### `templates/` — Jinja2 Templates
All templates use English labels, SVG inline icons, card-based layouts, responsive grid.

### `static/` — Frontend Assets
- `style.css` — ~400 lines: glass header (`backdrop-filter`), card grid, source-colored borders, animations (fade-in, pulse), responsive breakpoints
- `app.js` — Vanilla JS: English relative timestamps, category filter toggle, log table collapse

### `nginx.conf` — Nginx Reverse Proxy
Serves `/static/` directly, proxies everything else to gunicorn on `127.0.0.1:8000`.

### `scripts/` — Deployment Tooling

| File | Purpose |
|---|---|
| `setup.sh` | First-run: clone repo, install deps, download model, init DB, configure nginx/systemd/cron |
| `bangla-news.service` | systemd unit: gunicorn with auto-restart, env vars for data paths |

### `terraform/` — Infrastructure as Code

Provisions all AWS resources needed to run the app. Creates an explicit VPC with Internet Gateway (no dependency on the default VPC).

| File | Purpose |
|---|---|
| `main.tf` | Provider, backend (S3), key pair, VPC + IGW + public subnet + route table, security group, EC2 instance, Elastic IP |
| `variables.tf` | Input: region, instance type, repo URL, SSH key path |
| `outputs.tf` | Output: public IP (EIP), site URL, SSH command, health URL |
| `templates/setup.sh.tpl` | User-data script with `REPO_URL` templated by Terraform |

**Networking**: All resources are in a dedicated VPC (`10.0.0.0/24`) with a single public subnet (`10.0.0.0/26`). A route table sends `0.0.0.0/0` through an Internet Gateway. The security group also lives in this VPC. This guarantees SSH and HTTP are reachable from the internet, and the instance can reach out to GitHub, PyPI, HuggingFace, and RSS feeds.

### `.github/workflows/deploy.yml` — CI/CD
Triggered on push to master. SSHs into EC2, pulls code, installs deps, restarts gunicorn. Uses GitHub Secrets: `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`.

## Data Model

```sql
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,           -- "Prothom Alo" | "Jago News24" | "Ittefaq"
    title TEXT NOT NULL,            -- Bangla UTF-8
    summary TEXT,                   -- RSS snippet, HTML stripped
    url TEXT NOT NULL UNIQUE,       -- Dedup key
    published_at TEXT,              -- ISO 8601
    category TEXT,                  -- From RSS tags (empty for Jago News24)
    cluster_id INTEGER              -- Assigned by cluster.py
);
```

## Clustering: Model Selection Journey

| Model | Same-event | Random pairs | Usable? |
|---|---|---|---|
| TF-IDF char n-grams | 0.50–0.75 | 0.01–0.25 | Marginally (noisy) |
| MiniLM-L12-v2 | 0.64–0.71 | 0.49–0.89 | No — overlap |
| distiluse-multilingual | 0.81–0.99 | 0.70–0.96 | No — everything 0.99 |
| **E5-small** | **0.88–0.92** | **0.74–0.82** | **Yes — gap at 0.86** |

Three multilingual models failed to discriminate Bangla news topics. E5's contrastive training (distinguishing relevant from irrelevant passages) produces the only usable embedding separation.

## Dead Sources

From the original requirements.md list of 6 RSS feeds, these were tested and rejected:
- **bdnews24** — all feed URLs return 403 (Cloudflare)
- **Jugantor** — 403 "Access denied" even with browser User-Agent
- **Kaler Kantho** — `/rss.xml` returns 404
- **BanglaNews24** — `/rss/rss.xml` returns 404

## Adding a New Source

1. Add entry to `SOURCES` in `config.py`
2. Create `sources/newsource.py` (6-line pattern)
3. Add import + entry to the `sources` list in `ingest.py`
4. Run `python ingest.py`

## Deployment Quick Reference

```bash
# First time (Terraform)
cd terraform
cp terraform.tfvars.example terraform.tfvars   # set repo_url
terraform init && terraform apply

# Every push after
git push origin master   # → Actions deploys automatically

# Manual SSH
ssh -i ~/.ssh/id_ed25519 ubuntu@<public-ip>

# Check logs
ssh ... "journalctl -u bangla-news -n 50"
ssh ... "tail -50 /data/runs.log"

# Health check
curl http://<public-ip>/health
```

## Known Limitations

- **Bangla NLP**: General multilingual models fail to discriminate Bangla news. E5-small is the best found but not perfect. A Bangla-specific model (BanglaBERT fine-tuned for STS) would likely improve clustering further.
- **Jago News24 has no categories**: UI handles this gracefully (pills not rendered), but category filtering is limited to Prothom Alo and Ittefaq articles.
- **Single EC2 instance**: No high availability. If the instance goes down, the site is offline until restarted.
- **No HTTPS**: The nginx config is HTTP-only. Add Certbot + Let's Encrypt for production HTTPS.
- **Short text clustering**: Only title + RSS snippet used. Full article bodies might improve accuracy but require HTML scraping (out of lab scope).
