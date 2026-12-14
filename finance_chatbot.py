
import os
import json
import re
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai

from company_search import search_nse_company
from dynamic_stock_data import get_stock_information
from stock_comparison import compare_stocks

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"
DATA_FOLDER = Path("data")

COMPANIES = {
    "TCS": "tcs_unified_report.json",
    "INFOSYS": "infosys_unified_report.json",
    "WIPRO": "wipro_unified_report.json",
    "RELIANCE": "reliance_unified_report.json"
}

COMPANY_ALIASES = {
    "TCS": ["TCS", "Tata Consultancy Services"],
    "INFOSYS": ["Infosys"],
    "WIPRO": ["Wipro"],
    "RELIANCE": ["Reliance", "Reliance Industries"],
    "HDFC Bank": ["HDFC Bank"],
    "ICICI Bank": ["ICICI Bank"],
    "SBI": ["SBI", "State Bank of India"],
    "HCL Technologies": ["HCL Technologies", "HCL Tech"],
    "Tech Mahindra": ["Tech Mahindra"],
    "Adani Enterprises": ["Adani Enterprises"],
    "UltraTech Cement": ["UltraTech Cement"],
    "Tata Motors": ["Tata Motors"],
    "Bajaj Finance": ["Bajaj Finance"]
}


# --------------------------------
# LOAD FINANCIAL REPORTS
# --------------------------------

def load_financial_reports():

    reports = {}

    for symbol, filename in COMPANIES.items():

        file_path = DATA_FOLDER / filename

        if file_path.exists():

            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    reports[symbol] = json.load(file)

            except (json.JSONDecodeError, OSError) as error:
                print(f"Unable to load {symbol} report: {error}")

        else:
            print(f"Warning: Report not found for {symbol}")

    return reports


# --------------------------------
# COMPANY DETECTION
# --------------------------------

def find_mentioned_companies(question):

    mentioned = []
    search_text = question.lower()

    for company, aliases in COMPANY_ALIASES.items():

        for alias in aliases:

            pattern = (
                r"(?<!\w)"
                + re.escape(alias.lower())
                + r"(?!\w)"
            )

            if re.search(pattern, search_text):

                if company not in mentioned:
                    mentioned.append(company)

                break

    return mentioned


def detect_company(question, conversation_history):

    mentioned = find_mentioned_companies(question)

    if mentioned:
        return mentioned[0]

    follow_up_patterns = [
        r"\bit\b",
        r"\bits\b",
        r"\bthat company\b",
        r"\bthat stock\b",
        r"\bsame company\b"
    ]

    if any(
        re.search(pattern, question.lower())
        for pattern in follow_up_patterns
    ):

        if conversation_history:
            return detect_company_from_history(conversation_history)

    return None


def detect_company_from_history(conversation_history):

    for conversation in reversed(conversation_history):

        mentioned = find_mentioned_companies(conversation)

        if mentioned:
            return mentioned[0]

    return None


def get_company_ticker(company_name):

    return search_nse_company(company_name)


# --------------------------------
# QUESTION DETECTION
# --------------------------------

def is_comparison_question(question):

    comparison_keywords = [
        "compare",
        "comparison",
        "versus",
        " vs ",
        "better",
        "outperform",
        "between",
        "which performed"
    ]

    lower_question = question.lower()

    return any(
        keyword in lower_question
        for keyword in comparison_keywords
    )


def is_comparison_follow_up(question):

    follow_up_keywords = [
        "which bank",
        "which company",
        "which stock",
        "between them",
        "between the two",
        "their performance",
        "percentage difference",
        "difference between them",
        "compared to each other",
        "among them"
    ]

    lower_question = question.lower()

    return any(
        keyword in lower_question
        for keyword in follow_up_keywords
    )


def is_stock_question(question):

    stock_keywords = [
        "share price",
        "stock price",
        "current price",
        "stock rate",
        "share rate",
        "trading at",
        "market price",
        "stock value",
        "share value"
    ]

    lower_question = question.lower()

    return any(
        keyword in lower_question
        for keyword in stock_keywords
    )


