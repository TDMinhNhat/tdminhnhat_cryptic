import re
from pathlib import Path

import requests
from markdownify import markdownify as md

BASE = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json"
OUT = Path("articles")

def get_articles(limit = 40):
    articles, url = [], f"{BASE}"
    while url and len(articles) < limit:
        r = requests.get(url, timeout=30)
        r.raise_for_status()

        data = r.json()
        articles += [a for a in data["articles"] if not a.get("draft")]

        url = data.get("next_page")
    return articles[:limit]

def slugify(text):
    return re.sub(r"[^\w\s-]", "", text).strip().lower()

def to_markdown(article):
    body = md(article["body"] or "", heading_style="ATX", strip=["script", "style"])
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return f"# {article['title']}\n\nArticle URL: {article['html_url']}\n\n{body}\n"


def main():
    OUT.mkdir(exist_ok=True)
    articles = get_articles()
    for a in articles:
        path = OUT / f"{slugify(a['title'])}.md"
        path.write_text(to_markdown(a), encoding="utf-8")

if __name__ == "__main__":
    main()