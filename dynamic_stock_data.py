
import yfinance as yf
from datetime import datetime


def get_stock_information(ticker):

    print("\nRetrieving stock information...")

    try:
        stock = yf.Ticker(ticker)

        history = stock.history(period="5d", auto_adjust=False)

        if history.empty:
            print("No stock data available.")
            return None

        latest = history.iloc[-1]

        if len(history) >= 2:
            previous = history.iloc[-2]
        else:
            previous = None

        latest_close = float(latest["Close"])

        if previous is not None:
            previous_close = float(previous["Close"])
            daily_change = latest_close - previous_close
            daily_change_percent = (
                daily_change / previous_close
            ) * 100
        else:
            previous_close = None
            daily_change = None
            daily_change_percent = None

        result = {
            "ticker": ticker,
            "latest_close": round(latest_close, 2),
            "previous_close": (
                round(previous_close, 2)
                if previous_close is not None else None
            ),
            "daily_change": (
                round(daily_change, 2)
                if daily_change is not None else None
            ),
            "daily_change_percent": (
                round(daily_change_percent, 2)
                if daily_change_percent is not None else None
            ),
            "data_date": str(history.index[-1].date()),
            "retrieved_at": datetime.now().astimezone().isoformat(),
            "source": "Yahoo Finance"
        }

        return result

    except Exception as error:
        print("Stock retrieval error:", error)
        return None


if __name__ == "__main__":

    print("FINANCE AGENT - DYNAMIC STOCK DATA")
    print("---------------------------------")

    ticker = input("Enter NSE ticker: ").strip().upper()

    if not ticker.endswith(".NS"):
        ticker += ".NS"

    data = get_stock_information(ticker)

    if data:

        print("\nSTOCK INFORMATION")
        print("-----------------")

        for key, value in data.items():
            print(f"{key}: {value}")
