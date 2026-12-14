
from config import COMPANIES, DEFAULT_COMPANY

company = COMPANIES[DEFAULT_COMPANY]

print("FINANCE AGENT CONFIGURATION")
print("----------------------------")

print("Available Companies:")

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

print("\nDefault Company:", company["name"])
print("Stock Ticker:", company["ticker"])
