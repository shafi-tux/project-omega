"""Prothom Alo RSS feed parser."""

from sources import fetch_articles
from config import SOURCES


def get_articles():
    """Fetch latest articles from Prothom Alo's RSS feed."""
    source = SOURCES["prothomalo"]
    return fetch_articles(source["url"], source["name"])