# --------------------------------
# PYTHON FALLBACK RESPONSES
# --------------------------------

def create_fallback_answer(question, context):

    # Stock comparison fallback

    if "stock_comparison" in context:

        comparison = context["stock_comparison"]

        stock1 = comparison["company_1"]
        stock2 = comparison["company_2"]

        change1 = stock1.get("daily_change_percent")
        change2 = stock2.get("daily_change_percent")

        answer = (
            "Gemini is temporarily unavailable. "
            "Here is the comparison calculated using Python.\n\n"
        )

        answer += (
            f"{stock1['ticker']}: "
            f"Latest close ₹{stock1['latest_close']}, "
            f"daily change {change1}%.\n"
        )

        answer += (
            f"{stock2['ticker']}: "
            f"Latest close ₹{stock2['latest_close']}, "
            f"daily change {change2}%.\n"
        )

        if change1 is not None and change2 is not None:

            difference = round(
                abs(float(change1) - float(change2)), 2
            )

            answer += (
                f"\nDifference in daily performance: "
                f"{difference} percentage points.\n"
            )

            if float(change1) > float(change2):

                answer += (
                    f"{stock1['ticker']} performed better "
                    "based on daily percentage change."
                )

            elif float(change2) > float(change1):

                answer += (
                    f"{stock2['ticker']} performed better "
                    "based on daily percentage change."
                )

            else:

                answer += (
                    "Both companies had the same daily "
                    "percentage change."
                )

        date = stock1.get("data_date")

        if date:
            answer += f"\n\nData date: {date}."

        answer += (
            "\nSource: Yahoo Finance. Data may be delayed "
            "and is not guaranteed to be real-time."
        )

        return answer

    # Individual stock fallback

    if "stock_information" in context:

        stock = context["stock_information"]

        return (
            f"Latest available closing price for "
            f"{stock['ticker']} is ₹{stock['latest_close']}.\n"
            f"Previous close: ₹{stock['previous_close']}.\n"
            f"Daily change: {stock['daily_change_percent']}%.\n"
            f"Data date: {stock['data_date']}.\n"
            "Source: Yahoo Finance. This may be delayed data, "
            "not a guaranteed live quote."
        )

    return (
        "Gemini is temporarily unavailable. "
        "Please try your question again shortly."
    )


# --------------------------------
# GEMINI AI RESPONSE WITH RETRIES
# --------------------------------

def ask_gemini(question, context, conversation_history):

    prompt = f"""
You are Finance Agent, an intelligent financial assistant
specializing in Indian stock markets.

Answer clearly and naturally.

RULES:

1. Use only the supplied financial information.
2. Never invent or alter numerical values.
3. Distinguish actual closing prices from forecasts.
4. Mention the available data date.
5. Yahoo Finance data may be delayed and is not
   guaranteed to be a live quote.
6. Never describe a forecast as guaranteed.
7. If information is missing, say unavailable.
8. Use conversation history for follow-up questions.
9. Do not give personalized investment recommendations.
10. Compare companies using daily percentage changes.
11. Do not confuse higher share price with better performance.
12. Never invent financial calculations.
13. Use exact figures supplied in the financial information.
14. Do not claim data is real-time unless confirmed.

FINANCIAL INFORMATION:

{json.dumps(context, indent=2)}

CONVERSATION HISTORY:

{conversation_history}

USER QUESTION:

{question}

Give a helpful conversational answer.
"""

    retry_delays = [3, 5, 10]

    for attempt in range(4):

        try:

            print(
                f"\nGenerating AI response "
                f"(attempt {attempt + 1}/4)..."
            )

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )

            if response.text:
                return response.text

            raise ValueError("Gemini returned an empty response.")

        except Exception as error:

            print("\nGemini API error:", error)

            if attempt < 3:

                delay = retry_delays[attempt]

                print(f"Retrying in {delay} seconds...")

                time.sleep(delay)

            else:

                print(
                    "\nGemini is unavailable after "
                    "multiple attempts."
                )

                print("Using Python fallback response...")

                return create_fallback_answer(
                    question,
                    context
                )


