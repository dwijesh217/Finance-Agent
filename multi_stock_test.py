
import yfinance as yf
from config import COMPANIES

print("FINANCE AGENT - COMPANY SELECTION")
print("--------------------------------")

# Display available companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

# Get company selection
company_name = input("\nEnter company symbol: ").upper()

if company_name not in COMPANIES:
    print("Invalid company selection!")
else:
    company = COMPANIES[company_name]

    print("\nSelected Company:", company["name"])
    print("Ticker:", company["ticker"])

    # Download stock data
    stock = yf.Ticker(company["ticker"])
    data = stock.history(period="1mo")

    if data.empty:
        print("Unable to retrieve stock data.")
    else:
        print("\nStock Data Retrieved Successfully!")
        print(data.tail())

        latest_price = data["Close"].iloc[-1]

        print("\nLatest Closing Price:", round(latest_price, 2))
