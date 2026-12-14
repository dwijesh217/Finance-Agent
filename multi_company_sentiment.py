
import json
import os
from config import COMPANIES

print("FINANCE AGENT - MULTI-COMPANY SENTIMENT COMPARISON")
print("-------------------------------------------------")

company_results = []

# Analyse all configured companies
for symbol, details in COMPANIES.items():

    input_file = f"data/{symbol.lower()}_overall_sentiment.json"

    if not os.path.exists(input_file):
        print(f"\nSentiment report not found for {details['name']}")
        continue

    with open(input_file, "r", encoding="utf-8") as file:
        report = json.load(file)

    company_results.append({
        "symbol": symbol,
        "company": details["name"],
        "score": report["sentiment_score"],
        "sentiment": report["overall_sentiment"],
        "total_articles": report["total_articles"]
    })

# Check results
if not company_results:
    print("\nNo company sentiment reports available.")
    raise SystemExit

# Sort by sentiment score
company_results.sort(
    key=lambda item: item["score"],
    reverse=True
)

# Display comparison
print("\n================================")
print("COMPANY SENTIMENT COMPARISON")
print("================================")

print(
    f"{'Company':<15}"
    f"{'Score':<12}"
    f"{'Sentiment':<15}"
    f"{'Articles':<10}"
)

print("-" * 52)

for result in company_results:
    print(
        f"{result['symbol']:<15}"
        f"{result['score']:<12}"
        f"{result['sentiment']:<15}"
        f"{result['total_articles']:<10}"
    )

# Identify highest and lowest sentiment
best_company = company_results[0]
worst_company = company_results[-1]

print("\n================================")
print("COMPARISON SUMMARY")
print("================================")

print(
    "Highest Sentiment:",
    best_company["company"],
    f"({best_company['score']})"
)

print(
    "Lowest Sentiment:",
    worst_company["company"],
    f"({worst_company['score']})"
)

# Save comparison
output_file = "data/multi_company_sentiment.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(company_results, file, indent=4)

print("\nComparison Saved Successfully!")
print("File:", output_file)
