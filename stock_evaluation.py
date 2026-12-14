
import yfinance as yf
import pandas as pd

from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt

# Download TCS historical data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Prepare dataset
df = data[["Close"]].copy()

df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

df.dropna(inplace=True)

# Input and target
X = df[["Previous_Close"]]
y = df["Close"]

# Chronological 80/20 split
split = int(len(df) * 0.8)

X_test = X.iloc[split:]
y_test = y.iloc[split:]

# Naive baseline: tomorrow's close = today's close
predictions = X_test["Previous_Close"]

mae = mean_absolute_error(y_test, predictions)
rmse = sqrt(mean_squared_error(y_test, predictions))

print("TCS STOCK BASELINE EVALUATION")
print("--------------------------------")
print("Testing Records:", len(X_test))
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
