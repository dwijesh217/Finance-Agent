
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Download TCS data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="1y")

if data.empty:
    print("Unable to retrieve stock data.")
    raise SystemExit

# Calculate daily returns
df = data[["Close"]].copy()

df["Daily_Return"] = df["Close"].pct_change() * 100
df.dropna(inplace=True)

# Create graph
plt.figure(figsize=(12, 6))

plt.plot(
    df.index,
    df["Daily_Return"],
    label="Daily Returns"
)

plt.axhline(y=0, linestyle="--")

plt.title("TCS Daily Stock Returns")
plt.xlabel("Date")
plt.ylabel("Daily Return (%)")

plt.legend()
plt.grid(True)

plt.savefig("tcs_daily_returns.png")

print("Daily Return Graph Saved Successfully!")
print("File: tcs_daily_returns.png")
