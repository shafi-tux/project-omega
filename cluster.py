"""Embedding-based clustering for same-event article grouping.

Uses a multilingual sentence-transformer model to create semantic embeddings
of each article's title+snippet. Cosine similarity between embeddings is a
much better signal for "same event" than TF-IDF character overlap — the model
understands that "এইচএসসি পরীক্ষা শুরু" and "এইচএসসি পরীক্ষার্থীদের প্রতি পরামর্শ"
are about the same event, while "ইউক্রেনে হামলা" and "কালভার্ট দেবে সড়ক" are not.

Strategy: single-pass greedy clustering comparing against the seed article
of each cluster (not a centroid) to prevent cluster drift.
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

import db
from config import CLUSTER_SIMILARITY_THRESHOLD, EMBEDDING_MODEL


def _article_text(article):
    """Combine title and summary into one text for embedding."""
    parts = [article.get("title", "")]
    summary = article.get("summary", "")
    if summary:
        parts.append(summary)
    return " ".join(parts)


def run():
    """Run clustering on all unclustered articles."""
    db.init_db()

    unclustered = db.get_unclustered_articles()
    if not unclustered:
        print("No unclustered articles found.")
        return

    print(f"Unclustered articles: {len(unclustered)}")

    existing_clusters = db.get_clusters()
    print(f"Existing clusters: {len(existing_clusters)}")

    # Load the multilingual embedding model (downloads on first run, cached after)
    print(f"Loading model: {EMBEDDING_MODEL} ...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print("Model loaded.")

    # E5 models require "passage:" prefix for symmetric comparison
    use_prefix = "e5" in EMBEDDING_MODEL.lower()

    # Build texts for unclustered articles
    unclustered_texts = [_article_text(a) for a in unclustered]
    if use_prefix:
        unclustered_texts = [f"passage: {t}" for t in unclustered_texts]

    print(f"Encoding {len(unclustered_texts)} articles ...")
    unclustered_embeddings = model.encode(
        unclustered_texts,
        batch_size=32,
        show_progress_bar=True,
    )

    # For existing clusters: use the FIRST article's embedding as the seed
    cluster_ids = []
    seed_embeddings = []
    for cluster in existing_clusters:
        articles = cluster["articles"]
        seed_text = _article_text(articles[0])
        if use_prefix:
            seed_text = f"passage: {seed_text}"
        seed_emb = model.encode([seed_text], show_progress_bar=False)[0]
        cluster_ids.append(cluster["cluster_id"])
        seed_embeddings.append(seed_emb)

    next_cluster_id = db.get_next_cluster_id()

    assigned = 0
    new_clusters = 0

    for i, article in enumerate(unclustered):
        article_emb = unclustered_embeddings[i]

        best_sim = 0.0
        best_idx = -1

        if seed_embeddings:
            seed_matrix = np.vstack(seed_embeddings)
            sims = cosine_similarity([article_emb], seed_matrix)[0]
            best_idx = int(np.argmax(sims))
            best_sim = float(sims[best_idx])

        if best_sim >= CLUSTER_SIMILARITY_THRESHOLD:
            cid = cluster_ids[best_idx]
            db.set_cluster_id(article["id"], cid)
            assigned += 1
        else:
            cid = next_cluster_id
            next_cluster_id += 1
            db.set_cluster_id(article["id"], cid)
            cluster_ids.append(cid)
            seed_embeddings.append(article_emb)
            new_clusters += 1

    print(f"Assigned to existing clusters: {assigned}")
    print(f"New clusters created: {new_clusters}")

    # Show cross-source clusters for verification
    clusters = db.get_clusters()
    multi_source = [c for c in clusters
                    if len(set(a["source"] for a in c["articles"])) >= 2]
    print(f"\nCross-source clusters: {len(multi_source)}")
    for c in multi_source[:10]:
        sources = set(a["source"] for a in c["articles"])
        print(f"\n--- Cluster {c['cluster_id']} ({len(c['articles'])} articles, {len(sources)} sources) ---")
        for a in c["articles"]:
            print(f"  [{a['source']}] {a['title'][:80]}")


if __name__ == "__main__":
    run()
