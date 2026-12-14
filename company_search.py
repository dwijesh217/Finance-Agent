
import yfinance as yf


# ==========================================
# PREDEFINED COMPANY DIRECTORY
# ==========================================

POPULAR_COMPANIES = {
    "IT COMPANIES": {
        "TCS": "TCS.NS",
        "Infosys": "INFY.NS",
        "Wipro": "WIPRO.NS",
        "HCL Technologies": "HCLTECH.NS",
        "Tech Mahindra": "TECHM.NS",
        "LTIMindtree": "LTIM.NS",
        "Persistent Systems": "PERSISTENT.NS",
        "Coforge": "COFORGE.NS",
        "Mphasis": "MPHASIS.NS",
        "Oracle Financial Services": "OFSS.NS"
    },

    "BANKS": {
        "HDFC Bank": "HDFCBANK.NS",
        "ICICI Bank": "ICICIBANK.NS",
        "State Bank of India": "SBIN.NS",
        "Axis Bank": "AXISBANK.NS",
        "Kotak Mahindra Bank": "KOTAKBANK.NS",
        "IndusInd Bank": "INDUSINDBK.NS",
        "Bank of Baroda": "BANKBARODA.NS",
        "Punjab National Bank": "PNB.NS",
        "Canara Bank": "CANBK.NS",
        "Union Bank": "UNIONBANK.NS"
    },

    "FOOD AND INTERNET": {
        "Eternal": "ETERNAL.NS",
        "Zomato": "ETERNAL.NS"
    },

    "CONSUMER AND HOSPITALITY": {
        "ITC": "ITC.NS",
        "ITC Hotels": "ITCHOTELS.NS"
    }
}


# ==========================================
# MAJOR BUSINESS GROUPS
# ==========================================

BUSINESS_GROUPS = {

    "ADITYA BIRLA GROUP": {
        "UltraTech Cement": "ULTRACEMCO.NS",
        "Grasim Industries": "GRASIM.NS",
        "Hindalco Industries": "HINDALCO.NS",
        "Aditya Birla Capital": "ABCAPITAL.NS",
        "Vodafone Idea": "IDEA.NS",
        "Aditya Birla Fashion": "ABFRL.NS",
        "Aditya Birla Sun Life AMC": "ABSLAMC.NS"
    },

    "TATA GROUP": {
        "Tata Motors": "TMPV.NS",
        "Tata Steel": "TATASTEEL.NS",
        "Titan": "TITAN.NS",
        "Trent": "TRENT.NS",
        "Tata Power": "TATAPOWER.NS",
        "Tata Consumer Products": "TATACONSUM.NS",
        "Indian Hotels": "INDHOTEL.NS"
    },

    "ADANI GROUP": {
        "Adani Enterprises": "ADANIENT.NS",
        "Adani Ports": "ADANIPORTS.NS",
        "Adani Power": "ADANIPOWER.NS",
        "Adani Green Energy": "ADANIGREEN.NS",
        "Adani Energy Solutions": "ADANIENSOL.NS",
        "Ambuja Cements": "AMBUJACEM.NS",
        "ACC": "ACC.NS"
    },

    "BAJAJ GROUP": {
        "Bajaj Auto": "BAJAJ-AUTO.NS",
        "Bajaj Finance": "BAJFINANCE.NS",
        "Bajaj Finserv": "BAJAJFINSV.NS",
        "Bajaj Holdings": "BAJAJHLDNG.NS"
    }
}


# ==========================================
# COMPANY DIRECTORY
# ==========================================

def get_company_directory():
    """Combine all predefined companies into one dictionary."""

    directory = {}

    for category in POPULAR_COMPANIES.values():
        directory.update(category)

    for group in BUSINESS_GROUPS.values():
        directory.update(group)

    return directory


# ==========================================
# REMOVE DUPLICATE COMPANIES
# ==========================================

def remove_duplicate_companies(companies):
    """Remove duplicate ticker symbols."""

    unique = {}

    for company in companies:

        ticker = company.get("ticker", "").upper().strip()
        name = company.get("name", "").strip()

        if not ticker or not name:
            continue

        if ticker.endswith(".NS"):
            unique[ticker] = {
                "name": name,
                "ticker": ticker
            }

    return list(unique.values())


