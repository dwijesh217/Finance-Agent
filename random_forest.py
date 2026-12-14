
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt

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

# Make predictions
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = sqrt(mean_squared_error(y_test, predictions))

print("Random Forest Training Successful!")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nRandom Forest Results")
print("MAE:", mae)
print("RMSE:", rmse)
