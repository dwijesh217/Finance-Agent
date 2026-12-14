
import json
import yfinance as yf
from datetime import datetime

# Load sentiment results
with open("data/sentiment_results.json", "r", encoding="utf-8") as file:
    sentiments = json.load(file)

# Retrieve stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="5d")

if len(data) < 2:
    print("Insufficient stock data.")
    raise SystemExit

latest_price = float(data["Close"].iloc[-1])
previous_price = float(data["Close"].iloc[-2])

daily_change = (
    (latest_price - previous_price) / previous_price
) * 100

# Create financial report
report = {
    "company": "TCS",
    "ticker": "TCS.NS",
    "generated_at": datetime.now().isoformat(),
    "stock_information": {
        "latest_closing_price": round(latest_price, 2),
        "previous_closing_price": round(previous_price, 2),
        "daily_change_percent": round(daily_change, 2)
    },
    "news_sentiment": sentiments
}

# Save report
with open("data/finance_report.json", "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

print("Financial Report Saved Successfully!")
print("File: data/finance_report.json")
