
import yfinance as yf
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestRegressor

# Download stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Prepare dataset
df = data[["Close"]].copy()
df["Previous_Close"] = df["Close"].shift(1)
df.dropna(inplace=True)

# Input and output
X = df[["Previous_Close"]]
y = df["Close"]

# Create and train Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X, y)

# Save trained model
joblib.dump(model, "models/random_forest_model.pkl")

print("Random Forest model saved successfully!")
