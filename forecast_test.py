
from stock_forecasting import forecast_stock

result = forecast_stock("TCS.NS")

if result:
    print("STOCK FORECASTING RESULTS")
    print("-------------------------")

    for key, value in result.items():
        print(key, ":", value)
else:
    print("Unable to generate stock forecast.")
