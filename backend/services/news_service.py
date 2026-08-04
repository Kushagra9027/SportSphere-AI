import os
import requests
from typing import Dict, Any, List
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

def get_sports_news() -> Dict[str, List[Dict[str, Any]]]:
    """Fetches and interleaves latest cricket and football articles from NewsAPI."""
    if not NEWS_API_KEY:
        return {"news": []}

    cricket_url = (
        f"https://newsapi.org/v2/everything?"
        f"q=cricket"
        f"&pageSize=5"
        f"&apiKey={NEWS_API_KEY}"
    )

    football_url = (
        f"https://newsapi.org/v2/everything?"
        f"q=soccer"
        f"&pageSize=5"
        f"&apiKey={NEWS_API_KEY}"
    )

    try:
        cricket_res = requests.get(cricket_url, timeout=5)
        football_res = requests.get(football_url, timeout=5)

        cricket_articles = cricket_res.json().get("articles", []) if cricket_res.status_code == 200 else []
        football_articles = football_res.json().get("articles", []) if football_res.status_code == 200 else []
    except Exception:
        # Fallback to empty news in case of connection errors or API timeout
        return {"news": []}

    news = []
    max_len = max(len(cricket_articles), len(football_articles))

    for i in range(max_len):
        if i < len(cricket_articles):
            article = cricket_articles[i]
            news.append({
                "title": article.get("title"),
                "url": article.get("url"),
                "image": article.get("urlToImage"),
                "source": article.get("source", {}).get("name") if article.get("source") else None,
                "sport": "Cricket"
            })

        if i < len(football_articles):
            article = football_articles[i]
            news.append({
                "title": article.get("title"),
                "url": article.get("url"),
                "image": article.get("urlToImage"),
                "source": article.get("source", {}).get("name") if article.get("source") else None,
                "sport": "Football"
            })

    return {"news": news}
