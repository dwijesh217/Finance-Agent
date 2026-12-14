
import requests
import os
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")

# NewsAPI endpoint
url = "https://newsapi.org/v2/everything"

# Search parameters
params = {
    "q": '"Tata Consultancy Services" OR TCS stock OR TCS shares',
    "language": "en",
    "sortBy": "publishedAt",
    "pageSize": 5
}

# API authentication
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
            print("Financial News Retrieved Successfully!")
            print("Total Results:", data["totalResults"])

            for article in data["articles"]:
                print("\n----------------------------")
                print("Title:", article["title"])
                print("Source:", article["source"]["name"])
                print("Published:", article["publishedAt"])
                print("Description:", article["description"])
                print("URL:", article["url"])

        else:
            print("News API Error:", data.get("message", "Unknown error"))

    except requests.exceptions.RequestException as error:
        print("Connection Error:", error)
