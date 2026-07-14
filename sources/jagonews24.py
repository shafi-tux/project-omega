"""Jago News24 RSS feed parser."""

from sources import fetch_articles
from config import SOURCES


def get_articles():
    """Fetch latest articles from Jago News24's RSS feed."""
    source = SOURCES["jagonews24"]
    return fetch_articles(source["url"], source["name"])
