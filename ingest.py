"""Main ingestion runner: fetch articles from all sources and store them."""

import logging
import sys

import db
import log
from sources.prothomalo import get_articles as prothomalo_fetch
from sources.jagonews24 import get_articles as jagonews24_fetch
from sources.ittefaq import get_articles as ittefaq_fetch

# Log to stdout (captured by journalctl / Docker / CloudWatch) and to runs.log
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("ingest")


def run():
    """Fetch from all active sources and store new articles."""
    logger.info("Ingestion run started")
    db.init_db()

    sources = [
        ("Prothom Alo", prothomalo_fetch),
        ("Jago News24", jagonews24_fetch),
        ("Ittefaq", ittefaq_fetch),
    ]

    total_inserted = 0
    total_fetched = 0

    for name, fetch_fn in sources:
        try:
            articles = fetch_fn()
            inserted = 0
            for article in articles:
                try:
                    if db.insert_article(article):
                        inserted += 1
                except Exception:
                    pass
            log.log_entry(True, name, len(articles), inserted)
            logger.info("%s: %s fetched, %s new", name, len(articles), inserted)
            total_fetched += len(articles)
            total_inserted += inserted
        except Exception as e:
            log.log_entry(False, name, 0, 0, str(e)[:200])
            logger.error("%s: fetch failed — %s", name, e)
            continue

    log.log_entry(True, "SUMMARY", total_fetched, total_inserted)
    logger.info(
        "Ingestion complete: %s new articles (total DB: %s)",
        total_inserted,
        db.article_count(),
    )


if __name__ == "__main__":
    run()
