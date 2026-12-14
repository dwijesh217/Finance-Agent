
import json
import yfinance as yf

# Read sentiment results
with open("data/sentiment_results.json", "r", encoding="utf-8") as file:
    sentiments = json.load(file)

# Retrieve latest stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="5d")

if data.empty:
    print("Unable to retrieve stock data.")
    raise SystemExit

latest_price = data["Close"].iloc[-1]
previous_price = data["Close"].iloc[-2]

daily_change = (
    (latest_price - previous_price) / previous_price
) * 100

# Display report
print("\n================================")
print("       TCS FINANCIAL REPORT")
print("================================")

print("\nLATEST STOCK INFORMATION")
print("Latest Closing Price:", round(latest_price, 2))
print("Previous Closing Price:", round(previous_price, 2))
print("Daily Change:", round(daily_change, 2), "%")

print("\nFINANCIAL NEWS SENTIMENT")

if not sentiments:
    print("No sentiment results available.")
else:
    for article in sentiments:
        print("\nArticle:", article["title"])
        print(article["sentiment_analysis"])

print("\n================================")
print("          REPORT COMPLETED")
print("================================")
