"""Ittefaq RSS feed parser."""

from sources import fetch_articles
from config import SOURCES


def get_articles():
    """Fetch latest articles from Ittefaq's RSS feed."""
    source = SOURCES["ittefaq"]
    return fetch_articles(source["url"], source["name"])
