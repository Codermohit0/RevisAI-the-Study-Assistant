# 🌐 04 — Web Scraper (Day 4)

**Date:** July 23, 2026  
**Commits:**
- `79daef5` — *web_scraper is complete on basic*
- `507edf9` — *update requirements.txt*

---

## What I Built

**File:** `utils/web_scraper.py`

I wrote a function called `extract_text_from_url()` that takes any URL and extracts the article's title and clean text — no ads, no navigation menus, no boilerplate HTML. It uses the `newspaper3k` library which does all the heavy lifting.

### How It Works

1. Creates an `Article` object from the given URL
2. Downloads the HTML content from the web
3. Parses it — automatically strips ads, menus, footers, and other junk
4. Returns a dictionary with the article's title and body text
5. The whole thing is wrapped in a try-except, so if the URL is invalid or unreachable, it returns an error dictionary instead of crashing

### Why newspaper3k?

I considered several options before choosing:

| Tool | Pros | Cons |
|------|------|------|
| `requests + BeautifulSoup` | Full control | Have to manually strip ads/boilerplate |
| `newspaper3k` | Auto-strips junk, gives clean text | Less control, some sites may not work |
| `trafilatura` | Good extraction | Less popular, fewer examples online |

I went with `newspaper3k` because it gives clean article text with minimal effort. For a study tool, I don't need to scrape every kind of website — just articles, blogs, and Wikipedia pages.

### Testing

I tested on several types of URLs:
- ✅ Harvard Health blog — extracted perfectly
- ✅ Wikipedia articles — clean text
- ✅ Tech blogs — mostly good
- ⚠️ Paywalled sites — limited or no text
- ❌ JavaScript-heavy SPAs — doesn't render JS, so no content extracted

## Bug I Fixed

### `lxml.html.clean` Import Error

When I first ran `newspaper3k`, I got an `ImportError` — the `lxml` library had moved its HTML cleaning module to a separate package in newer versions. Fixed by installing `lxml_html_clean` and updating `requirements.txt` to include it.

**Lesson:** Third-party libraries break over time due to dependency changes. Always test your imports after installing.

## Design Decisions

- **Same dict format as PDF extractor** — Both return `{"text": ...}`. This means the rest of the pipeline (chunker, summarizer) doesn't care where the text came from — PDF or URL, same format
- **Error handling via dict** — Returns `{"error": ...}` instead of raising exceptions. The Streamlit UI can check for the `"error"` key and show a user-friendly message
- **Title extraction included** — The article title is useful for the UI and for naming the summary output

---

**Next:** [05-text-chunker.md](./05-text-chunker.md) — Splitting long texts into manageable chunks
