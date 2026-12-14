
import requests
import os
from dotenv import load_dotenv
from config import COMPANIES

load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")

if not API_KEY:
    print("News API key not found!")
    raise SystemExit

print("FINANCE AGENT - NEWS RETRIEVAL")
print("--------------------------------")

# Display companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]
company_name = company["name"]

print("\nSelected Company:", company_name)

# NewsAPI request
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

        print("\nNews Retrieved Successfully!")
        print("Total Results:", data["totalResults"])
        print("Articles Retrieved:", len(articles))

        for article in articles:
            print("\n----------------------------")
            print("Title:", article.get("title"))
            print("Source:", article.get("source", {}).get("name"))
            print("Published:", article.get("publishedAt"))
            print("Description:", article.get("description"))

    else:
        print("News API Error:", data.get("message", "Unknown error"))

except requests.exceptions.RequestException as error:
    print("Connection Error:", error)
