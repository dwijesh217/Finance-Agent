
import yfinance as yf
import pandas as pd

# Download stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Select required columns
df = data[["Close", "Volume"]].copy()

# Create historical price features
df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

# Calculate moving averages using past prices only
df["MA_5"] = df["Close"].shift(1).rolling(window=5).mean()
df["MA_10"] = df["Close"].shift(1).rolling(window=10).mean()

# Remove missing values
df.dropna(inplace=True)

print("Feature Engineering Completed!")
print("\nPrepared Dataset:")
print(df.head())

print("\nDataset Shape:", df.shape)
print("\nAvailable Features:")
print(df.columns.tolist())
