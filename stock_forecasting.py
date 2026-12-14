
import yfinance as yf
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from math import sqrt


def forecast_stock(ticker):

    # Download historical data
    stock = yf.Ticker(ticker)
    data = stock.history(period="2y")

    if data.empty or len(data) < 30:
        return None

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

    # Evaluate model
    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = sqrt(mean_squared_error(y_test, predictions))

    # Naive baseline
    baseline_predictions = X_test["Previous_Close"]

    baseline_mae = mean_absolute_error(
        y_test, baseline_predictions
    )

    baseline_rmse = sqrt(
        mean_squared_error(y_test, baseline_predictions)
    )

    # Prepare latest features for next trading-day forecast
    latest_features = df[features].iloc[[-1]]

    next_price = model.predict(latest_features)[0]

    return {
        "model": "Random Forest",
        "predicted_next_close": round(float(next_price), 2),
        "model_mae": round(float(mae), 2),
        "model_rmse": round(float(rmse), 2),
        "baseline_mae": round(float(baseline_mae), 2),
        "baseline_rmse": round(float(baseline_rmse), 2),
        "training_records": len(X_train),
        "testing_records": len(X_test)
    }
