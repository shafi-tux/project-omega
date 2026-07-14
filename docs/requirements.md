# Bangla News Aggregator — Lab Scope

**Goal for this submission:** a working, demoable slice of the full idea. Not the thesis version — just enough to prove the core mechanism works: pulling from multiple sources and grouping the same story across them.

---

## 1. Functional Requirements

| ID | Requirement |
|----|---|
| FR1 | Pull the latest articles from at least 3 Bangla news sources on a recurring schedule |
| FR2 | Extract title, summary/snippet, published time, category, and source URL for each article |
| FR3 | Store articles with no duplicates (dedupe by URL) |
| FR4 | Detect when articles from different sources are describing the same event, and group them |
| FR5 | Let a user browse articles filtered by topic/category |
| FR6 | Show a "grouped" view — one event, multiple sources, side by side |
| FR7 | Run automatically on a schedule, with no manual trigger needed for the demo to look "alive" |

## 2. Non-Functional Requirements

| ID | Requirement |
|----|---|
| NFR1 | Bangla Unicode (UTF-8) must render correctly everywhere — DB, UI, logs |
| NFR2 | Respect each site's `robots.txt` and don't hammer their servers |
| NFR3 | One source failing should never take down the other two — isolate failures |
| NFR4 | Log every run: timestamp, source, articles fetched, errors |
| NFR5 | Must run somewhere that doesn't require your laptop to be on 24/7 (free-tier host or GitHub Actions) |

## 3. Feature List

### Must-have (lab demo)
- [ ] Ingest from 3 sources via RSS (see §5 — this removes most scraper pain)
- [ ] SQLite storage with URL-based dedup
- [ ] Topic/category tagging (use the source's own RSS category — don't build your own classifier)
- [ ] Same-event clustering via embeddings (cosine similarity threshold)
- [ ] Web UI: article list, filter by topic, "grouped event" view
- [ ] Scheduled run (cron or GitHub Actions) — or at minimum, a "Refresh" button if scheduling isn't ready by demo day

### Nice-to-have (only if Must-haves are done early)
- [ ] AI-generated 2-line note on how each source's framing differs within a group
- [ ] Region tagging, if derivable from article content
- [ ] A tiny "scraper health" indicator (last successful run, per source)
- [ ] Basic keyword search

### Explicitly out of scope for the lab (save for thesis track)
- Manual accuracy evaluation (labeling 100 article pairs)
- More than 3–4 sources
- User accounts, saved preferences, notifications
- Production-grade monitoring/alerting stack

## 4. Recommended Stack

| Layer | Choice | Why |
|---|---|---|
| Backend | Python | Best library support for RSS parsing (`feedparser`) and embeddings |
| Storage | SQLite | Zero setup, single file, plenty for a demo |
| Frontend | React (or plain HTML/JS if team wants it lighter) | Standard, AI generates this fast |
| Scheduling | GitHub Actions (scheduled workflow) | Free, runs without anyone's machine staying on |
| Embeddings | A multilingual embedding API, or local `sentence-transformers` model | Needed for the clustering step (FR4) |
| Same-event tie-breaker | Claude API, only on borderline cases | Cheap embedding similarity first, AI judgment only when unsure |

## 5. The Single Biggest Time-Saver: Use RSS, Not HTML Scraping

Confirmed RSS feeds that exist right now:

- Prothom Alo — `https://www.prothomalo.com/feed/`
- bdnews24 — RSS available via their widget feed
- Jugantor — `https://www.jugantor.com/feed/rss.xml`
- Kaler Kantho — `https://www.kalerkantho.com/rss.xml`
- Jago News24 — `https://www.jagonews24.com/rss/rss.xml`
- BanglaNews24 — `https://www.banglanews24.com/rss/rss.xml`

RSS feeds are structured XML with consistent fields (title, link, pubDate, category, description). This sidesteps the worst part of this project — HTML structure changing under you — almost entirely for the lab scope. Pick any 3 from this list.

**One caveat:** RSS usually gives you title + a short snippet, not the full article body. For clustering "same event," title + snippet is often enough — don't fetch full article HTML unless you find clustering accuracy needs the extra text. Treat full-body scraping as a thesis-phase upgrade, not a lab requirement.

## 6. Build Order (do it in this sequence, not all at once)

1. **DB schema first.** One `articles` table: `id, source, title, summary, url, published_at, category, cluster_id`.
2. **One source, end to end.** Parse one RSS feed → store rows → confirm Bangla text isn't garbled. Stop and verify before adding more.
3. **Bare-minimum UI.** A plain list view of what's in the DB. This is your first real "it's alive" moment — don't skip straight to fancy UI.
4. **Add source 2 and 3,** reusing the pattern from step 2.
5. **Clustering.** Once you have real overlapping stories across sources, add the embedding + similarity step. Test it manually on stories you know overlap.
6. **Grouped view in the UI.** Show clustered articles side by side.
7. **Scheduling.** Wire up GitHub Actions to run the ingestion on a timer.
8. **Logging.** Bare minimum: did the run succeed, how many articles, any errors.

Each step should produce something you can actually look at before moving to the next. Don't write all 8 layers blind and debug them together at the end — that's where vibe-coding gets painful.
