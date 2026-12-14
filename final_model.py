
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt

# Download stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Prepare dataset
df = data[["Close", "Volume"]].copy()

# Create historical features
df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

df["Previous_Volume"] = df["Volume"].shift(1)

df["MA_5"] = df["Close"].shift(1).rolling(5).mean()
df["MA_10"] = df["Close"].shift(1).rolling(10).mean()

df.drop(columns=["Volume"], inplace=True)
df.dropna(inplace=True)

# Input features
features = [
    "Previous_Close",
    "Close_2_Days_Ago",
    "Close_3_Days_Ago",
    "Previous_Volume",
    "MA_5",
    "MA_10"
]

X = df[features]
y = df["Close"]

# Chronological split
split = int(len(df) * 0.8)

X_train = X.iloc[:split]
X_test = X.iloc[split:]

y_train = y.iloc[:split]
y_test = y.iloc[split:]

# Train model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Predict
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = sqrt(mean_squared_error(y_test, predictions))

# Naive baseline
baseline_predictions = X_test["Previous_Close"]

baseline_mae = mean_absolute_error(y_test, baseline_predictions)
baseline_rmse = sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

print("Final Forecasting Model Trained!")

print("\nRandom Forest Results")
print("MAE:", mae)
print("RMSE:", rmse)

print("\nNaive Baseline Results")
print("MAE:", baseline_mae)
print("RMSE:", baseline_rmse)
