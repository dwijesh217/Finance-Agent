
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from config import COMPANIES

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Gemini API key not found!")
    raise SystemExit

# Select company
print("FINANCE AGENT - STRUCTURED SENTIMENT ANALYSIS")
print("----------------------------------------------")

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]
company_name = company["name"]

print("\nSelected Company:", company_name)

# Load filtered company news
news_file = f"data/{company_symbol.lower()}_unique_news.json"

if not os.path.exists(news_file):
    print("Relevant news file not found:", news_file)
    print("Run news_relevance_filter.py first.")
    raise SystemExit

with open(news_file, "r", encoding="utf-8") as file:
    articles = json.load(file)

if not articles:
    print("No relevant news articles available.")
    raise SystemExit

print("Relevant Articles Found:", len(articles))

# Connect Gemini
client = genai.Client(api_key=API_KEY)

sentiment_results = []

for article in articles:

    title = article.get("title") or ""
    description = article.get("description") or ""
    content = article.get("content") or ""

    prompt = f"""
    You are a financial news analysis assistant.

    Analyse this article in relation to {company_name}.

    Title: {title}
    Description: {description}
    Content: {content}

    Return ONLY a valid JSON object with these four keys:

    {{
        "sentiment": "Positive, Negative, or Neutral",
        "reason": "Explain the sentiment",
        "business_impact": "Explain the possible business impact",
        "summary": "Summarize the article in 3 sentences"
    }}

    Important:
    - Use only information supported by the article.
    - Do not invent financial figures.
    - Distinguish direct and indirect company impact.
    - Do not guarantee stock price movements.
    - If the article does not establish a meaningful company impact,
      use Neutral sentiment and explain why.
    - Return JSON only. Do not use Markdown code blocks.
    """

    response = None

    # Gemini request with automatic retry
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            break

        except Exception as error:
            print(f"Gemini attempt {attempt + 1} failed:", error)

            if attempt < 2:
                print("Retrying after 5 seconds...")
                time.sleep(5)

    if response is None:
        print("Gemini unavailable. Skipping this article.")
        continue

    # Convert Gemini response into structured JSON
    try:
        analysis = json.loads(response.text)

        sentiment = analysis.get("sentiment", "Neutral")

        if sentiment not in ["Positive", "Negative", "Neutral"]:
            sentiment = "Neutral"

        result = {
            "company": company_name,
            "title": title,
            "url": article.get("url", ""),
            "sentiment": sentiment,
            "reason": analysis.get("reason", ""),
            "business_impact": analysis.get("business_impact", ""),
            "summary": analysis.get("summary", "")
        }

        sentiment_results.append(result)

        print("\n----------------------------")
        print("Article:", title)
        print("Sentiment:", result["sentiment"])
        print("Reason:", result["reason"])
        print("Business Impact:", result["business_impact"])
        print("Summary:", result["summary"])

    except (json.JSONDecodeError, AttributeError, TypeError) as error:
        print("Unable to process Gemini JSON response:", error)
        print("Skipping this article.")

# Save structured sentiment results
output_file = f"data/{company_symbol.lower()}_sentiment.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        sentiment_results,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n================================")
print("STRUCTURED SENTIMENT ANALYSIS COMPLETED")
print("================================")
print("Articles Analysed:", len(sentiment_results))
print("Results Saved:", output_file)
