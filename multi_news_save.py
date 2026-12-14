
import requests
import os
import json
from dotenv import load_dotenv
from config import COMPANIES

load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")

if not API_KEY:
    print("News API key not found!")
    raise SystemExit

# Display companies
print("FINANCE AGENT - SAVE COMPANY NEWS")
print("--------------------------------")

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]
company_name = company["name"]

print("\nSelected Company:", company_name)

# Retrieve news
url = "https://newsapi.org/v2/everything"

params = {
    "q": f'"{company_name}"',
    "language": "en",
    "sortBy": "publishedAt",
    "pageSize": 10
}

headers = {
    "X-Api-Key": API_KEY
}

try:
    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=20
    )

    data = response.json()

    if response.status_code == 200 and data.get("status") == "ok":

        articles = data.get("articles", [])

        if not articles:
            print("No news articles found.")
            raise SystemExit

        # Create data folder if necessary
        os.makedirs("data", exist_ok=True)

        # Generate company-specific filename
        filename = f"data/{company_symbol.lower()}_news.json"

        # Save articles
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(
                articles,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nNews Saved Successfully!")
        print("Articles Saved:", len(articles))
        print("File Location:", filename)

    else:
        print("News API Error:", data.get("message", "Unknown error"))

except requests.exceptions.RequestException as error:
    print("Connection Error:", error)
