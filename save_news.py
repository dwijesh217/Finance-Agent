
import requests
import os
import json
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("NEWS_API_KEY")

# NewsAPI URL
url = "https://newsapi.org/v2/everything"

# Search for TCS news
params = {
    "q": '"Tata Consultancy Services" OR "TCS Ltd"',
    "language": "en",
    "sortBy": "publishedAt",
    "pageSize": 20
}

headers = {
    "X-Api-Key": API_KEY
}

if not API_KEY:
    print("Error: News API key not found!")

else:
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

            # Create data folder if it doesn't exist
            os.makedirs("data", exist_ok=True)

            # Save news articles
            with open("data/news_data.json", "w", encoding="utf-8") as file:
                json.dump(articles, file, indent=4, ensure_ascii=False)

            print("Financial News Retrieved Successfully!")
            print("Total Results:", data["totalResults"])
            print("Articles Saved:", len(articles))
            print("File Location: data/news_data.json")

        else:
            print("News API Error:", data.get("message", "Unknown error"))

    except requests.exceptions.RequestException as error:
        print("Connection Error:", error)
