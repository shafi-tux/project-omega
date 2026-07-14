"""SQLite database operations for the Bangla News Aggregator."""

import sqlite3
from config import DB_PATH


def get_conn():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the articles table if it doesn't exist."""
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            title TEXT NOT NULL,
            summary TEXT,
            url TEXT NOT NULL UNIQUE,
            published_at TEXT,
            category TEXT,
            cluster_id INTEGER
        )
    """)
    conn.commit()
    conn.close()


def insert_article(article):
    """
    Insert a single article. Skips if URL already exists (dedup).
    Returns True if inserted, False if skipped.

    article dict keys: source, title, summary, url, published_at, category
    """
    conn = get_conn()
    try:
        conn.execute("""
            INSERT OR IGNORE INTO articles (source, title, summary, url, published_at, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            article["source"],
            article["title"],
            article.get("summary", ""),
            article["url"],
            article.get("published_at", ""),
            article.get("category", ""),
        ))
        inserted = conn.total_changes > 0
        conn.commit()
        return inserted
    finally:
        conn.close()


def get_articles(category=None, limit=200):
    """
    Get articles, optionally filtered by category. Most recent first.
    """
    conn = get_conn()
    if category:
        rows = conn.execute(
            "SELECT * FROM articles WHERE category = ? ORDER BY published_at DESC LIMIT ?",
            (category, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM articles ORDER BY published_at DESC LIMIT ?",
            (limit,)
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_categories():
    """Get all distinct categories in the database."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT DISTINCT category FROM articles WHERE category != '' ORDER BY category"
    ).fetchall()
    conn.close()
    return [r["category"] for r in rows]


def get_unclustered_articles():
    """Get articles that haven't been assigned a cluster yet."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM articles WHERE cluster_id IS NULL"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_clusters():
    """Get all clusters with their articles, grouped by cluster_id."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT * FROM articles
        WHERE cluster_id IS NOT NULL
        ORDER BY cluster_id, source
    """).fetchall()
    conn.close()

    # Group by cluster_id
    clusters = {}
    for r in rows:
        cid = r["cluster_id"]
        if cid not in clusters:
            clusters[cid] = []
        clusters[cid].append(dict(r))

    # Sort clusters by most recent article in each
    result = []
    for cid, articles in clusters.items():
        articles.sort(key=lambda a: a.get("published_at", ""), reverse=True)
        result.append({"cluster_id": cid, "articles": articles})

    result.sort(key=lambda c: c["articles"][0].get("published_at", ""), reverse=True)
    return result


def set_cluster_id(article_id, cluster_id):
    """Assign an article to a cluster."""
    conn = get_conn()
    conn.execute(
        "UPDATE articles SET cluster_id = ? WHERE id = ?",
        (cluster_id, article_id)
    )
    conn.commit()
    conn.close()


def get_next_cluster_id():
    """Get the next available cluster_id."""
    conn = get_conn()
    row = conn.execute("SELECT MAX(cluster_id) as max_id FROM articles").fetchone()
    conn.close()
    max_id = row["max_id"] if row and row["max_id"] is not None else 0
    return max_id + 1


def article_count():
    """Return total number of articles in the database."""
    conn = get_conn()
    row = conn.execute("SELECT COUNT(*) as count FROM articles").fetchone()
    conn.close()
    return row["count"]
