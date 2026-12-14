
import yfinance as yf
import pandas as pd

from sklearn.linear_model import LinearRegression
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

# Split data chronologically: 80% training, 20% testing
split = int(len(df) * 0.8)

X_train = X.iloc[:split]
X_test = X.iloc[split:]

y_train = y.iloc[:split]
y_test = y.iloc[split:]

# Train Linear Regression
model = LinearRegression()
model.fit(X_train, y_train)

# Predict test data
predictions = model.predict(X_test)


# Evaluate Linear Regression
mae = mean_absolute_error(y_test, predictions)
rmse = sqrt(mean_squared_error(y_test, predictions))

# Simple baseline: predict using previous day's close
baseline_predictions = X_test["Previous_Close"]

baseline_mae = mean_absolute_error(y_test, baseline_predictions)
baseline_rmse = sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

print("Linear Regression Results")
print("MAE:", mae)
print("RMSE:", rmse)

print("\nNaive Baseline Results")
print("MAE:", baseline_mae)
print("RMSE:", baseline_rmse)


print("Model Training Successful!")
print("Training Records:", len(X_train))
print("Testing Records:", len(X_test))

print("\nModel Evaluation:")
print("MAE:", mae)
print("RMSE:", rmse)
