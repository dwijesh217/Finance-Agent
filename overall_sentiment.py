
import json
from config import COMPANIES

print("FINANCE AGENT - OVERALL SENTIMENT SCORING")
print("-----------------------------------------")

# Display companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

# Load sentiment results
input_file = f"data/{company_symbol.lower()}_sentiment.json"

try:
    with open(input_file, "r", encoding="utf-8") as file:
        articles = json.load(file)

except FileNotFoundError:
    print("Sentiment file not found:", input_file)
    raise SystemExit

if not articles:
    print("No sentiment results available.")
    raise SystemExit

# Count sentiment categories
positive = 0
negative = 0
neutral = 0

for article in articles:

    sentiment = article.get("sentiment", "Neutral").strip().capitalize()

    if sentiment == "Positive":
        positive += 1

    elif sentiment == "Negative":
        negative += 1

    else:
        neutral += 1

# Calculate sentiment score
total = len(articles)

sentiment_score = (
    (positive - negative) / total
) * 100

# Classify overall sentiment
if sentiment_score > 20:
    overall_sentiment = "Positive"

elif sentiment_score < -20:
    overall_sentiment = "Negative"

else:
    overall_sentiment = "Neutral"

# Prepare report
report = {
    "company": company["name"],
    "total_articles": total,
    "positive_articles": positive,
    "negative_articles": negative,
    "neutral_articles": neutral,
    "sentiment_score": round(sentiment_score, 2),
    "overall_sentiment": overall_sentiment
}

# Save report
output_file = f"data/{company_symbol.lower()}_overall_sentiment.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

# Display results
print("\n================================")
print("OVERALL SENTIMENT REPORT")
print("================================")

print("Company:", company["name"])
print("Total Articles:", total)
print("Positive Articles:", positive)
print("Negative Articles:", negative)
print("Neutral Articles:", neutral)

print("\nSentiment Score:", round(sentiment_score, 2))
print("Overall Sentiment:", overall_sentiment)

print("\nReport Saved Successfully!")
print("File:", output_file)
