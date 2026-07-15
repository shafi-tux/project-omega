"""Flask web UI for the Bangla News Aggregator."""

from flask import Flask, render_template, request, abort
import db

app = Flask(__name__)

# Source color mapping — used in templates for colored borders and badges
SOURCE_COLORS = {
    "Prothom Alo": "prothomalo",
    "Jago News24": "jagonews24",
    "Ittefaq": "ittefaq",
}


@app.context_processor
def inject_globals():
    """Make source colors and helpers available in all templates."""
    def source_class(source_name):
        return SOURCE_COLORS.get(source_name, "")

    return {
        "source_class": source_class,
        "source_colors": SOURCE_COLORS,
    }


@app.route("/")
def index():
    """Article list with optional category filter."""
    category = request.args.get("category", "")
    articles = db.get_articles(category=category if category else None)
    categories = db.get_categories()
    # Get the most recent article's timestamp for the "last updated" display
    last_updated = articles[0]["published_at"] if articles else ""
    return render_template(
        "index.html",
        articles=articles,
        categories=categories,
        current_category=category,
        last_updated=last_updated,
    )


@app.route("/article/<int:article_id>")
def article_detail(article_id):
    """Single article view."""
    # We don't have a get_article_by_id yet — query all and filter
    # This is fine for the lab scale
    conn = db.get_conn()
    row = conn.execute(
        "SELECT * FROM articles WHERE id = ?", (article_id,)
    ).fetchone()
    conn.close()

    if row is None:
        abort(404)

    return render_template("article.html", article=dict(row))


@app.route("/grouped")
def grouped():
    """Grouped view — cross-source stories first, then all other clusters."""
    clusters = db.get_clusters()
    cross_source = []
    rest = []
    for c in clusters:
        sources = set(a["source"] for a in c["articles"])
        if len(sources) >= 2:
            cross_source.append(c)
        else:
            rest.append(c)
    return render_template(
        "grouped.html",
        cross_source=cross_source,
        rest=rest,
    )


@app.route("/health")
def health():
    """Scraper health dashboard — last run status per source."""
    import log
    per_source = log.get_last_run_per_source()
    summary = log.get_summary_stats()
    recent = log.get_recent_runs(30)
    return render_template(
        "health.html",
        per_source=per_source,
        summary=summary,
        recent=recent,
    )


if __name__ == "__main__":
    db.init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
