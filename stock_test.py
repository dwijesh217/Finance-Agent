
import yfinance as yf

# Select a stock
ticker = "TCS.NS"

# Download the last 1 month of stock data
stock = yf.Ticker(ticker)
data = stock.history(period="2y")

# Display stock data
print("Stock Data Retrieved Successfully!")
print(data)

# Display the latest closing price
latest_price = data["Close"].iloc[-1]

print("\nLatest Closing Price:", latest_price)

import matplotlib.pyplot as plt

# Plot closing prices
plt.figure(figsize=(12, 6))

plt.plot(data.index, data["Close"], label="TCS Closing Price")

plt.title("TCS Stock Price - Last 2 Years")
plt.xlabel("Date")
plt.ylabel("Stock Price (INR)")

plt.legend()
plt.grid(True)

plt.savefig("tcs_stock_chart.png")

print("Stock graph saved successfully!")