# ==========================================
# SEARCH PREDEFINED COMPANIES
# ==========================================

def search_company_directory(company_name):
    """Search exact company names before partial matches."""

    query = company_name.strip().casefold()

    if not query:
        return []

    directory = get_company_directory()

    # Step 1: Exact company name or ticker match.

    exact_matches = []

    for name, ticker in directory.items():

        if (
            query == name.casefold()
            or query == ticker.casefold()
        ):
            exact_matches.append({
                "name": name,
                "ticker": ticker
            })

    if exact_matches:
        return remove_duplicate_companies(exact_matches)

    # Step 2: Partial company name match.

    partial_matches = []

    for name, ticker in directory.items():

        if query in name.casefold():

            partial_matches.append({
                "name": name,
                "ticker": ticker
            })

    return remove_duplicate_companies(partial_matches[:10])


# ==========================================
# SEARCH YAHOO FINANCE
# ==========================================

def search_yahoo_finance(company_name):
    """
    Search Yahoo Finance for additional NSE-listed companies.
    """

    query = company_name.strip()

    if not query:
        return []

    try:

        print(f"\nSearching Yahoo Finance for: {query}")

        search_results = yf.Search(
            query,
            max_results=20
        )

        companies = []

        for item in search_results.quotes:

            ticker = item.get("symbol", "").upper().strip()

            quote_type = item.get("quoteType", "")

            if not ticker.endswith(".NS"):
                continue

            if quote_type and quote_type != "EQUITY":
                continue

            name = (
                item.get("longname")
                or item.get("shortname")
                or ticker
            )

            companies.append({
                "name": name,
                "ticker": ticker
            })

        return remove_duplicate_companies(companies)

    except Exception as error:

        print("Yahoo Finance search error:", error)

        return []


# ==========================================
# MAIN NSE COMPANY SEARCH
# ==========================================

def find_nse_companies(company_name):
    """
    Search order:
    1. Predefined directory.
    2. Yahoo Finance dynamic search.
    """

    query = company_name.strip()

    if not query:
        return []

    directory_results = search_company_directory(query)

    if directory_results:

        print("Company found in predefined directory.")

        return directory_results

    print("Company not found in directory.")

    yahoo_results = search_yahoo_finance(query)

    if yahoo_results:

        print(
            f"Found {len(yahoo_results)} NSE search result(s)."
        )

        return yahoo_results

    print("No matching NSE companies found.")

    return []


# ==========================================
# ORIGINAL TERMINAL SEARCH FUNCTION
# ==========================================

def search_nse_company(company_name):
    """Interactive terminal search."""

    companies = find_nse_companies(company_name)

    if not companies:

        print("No matching NSE companies found.")

        return None

    print("\nNSE SEARCH RESULTS")
    print("------------------")

    for index, company in enumerate(companies, start=1):

        print(
            f"{index}. {company['name']} "
            f"({company['ticker']})"
        )

    if len(companies) == 1:

        return companies[0]["ticker"]

    choice = input("\nSelect company number: ")

    if not choice.isdigit():

        print("Invalid selection.")

        return None

    choice = int(choice)

    if choice < 1 or choice > len(companies):

        print("Invalid selection.")

        return None

    return companies[choice - 1]["ticker"]


# ==========================================
# DISPLAY COMPANY DIRECTORY
# ==========================================

def show_companies():

    print("\nPOPULAR IT COMPANIES AND BANKS")

    for category, companies in POPULAR_COMPANIES.items():

        print(f"\n{category}")

        for name, ticker in companies.items():

            print(f"{name}: {ticker}")

    print("\nMAJOR BUSINESS GROUPS")

    for group, companies in BUSINESS_GROUPS.items():

        print(f"\n{group}")

        for name, ticker in companies.items():

            print(f"{name}: {ticker}")


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    print("=" * 45)
    print("FINANCE AGENT - DYNAMIC NSE COMPANY SEARCH")
    print("=" * 45)

    show_companies()

    company = input(
        "\nEnter company name or NSE ticker: "
    ).strip()

    if company:

        ticker = search_nse_company(company)

        print("\nSelected NSE ticker:", ticker)
