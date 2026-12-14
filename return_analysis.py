
import yfinance as yf
import pandas as pd

# Download TCS stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="1y")

if data.empty:
    print("Unable to retrieve stock data.")
    raise SystemExit

# Calculate daily returns
df = data[["Close"]].copy()

df["Previous_Close"] = df["Close"].shift(1)

df["Daily_Return"] = (
    (df["Close"] - df["Previous_Close"])
    / df["Previous_Close"]
) * 100

df.dropna(inplace=True)

print("TCS DAILY RETURN ANALYSIS")
print("------------------------------")

print(df.head())

print("\nAverage Daily Return:",
      round(df["Daily_Return"].mean(), 4), "%")

print("Maximum Daily Return:",
      round(df["Daily_Return"].max(), 4), "%")

print("Minimum Daily Return:",
      round(df["Daily_Return"].min(), 4), "%")
