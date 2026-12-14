
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt

# Download TCS historical data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

if data.empty:
    print("Unable to retrieve stock data.")
    raise SystemExit

# Feature engineering
df = data[["Close", "Volume"]].copy()

df["Previous_Close"] = df["Close"].shift(1)
df["Close_2_Days_Ago"] = df["Close"].shift(2)
df["Close_3_Days_Ago"] = df["Close"].shift(3)

df["Previous_Volume"] = df["Volume"].shift(1)

df["MA_5"] = df["Close"].shift(1).rolling(5).mean()
df["MA_10"] = df["Close"].shift(1).rolling(10).mean()

df.drop(columns=["Volume"], inplace=True)
df.dropna(inplace=True)

# Input features and target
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

# Chronological 80/20 split
split = int(len(df) * 0.8)

X_train = X.iloc[:split]
X_test = X.iloc[split:]

y_train = y.iloc[:split]
y_test = y.iloc[split:]

# Train Random Forest
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Random Forest predictions
rf_predictions = model.predict(X_test)

# Naive baseline predictions
baseline_predictions = X_test["Previous_Close"]

# Evaluate Random Forest
rf_mae = mean_absolute_error(y_test, rf_predictions)
rf_rmse = sqrt(mean_squared_error(y_test, rf_predictions))

# Evaluate baseline
baseline_mae = mean_absolute_error(
    y_test, baseline_predictions
)

baseline_rmse = sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

# Display results
print("STOCK MODEL COMPARISON")
print("------------------------------")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nRandom Forest:")
print("MAE:", round(rf_mae, 2))
print("RMSE:", round(rf_rmse, 2))

print("\nNaive Baseline:")
print("MAE:", round(baseline_mae, 2))
print("RMSE:", round(baseline_rmse, 2))

if rf_mae < baseline_mae:
    print("\nRandom Forest performed better on MAE.")
else:
    print("\nNaive Baseline performed better on MAE.")
