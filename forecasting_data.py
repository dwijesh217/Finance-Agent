
import yfinance as yf
import pandas as pd

# Download stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Prepare dataset
df = data[["Close", "Volume"]].copy()

# Historical features
df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

# Previous day's volume
df["Previous_Volume"] = df["Volume"].shift(1)

# Moving averages using historical prices only
df["MA_5"] = df["Close"].shift(1).rolling(5).mean()
df["MA_10"] = df["Close"].shift(1).rolling(10).mean()

# Remove original current-day Volume
df.drop(columns=["Volume"], inplace=True)

df.dropna(inplace=True)

print("Forecasting Dataset Prepared!")
print(df.head())

print("\nDataset Shape:", df.shape)
print("\nFeatures:", df.columns.tolist())
