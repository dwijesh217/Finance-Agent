
from dynamic_stock_data import get_stock_information


def compare_stocks(ticker1, ticker2):

    print("\nRetrieving first company data...")
    stock1 = get_stock_information(ticker1)

    print("\nRetrieving second company data...")
    stock2 = get_stock_information(ticker2)

    if not stock1 or not stock2:
        print("Unable to retrieve both companies' data.")
        return None

    comparison = {
        "company_1": stock1,
        "company_2": stock2
    }

    print("\nSTOCK COMPARISON")
    print("================")

    for label, stock in [
        ("Company 1", stock1),
        ("Company 2", stock2)
    ]:

        print(f"\n{label}: {stock['ticker']}")
        print(f"Latest Close: ₹{stock['latest_close']}")
        print(f"Previous Close: ₹{stock['previous_close']}")
        print(f"Daily Change: {stock['daily_change_percent']}%")

    return comparison


if __name__ == "__main__":

    print("FINANCE AGENT - STOCK COMPARISON")
    print("--------------------------------")

    ticker1 = input("Enter first NSE ticker: ").strip().upper()
    ticker2 = input("Enter second NSE ticker: ").strip().upper()

    if not ticker1.endswith(".NS"):
        ticker1 += ".NS"

    if not ticker2.endswith(".NS"):
        ticker2 += ".NS"

    compare_stocks(ticker1, ticker2)
