# Daily Technology News Digest Agent

A small RSS-reading agent for the technology industry. It reads five RSS feeds,
deduplicates articles, sorts them by publication date, and asks a locally run
Hugging Face model to write a five-bullet digest with a brand-post idea per story.

## Five RSS sources

1. TechCrunch — https://techcrunch.com/feed/
2. The Verge — https://www.theverge.com/rss/index.xml
3. Ars Technica — https://feeds.arstechnica.com/arstechnica/index
4. WIRED — https://www.wired.com/feed/rss
5. MIT Technology Review — https://www.technologyreview.com/feed/

## Project files

- `app.py` — Streamlit web interface.
- `agent.py` — RSS collection, model loading, digest generation and saving.
- `feeds.py` — the five RSS feed definitions.
- `requirements.txt` — Python dependencies.
- `digests/` — dated Markdown digests created by the app.

## Setup (Windows / Anaconda Prompt)

Extract the ZIP, open Anaconda Prompt, and navigate to the extracted folder:

```bat
cd path\\to\\tech-news-digest-agent
conda create -n tech-digest python=3.11 -y
conda activate tech-digest
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bat
streamlit run app.py
```

Open the local URL shown by Streamlit, usually http://localhost:8501.
Choose a date and click **Generate today's digest**.

The first run downloads `Qwen/Qwen2.5-0.5B-Instruct` from Hugging Face.
An internet connection is needed for RSS retrieval and the initial model download.
No OpenAI API key or Ollama is used. CPU generation may be slow.

## The agent loop

1. **Trigger:** The user clicks Generate in the Streamlit interface.
2. **Read sources:** `fetch_articles()` requests the five RSS feeds using
   `feedparser`.
3. **Extract:** It collects publisher, headline, summary, publication date and URL.
4. **Clean:** HTML is removed, duplicate URLs are discarded, and articles are
   sorted newest-first.
5. **Select context:** The newest available articles (up to 12) are formatted
   into a prompt for the model.
6. **Generate:** The local Qwen model writes five numbered bullets. Each bullet
   should include a factual summary, source link and a clearly labelled brand
   post idea. The prompt instructs it not to invent unsupported news.
7. **Save and display:** The digest is saved as `digests/tech-digest-YYYY-MM-DD.md`
   and shown in the Streamlit app, where it can also be downloaded.

```text
User clicks Generate
       ↓
Fetch five RSS feeds
       ↓
Extract and clean article details
       ↓
Deduplicate and sort by date
       ↓
Send recent article context to local model
       ↓
Generate five news bullets + brand post ideas
       ↓
Save dated Markdown and display in Streamlit
```

## Expected output structure

The actual stories depend on the feeds at run time.

```text
1. [News headline]
   Summary: [What the source reports.]
   Source: [Publisher] — [article URL]
   Brand post idea: [A useful content concept inspired by the story.]
```

The model is asked for five bullets. If fewer than five distinct stories are
available, it should disclose the shortage instead of making up news.

## Daily operation

This starter version uses a manual daily trigger so a person can review the
digest before publishing. Each run saves a dated file in `digests/`. Windows
Task Scheduler can be used later to automate a scheduled script.

## Limitations

- RSS availability and feed contents are controlled by publishers.
- The agent summarises RSS-provided information; it does not independently
  fact-check the full articles.
- A small local model can make mistakes. Open the source links and verify
  claims before publishing.
- The sample is designed for technology. Change `RSS_FEEDS` in `feeds.py`
  to adapt it to fashion, food or fitness.
- This avoids paid model APIs, but is not fully offline on the first run.
