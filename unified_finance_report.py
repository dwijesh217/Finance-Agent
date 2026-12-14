
import os
import json
from datetime import datetime

import yfinance as yf

from config import COMPANIES
from stock_forecasting import forecast_stock

print("FINANCE AGENT - UNIFIED FINANCIAL REPORT")
print("----------------------------------------")

# --------------------------------
# 1. COMPANY SELECTION
# --------------------------------

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

company_name = company["name"]
ticker = company["ticker"]

print("\nGenerating unified report for:", company_name)

# --------------------------------
# 2. STOCK INFORMATION
# --------------------------------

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

stock_information = {
    "latest_close": round(latest_price, 2),
    "previous_close": round(previous_price, 2),
    "daily_change_percent": round(daily_change, 2)
}

# --------------------------------
# 3. STRUCTURED NEWS SENTIMENT
# --------------------------------

sentiment_file = (
    f"data/{company_symbol.lower()}_sentiment.json"
)

sentiment_results = []

if os.path.exists(sentiment_file):
    with open(sentiment_file, "r", encoding="utf-8") as file:
        sentiment_results = json.load(file)
else:
    print("Sentiment file not found:", sentiment_file)

# --------------------------------
# 4. OVERALL SENTIMENT
# --------------------------------

overall_sentiment_file = (
    f"data/{company_symbol.lower()}_overall_sentiment.json"
)

overall_sentiment = {}

if os.path.exists(overall_sentiment_file):
    with open(overall_sentiment_file, "r", encoding="utf-8") as file:
        overall_sentiment = json.load(file)
else:
    print("Overall sentiment file not found!")

# --------------------------------
# 5. STOCK FORECASTING
# --------------------------------

print("\nRunning stock forecasting model...")

forecast_results = forecast_stock(ticker)

if forecast_results:
    print("\nSTOCK FORECASTING RESULTS")

    for key, value in forecast_results.items():
        print(key, ":", value)
else:
    print("Stock forecast unavailable.")

# --------------------------------
# 6. COMBINE UNIFIED REPORT
# --------------------------------

report = {
    "company": company_name,
    "ticker": ticker,
    "generated_at": datetime.now().isoformat(timespec="seconds"),

    "stock_information": stock_information,

    "overall_sentiment": overall_sentiment,

    "news_sentiment": sentiment_results,

    "stock_forecast": forecast_results
}

# --------------------------------
# 7. SAVE REPORT
# --------------------------------

os.makedirs("data", exist_ok=True)

output_file = (
    f"data/{company_symbol.lower()}_unified_report.json"
)

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4, ensure_ascii=False)

# --------------------------------
# 8. DISPLAY UNIFIED REPORT
# --------------------------------

print("\n================================")
print("UNIFIED FINANCIAL REPORT")
print("================================")

print("Company:", company_name)
print("Ticker:", ticker)

print("\nSTOCK INFORMATION")
print("Latest Close:", stock_information["latest_close"])
print("Previous Close:", stock_information["previous_close"])
print("Daily Change:", stock_information["daily_change_percent"], "%")

print("\nOVERALL NEWS SENTIMENT")

if overall_sentiment:
    print("Score:", overall_sentiment.get("sentiment_score"))
    print("Sentiment:", overall_sentiment.get("overall_sentiment"))
else:
    print("No overall sentiment available.")

print("\nNEWS ARTICLES ANALYSED:", len(sentiment_results))

for result in sentiment_results:
    print("\nArticle:", result.get("title", "No title"))
    print("Sentiment:", result.get("sentiment", "Unknown"))
    print("Reason:", result.get("reason", "Not available"))
    print("Business Impact:", result.get("business_impact", "Not available"))

print("\nSTOCK FORECAST")

if forecast_results:
    print("Predicted Next Close:",
          forecast_results["predicted_next_close"])

    print("Random Forest MAE:",
          forecast_results["model_mae"])

    print("Random Forest RMSE:",
          forecast_results["model_rmse"])

    print("Baseline MAE:",
          forecast_results["baseline_mae"])

    print("Baseline RMSE:",
          forecast_results["baseline_rmse"])
else:
    print("Forecast unavailable.")

# --------------------------------
# 9. FINAL STATUS
# --------------------------------

print("\n================================")
print("UNIFIED REPORT SAVED")
print("================================")

print("File:", output_file)
