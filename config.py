"""Configuration constants for the Bangla News Aggregator.

All paths and model settings can be overridden via environment variables:
  BNEWS_DB_PATH    — SQLite database location
  BNEWS_LOG_FILE   — run log location
  BNEWS_MODEL      — sentence-transformers model name
  BNEWS_THRESHOLD  — cosine similarity threshold for clustering
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database
DB_PATH = os.environ.get("BNEWS_DB_PATH", os.path.join(BASE_DIR, "articles.db"))

# Clustering
EMBEDDING_MODEL = os.environ.get("BNEWS_MODEL", "intfloat/multilingual-e5-small")
CLUSTER_SIMILARITY_THRESHOLD = float(
    os.environ.get("BNEWS_THRESHOLD", "0.86")
)

# RSS Sources — each source module uses these URLs
SOURCES = {
    "prothomalo": {
        "name": "Prothom Alo",
        "url": "https://www.prothomalo.com/feed/",
    },
    "jagonews24": {
        "name": "Jago News24",
        "url": "https://www.jagonews24.com/rss/rss.xml",
    },
    "ittefaq": {
        "name": "Ittefaq",
        "url": "https://www.ittefaq.com.bd/feed/",
    },
}

# Logging
LOG_FILE = os.environ.get("BNEWS_LOG_FILE", os.path.join(BASE_DIR, "runs.log"))
