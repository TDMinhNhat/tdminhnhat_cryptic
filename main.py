import hashlib
import math
import os
import re
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from google import genai
from markdownify import markdownify as md

load_dotenv()

BASE = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"
SEARCH = "https://support.optisigns.com/api/v2/help_center/articles/search.json"
EXTRA_QUERIES = ["youtube"]
OUT = Path("articles")

CHUNK_MAX_TOKENS = 400
CHUNK_OVERLAP_TOKENS = 50


def get_articles(limit=40, extra_per_query=5):
    articles, url = [], BASE
    while url and len(articles) < limit:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        data = r.json()
        articles += [a for a in data["articles"] if not a.get("draft")]
        url = data.get("next_page")
    result = articles[:limit]

    seen = {a["id"] for a in result}
    for q in EXTRA_QUERIES:
        r = requests.get(
            SEARCH,
            params={"query": q, "locale": "en-us", "per_page": extra_per_query},
            timeout=30,
        )
        r.raise_for_status()
        for a in r.json().get("results", []):
            if a["id"] not in seen and not a.get("draft"):
                result.append(a)
                seen.add(a["id"])
    return result


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def to_markdown(article):
    body = md(article["body"] or "", heading_style="ATX", strip=["script", "style"])
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return f"# {article['title'].strip()}\n\nArticle URL: {article['html_url']}\n\n{body}\n"


def content_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def get_store(client):
    name = os.getenv("FILE_SEARCH_STORE")
    if name:
        return name
    store = client.file_search_stores.create(config={"display_name": "support-docs"})
    print(f"Created store. Add this line to .env:\nFILE_SEARCH_STORE={store.name}")
    return store.name


def estimate_chunks(path):
    tokens = len(path.read_text(encoding="utf-8")) / 4
    step = CHUNK_MAX_TOKENS - CHUNK_OVERLAP_TOKENS
    return 1 if tokens <= CHUNK_MAX_TOKENS else math.ceil((tokens - CHUNK_OVERLAP_TOKENS) / step)


def list_store_docs(client, store_name):
    docs = {}
    for d in client.file_search_stores.documents.list(parent=store_name):
        stem = (d.display_name or "").removesuffix(".md")
        if "--" in stem:
            slug, h = stem.rsplit("--", 1)
            docs[slug] = (d.name, h)
    return docs


def upload_one(client, store_name, path, display_name, timeout=180):
    start = time.time()
    op = client.file_search_stores.upload_to_file_search_store(
        file_search_store_name=store_name,
        file=str(path),
        config={
            "display_name": display_name,
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": CHUNK_MAX_TOKENS,
                    "max_overlap_tokens": CHUNK_OVERLAP_TOKENS,
                }
            },
        },
    )
    while not op.done:
        if time.time() - start > timeout:
            raise TimeoutError(f"timeout after {timeout}s")
        time.sleep(3)
        op = client.operations.get(op)


def sync(client, store_name, articles):
    existing = list_store_docs(client, store_name)
    added = updated = skipped = failed = 0
    embedded = []
    for a in articles:
        slug = slugify(a["title"])
        text = to_markdown(a)
        h = content_hash(text)
        path = OUT / f"{slug}.md"
        path.write_text(text, encoding="utf-8")
        old = existing.get(slug)
        if old and old[1] == h:
            skipped += 1
            continue
        try:
            if old:
                client.file_search_stores.documents.delete(name=old[0], config={"force": True})
            upload_one(client, store_name, path, f"{slug}--{h}.md")
            embedded.append(path)
            if old:
                updated += 1
            else:
                added += 1
        except Exception as e:
            failed += 1
            print(f"FAILED {path.name}: {repr(e)[:300]}")

    est = sum(estimate_chunks(p) for p in embedded)
    print(f"added={added} updated={updated} skipped={skipped} failed={failed} | "
          f"embedded files={len(embedded)}, ~chunks={est} (estimated)")


def main():
    OUT.mkdir(exist_ok=True)
    client = genai.Client()
    store_name = get_store(client)
    sync(client, store_name, get_articles())


if __name__ == "__main__":
    main()