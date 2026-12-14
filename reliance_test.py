
import yfinance as yf

ticker = "RELIANCE.NS"

print("Testing Reliance stock data...")

try:
    stock = yf.Ticker(ticker)
    data = stock.history(period="1y")

    if data.empty:
        print("No stock data received from Yahoo Finance.")
    else:
        print("Stock Data Retrieved Successfully!")
        print("\nLatest Records:")
        print(data.tail())

        print("\nLatest Closing Price:",
              round(data["Close"].iloc[-1], 2))

except Exception as error:
    print("Error:", error)
