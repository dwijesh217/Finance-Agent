
import yfinance as yf
import pandas as pd

ticker = "TCS.NS"

stock = yf.Ticker(ticker)
data = stock.history(period="2y")

# Select closing price
df = data[["Close"]].copy()

# Add previous day's closing price
df["Previous_Close"] = df["Close"].shift(1)

# Remove missing values
df.dropna(inplace=True)

print("Prepared Dataset:")
print(df.head())

print("\nDataset Shape:", df.shape)
