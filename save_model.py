
import joblib
import yfinance as yf

from sklearn.linear_model import LinearRegression

# Download historical stock data
stock = yf.Ticker("TCS.NS")
data = stock.history(period="2y")

# Prepare dataset
df = data[["Close"]].copy()
df["Previous_Close"] = df["Close"].shift(1)
df.dropna(inplace=True)

# Input and output
X = df[["Previous_Close"]]
y = df["Close"]

# Train model
model = LinearRegression()
model.fit(X, y)

# Save trained model
joblib.dump(model, "models/stock_model.pkl")

print("Model saved successfully!")
