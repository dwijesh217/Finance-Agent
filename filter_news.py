
import json
import re

# Read retrieved news
with open("data/news_data.json", "r", encoding="utf-8") as file:
    articles = json.load(file)

filtered_articles = []

for article in articles:

    # Combine important text fields
    text = " ".join([
        article.get("title") or "",
        article.get("description") or "",
        article.get("content") or ""
    ])

    # Check whether the article mentions TCS
    if (
        "tata consultancy services" in text.lower()
        or re.search(r"\bTCS\b", text, re.IGNORECASE)
    ):
        filtered_articles.append(article)

# Save filtered news
with open("data/tcs_news.json", "w", encoding="utf-8") as file:
    json.dump(filtered_articles, file, indent=4, ensure_ascii=False)

print("News Filtering Completed!")
print("Original Articles:", len(articles))
print("TCS Related Articles:", len(filtered_articles))
print("Saved File: data/tcs_news.json")
