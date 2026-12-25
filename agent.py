from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
import re
import feedparser
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from feeds import RSS_FEEDS

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"

def clean_html(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\\s+", " ", value).strip()

def parse_date(entry):
    for key in ("published", "updated"):
        try:
            dt = parsedate_to_datetime(entry.get(key, ""))
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except (TypeError, ValueError, OverflowError):
            pass
    return datetime.now(timezone.utc)

def fetch_articles(max_per_feed=8):
    articles, status = [], []
    for feed in RSS_FEEDS:
        parsed = feedparser.parse(feed["url"])
        count = 0
        for entry in parsed.entries[:max_per_feed]:
            title, link = clean_html(entry.get("title", "")), entry.get("link", "")
            if not title or not link:
                continue
            articles.append({
                "source": feed["name"], "title": title, "link": link,
                "summary": clean_html(entry.get("summary", entry.get("description", "")))[:1600],
                "published": parse_date(entry)
            })
            count += 1
        status.append({"source": feed["name"], "entries": count, "feed_error": bool(parsed.bozo)})
    unique = {a["link"]: a for a in articles}
    return sorted(unique.values(), key=lambda a: a["published"], reverse=True), status

@lru_cache(maxsize=1)
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype="auto", device_map="auto")
    return tokenizer, model

def generate_text(system, user, max_new_tokens=850):
    tokenizer, model = load_model()
    messages = [{"role":"system","content":system},{"role":"user","content":user}]
    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        output = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()

def build_digest(articles, digest_date=None):
    if not articles:
        raise ValueError("No articles retrieved. Check your internet connection and RSS feeds.")
    date = digest_date or datetime.now().astimezone().strftime("%Y-%m-%d")
    selected = articles[:12]
    context = "\\n\\n".join(
        f"ARTICLE {i+1}\\nSource: {a['source']}\\nTitle: {a['title']}\\n"
        f"Published: {a['published'].isoformat()}\\nSummary: {a['summary']}\\nURL: {a['link']}"
        for i, a in enumerate(selected)
    )
    system = """You are an editorial research assistant for a technology brand.
Use ONLY the supplied RSS information. Do not invent facts, numbers, quotes or events.
Write exactly five numbered bullets. Each bullet needs a short headline, a concise
factual summary, publisher and supplied URL, and one clearly labelled idea for a
technology brand to post about. Do not repeat stories. If fewer than five distinct
stories are available, say so rather than inventing news."""
    return generate_text(system, f"Create the technology news digest for {date}.\\n\\n{context}")

def save_digest(markdown, digest_date=None):
    from pathlib import Path
    date = digest_date or datetime.now().astimezone().strftime("%Y-%m-%d")
    folder = Path(__file__).with_name("digests")
    folder.mkdir(exist_ok=True)
    path = folder / f"tech-digest-{date}.md"
    path.write_text(markdown, encoding="utf-8")
    return path