# --------------------------------
# MAIN CHATBOT
# --------------------------------

def main():

    print("\n===================================")
    print("       FINANCE AGENT CHATBOT")
    print("===================================")

    reports = load_financial_reports()

    print("\nYou can ask about:")
    print("- Stock prices of searchable NSE companies")
    print("- Compare two NSE-listed companies")
    print("- Ask follow-up comparison questions")
    print("- TCS, Infosys, Wipro and Reliance financial reports")
    print("- Stock performance, news sentiment and forecasts")

    print("\nType 'exit' to close the chatbot.")

    conversation_history = []
    last_company = None
    last_comparison_companies = []

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:

            print("\nFinance Agent: Goodbye!")
            break

        if not question:
            continue

        try:

            lower_question = question.lower()

            mentioned_companies = find_mentioned_companies(question)

            company = detect_company(
                question,
                conversation_history
            )

            if company:

                last_company = company

            elif any(
                re.search(pattern, lower_question)
                for pattern in [
                    r"\bit\b",
                    r"\bits\b",
                    r"\bthat company\b",
                    r"\bits price\b",
                    r"\bthat stock\b"
                ]
            ):

                company = last_company

            # --------------------------------
            # STOCK COMPARISON
            # --------------------------------

            comparison_requested = is_comparison_question(question)

            comparison_follow_up = (
                is_comparison_follow_up(question)
                and bool(last_comparison_companies)
            )

            if comparison_requested or comparison_follow_up:

                if len(mentioned_companies) >= 2:

                    comparison_companies = mentioned_companies[:2]

                    last_comparison_companies = comparison_companies

                elif last_comparison_companies:

                    comparison_companies = last_comparison_companies

                else:

                    print(
                        "\nFinance Agent: Please mention "
                        "two company names to compare."
                    )
                    continue

                company1 = comparison_companies[0]
                company2 = comparison_companies[1]

                print(f"\nFinding NSE ticker for {company1}...")

                ticker1 = get_company_ticker(company1)

                print(f"\nFinding NSE ticker for {company2}...")

                ticker2 = get_company_ticker(company2)

                if not ticker1 or not ticker2:

                    print(
                        "\nFinance Agent: Unable to identify "
                        "both company tickers."
                    )
                    continue

                comparison_data = compare_stocks(
                    ticker1,
                    ticker2
                )

                if not comparison_data:

                    print(
                        "\nFinance Agent: Unable to retrieve "
                        "comparison data."
                    )
                    continue

                context = {
                    "stock_comparison": comparison_data
                }

            # --------------------------------
            # INDIVIDUAL STOCK PRICE
            # --------------------------------

            else:

                if is_stock_question(question):

                    if not company:

                        print(
                            "\nFinance Agent: Please mention "
                            "the company name in your question."
                        )
                        continue

                    ticker = get_company_ticker(company)

                    if not ticker:

                        print(
                            "\nFinance Agent: Company not found."
                        )
                        continue

                    stock_data = get_stock_information(ticker)

                    if not stock_data:

                        print(
                            "\nFinance Agent: Stock data unavailable."
                        )
                        continue

                    context = {
                        "stock_information": stock_data
                    }

                # --------------------------------
                # FINANCIAL REPORT QUESTIONS
                # --------------------------------

                else:

                    if company and company.upper() in reports:

                        context = {
                            "financial_report": reports[company.upper()]
                        }

                    else:

                        context = {
                            "financial_reports": reports
                        }

            answer = ask_gemini(
                question,
                context,
                conversation_history
            )

            print("\nFinance Agent:", answer)

            conversation_history.append(
                f"User: {question}\nFinance Agent: {answer}"
            )

        except Exception as error:

            print("\nFinance Agent encountered an error:", error)


if __name__ == "__main__":
    main()
