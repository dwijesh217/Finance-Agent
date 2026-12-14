
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt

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

# Select input features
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

# Chronological train-test split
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

# Predictions
predictions = model.predict(X_test)

# Evaluation
mae = mean_absolute_error(y_test, predictions)
rmse = sqrt(mean_squared_error(y_test, predictions))

print("Improved Random Forest Training Successful!")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nImproved Model Results")
print("MAE:", mae)
print("RMSE:", rmse)
