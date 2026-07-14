"""Embedding-based clustering for same-event article grouping.

Uses TF-IDF with character n-grams (lightweight, no GPU needed, works well
with Bangla text since character n-grams capture subword patterns).

Strategy: single-pass greedy clustering, but each new article must be similar
to the CLUSTER SEED (first article that created the cluster), not a centroid.
This prevents the "chaining effect" where centroid drift pulls in unrelated
articles over time.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import db
from config import CLUSTER_SIMILARITY_THRESHOLD, TFIDF_MAX_FEATURES, TFIDF_NGRAM_RANGE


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

    # Build TF-IDF vectorizer on all article texts
    all_articles = list(unclustered)
    for cluster in existing_clusters:
        all_articles.extend(cluster["articles"])

    texts = [_article_text(a) for a in all_articles]
    vectorizer = TfidfVectorizer(
        analyzer="char",
        ngram_range=TFIDF_NGRAM_RANGE,
        max_features=TFIDF_MAX_FEATURES,
        lowercase=False,
    )
    all_vectors = vectorizer.fit_transform(texts)

    n_unclustered = len(unclustered)
    unclustered_vectors = all_vectors[:n_unclustered]

    # For existing clusters: use the FIRST article's vector as the seed
    cluster_ids = []
    seed_vectors = []  # seed vector per cluster (not centroid)
    offset = n_unclustered
    for cluster in existing_clusters:
        seed_vec = all_vectors[offset]  # first article = seed
        cluster_ids.append(cluster["cluster_id"])
        seed_vectors.append(np.asarray(seed_vec.todense()).flatten())
        offset += len(cluster["articles"])

    next_cluster_id = db.get_next_cluster_id()

    assigned = 0
    new_clusters = 0

    for i, article in enumerate(unclustered):
        article_vec = unclustered_vectors[i]
        article_dense = np.asarray(article_vec.todense()).flatten()

        best_sim = 0.0
        best_idx = -1

        if seed_vectors:
            seed_matrix = np.vstack(seed_vectors)
            sims = cosine_similarity(article_vec, seed_matrix)[0]
            best_idx = int(np.argmax(sims))
            best_sim = float(sims[best_idx])

        if best_sim >= CLUSTER_SIMILARITY_THRESHOLD:
            cid = cluster_ids[best_idx]
            db.set_cluster_id(article["id"], cid)
            assigned += 1
        else:
            # Create new cluster — this article becomes the seed
            cid = next_cluster_id
            next_cluster_id += 1
            db.set_cluster_id(article["id"], cid)
            cluster_ids.append(cid)
            seed_vectors.append(article_dense)
            new_clusters += 1

    print(f"Assigned to existing clusters: {assigned}")
    print(f"New clusters created: {new_clusters}")

    # Show multi-source clusters for verification
    clusters = db.get_clusters()
    multi_source = [c for c in clusters
                    if len(set(a["source"] for a in c["articles"])) >= 2]
    print(f"\nCross-source clusters: {len(multi_source)}")
    for c in multi_source[:8]:
        print(f"\n--- Cluster {c['cluster_id']} ({len(c['articles'])} articles) ---")
        for a in c["articles"]:
            print(f"  [{a['source']}] {a['title'][:80]}")


if __name__ == "__main__":
    run()
