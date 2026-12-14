
import yfinance as yf

ticker = "INFY.NS"

print("Testing Yahoo Finance connection...")

stock = yf.Ticker(ticker)
data = stock.history(period="3mo")

if data.empty:
    print("No stock data received.")
else:
    print("Stock data retrieved successfully!")
    print("\nLatest records:")
    print(data.tail())

    print("\nLatest Closing Price:", data["Close"].iloc[-1])
