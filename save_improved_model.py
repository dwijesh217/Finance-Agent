
import yfinance as yf
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor

# Download stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Feature engineering
df = data[["Close", "Volume"]].copy()

df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

df["MA_5"] = df["Close"].shift(1).rolling(5).mean()
df["MA_10"] = df["Close"].shift(1).rolling(10).mean()

df.dropna(inplace=True)

# Input features
features = [
    "Volume",
    "Previous_Close",
    "Close_2_Days_Ago",
    "Close_3_Days_Ago",
    "MA_5",
    "MA_10"
]

X = df[features]
y = df["Close"]

# Create model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X, y)

# Save model
joblib.dump(model, "models/improved_random_forest.pkl")

print("Improved model saved successfully!")
