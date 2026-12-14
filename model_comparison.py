
import pandas as pd

results = {
    "Model": [
        "Linear Regression",
        "Random Forest (1 Feature)",
        "Random Forest (6 Features)",
        "Random Forest (Corrected Features)",
        "Naive Baseline"
    ],
    "MAE": [
        36.24,
        47.91,
        43.60,
        43.69,
        36.19
    ],
    "RMSE": [
        48.01,
        63.09,
        57.34,
        57.20,
        48.05
    ]
}

df = pd.DataFrame(results)

print("MODEL PERFORMANCE COMPARISON")
print(df.to_string(index=False))

df.to_csv("model_comparison.csv", index=False)

print("\nResults saved to model_comparison.csv")
