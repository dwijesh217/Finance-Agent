
import joblib
import pandas as pd

# Load the saved model
model = joblib.load("models/stock_model.pkl")

# Give the latest closing price as input
new_data = pd.DataFrame({
    "Previous_Close": [2667.10]
})

# Predict the next closing price
prediction = model.predict(new_data)

print("Estimated Next Closing Price:", prediction[0])
