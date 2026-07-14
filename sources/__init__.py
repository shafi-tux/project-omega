"""Common RSS fetching logic used by all source modules."""

import feedparser
from datetime import datetime
from email.utils import parsedate_to_datetime


def fetch_articles(feed_url, source_name):
    """
    Parse an RSS feed and return a list of normalized article dicts.

    Each dict has: source, title, summary, url, published_at, category
    Returns an empty list on any error (never raises).
    """
    articles = []

    try:
        feed = feedparser.parse(feed_url)
    except Exception:
        # feedparser.parse itself rarely raises, but guard anyway
        return articles

    # feedparser reports parse errors via the 'bozo' flag, not exceptions
    if feed.bozo:
        # Still try to extract entries — bozo means there was *some* issue
        # but entries may still be usable
        pass

    for entry in feed.entries:
        title = getattr(entry, "title", "").strip()
        if not title:
            continue

        url = getattr(entry, "link", "").strip()
        if not url:
            continue

        # Summary: prefer description, fall back to summary
        summary = ""
        if hasattr(entry, "description"):
            summary = entry.description
        elif hasattr(entry, "summary"):
            summary = entry.summary
        # Strip HTML tags from summary — RSS descriptions are often HTML
        summary = _strip_html(summary).strip()

        # Published time
        published_at = ""
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            try:
                dt = datetime(*entry.published_parsed[:6])
                published_at = dt.isoformat()
            except (ValueError, TypeError):
                pass
        # Fallback: try published string
        if not published_at and hasattr(entry, "published"):
            try:
                dt = parsedate_to_datetime(entry.published)
                published_at = dt.isoformat()
            except (ValueError, TypeError):
                pass

        # Category: take the first tag/category
        category = ""
        if hasattr(entry, "tags") and entry.tags:
            tag = entry.tags[0]
            if hasattr(tag, "term"):
                category = tag.term.strip()
            elif isinstance(tag, str):
                category = tag.strip()

        articles.append({
            "source": source_name,
            "title": title,
            "summary": summary,
            "url": url,
            "published_at": published_at,
            "category": category,
        })

    return articles


def _strip_html(text):
    """Remove HTML tags from a string."""
    import re
    return re.sub(r"<[^>]*>", "", text)
