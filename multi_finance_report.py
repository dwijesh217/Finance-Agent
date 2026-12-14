
import os
import json
from datetime import datetime

import yfinance as yf
from config import COMPANIES

print("FINANCE AGENT - FINANCIAL REPORT")
print("--------------------------------")

# Display available companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

# Select company
company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

company_name = company["name"]
ticker = company["ticker"]

print("\nGenerating report for:", company_name)

# Retrieve stock information
stock = yf.Ticker(ticker)
data = stock.history(period="1y")

if data.empty or len(data) < 2:
    print("Unable to retrieve sufficient stock data.")
    raise SystemExit

latest_price = float(data["Close"].iloc[-1])
previous_price = float(data["Close"].iloc[-2])

daily_change = (
    (latest_price - previous_price) / previous_price
) * 100

# Load sentiment results
sentiment_file = f"data/{company_symbol.lower()}_sentiment.json"

# Earlier TCS results use a different filename
if company_symbol == "TCS" and not os.path.exists(sentiment_file):
    sentiment_file = "data/sentiment_results.json"

sentiment_results = []

if os.path.exists(sentiment_file):
    with open(sentiment_file, "r", encoding="utf-8") as file:
        sentiment_results = json.load(file)

# Prepare financial report
report = {
    "company": company_name,
    "ticker": ticker,
    "generated_at": datetime.now().isoformat(timespec="seconds"),
    "stock_information": {
        "latest_close": round(latest_price, 2),
        "previous_close": round(previous_price, 2),
        "daily_change_percent": round(daily_change, 2)
    },
    "news_sentiment": sentiment_results
}

# Save report
os.makedirs("data", exist_ok=True)

output_file = f"data/{company_symbol.lower()}_finance_report.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

# Display report
print("\n================================")
print("FINANCIAL REPORT")
print("================================")

print("Company:", company_name)
print("Ticker:", ticker)

print("\nStock Information")
print("Latest Close:", round(latest_price, 2))
print("Previous Close:", round(previous_price, 2))
print("Daily Change:", round(daily_change, 2), "%")

print("\nNews Sentiment")
print("Articles Analysed:", len(sentiment_results))

if sentiment_results:
    for result in sentiment_results:
        print("\nArticle:", result.get("title", "No title"))
        print(result.get("sentiment_analysis", "No analysis"))
else:
    print("No sentiment results available for this company.")

print("\n================================")
print("FINANCIAL REPORT SAVED")
print("================================")
print("File:", output_file)
