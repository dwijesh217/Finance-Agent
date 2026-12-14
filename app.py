
import json
import os
import re
import time
from pathlib import Path

import pandas as pd
import streamlit as st
import yfinance as yf
import plotly.express as px

from dotenv import load_dotenv
from google import genai

from config import COMPANIES
from company_search import (
    find_nse_companies,
    get_company_directory
)
from dynamic_stock_data import get_stock_information


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Finance Agent | Financial Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM DESIGN SYSTEM — FINTECH DASHBOARD
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
  --navy: #0b1f3a; --navy-2: #132c50; --blue: #2563eb;
  --canvas: #f4f6fc; --ink: #14213d; --muted: #718096;
  --line: #e4e9f4; --green: #16a34a; --red: #dc2626;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: var(--canvas); color: var(--ink); }
[data-testid="stAppViewContainer"] > .main { background: var(--canvas); }
.block-container { max-width: 1600px; padding: 1.6rem 2.2rem 2.5rem; }
[data-testid="stHeader"] { background: rgba(244,246,252,.92); }
[data-testid="stSidebar"] { background: linear-gradient(180deg,#0b1f3a 0%,#10294d 100%); border-right: 1px solid #20395e; }
[data-testid="stSidebar"] > div:first-child { padding: 1.4rem .9rem; }
[data-testid="stSidebar"] * { color: #eaf0ff; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #aebfdf; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { background: transparent; border-radius: 13px; padding: .55rem .7rem; margin: .15rem 0; transition: .2s ease; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: #1a3a66; }
[data-testid="stSidebar"] [data-testid="stRadio"] label p { color: #dce7ff; font-weight: 600; }
[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] > div { background: #18365e; border: 1px solid #35527a; border-radius: 10px; }
.main-title { font-size: 1.75rem; line-height: 1.15; font-weight: 800; letter-spacing: -.04em; color: var(--navy); margin: 0 0 .25rem; }
.sub-title { color: var(--muted); font-size: .92rem; margin: 0 0 1.45rem; }
h1, h2, h3 { color: var(--navy) !important; letter-spacing: -.025em; }
h1 { font-weight: 800 !important; } h2, h3 { font-weight: 700 !important; }
p, li, label { color: #334155; }
[data-testid="stMetric"] { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: 1rem 1.1rem; box-shadow: 0 5px 18px rgba(15,35,70,.045); }
[data-testid="stMetricLabel"] { color: #718096 !important; font-weight: 600; }
[data-testid="stMetricValue"] { color: var(--navy) !important; font-weight: 800; }
[data-testid="stMetricDelta"] { font-weight: 700; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 16px; }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stTable"] { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: .4rem; box-shadow: 0 5px 18px rgba(15,35,70,.035); }
[data-testid="stAlert"] { border-radius: 13px; }
.stButton > button, [data-testid="stDownloadButton"] button { border-radius: 11px; border: 1px solid #d8e2f2; font-weight: 700; min-height: 2.65rem; transition: .18s ease; }
.stButton > button[kind="primary"], .stButton > button:focus-visible { background: var(--blue); border-color: var(--blue); color: #fff; }
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover { border-color: var(--blue); color: var(--blue); transform: translateY(-1px); }
[data-baseweb="input"] > div, [data-baseweb="textarea"] > div, [data-baseweb="select"] > div { border-radius: 11px !important; border-color: #dbe3f0 !important; background: #fff !important; }
[data-testid="stChatMessage"] { background: #fff; border: 1px solid var(--line); border-radius: 16px; padding: .85rem 1rem; margin-bottom: .75rem; box-shadow: 0 4px 14px rgba(15,35,70,.035); }
[data-testid="stChatInput"] textarea { background: #fff !important; border-radius: 14px !important; }
hr { border-color: var(--line); }
[data-testid="stCaptionContainer"] { color: var(--muted); }
[data-testid="stTabs"] button { font-weight: 700; }
footer { visibility: hidden; }
@media (max-width: 900px) { .block-container { padding: 1rem .8rem 2rem; } .main-title { font-size: 1.45rem; } }
</style>
""", unsafe_allow_html=True)


# ==========================================
# FILE AND DATA HELPERS
# ==========================================

DATA_FOLDER = Path("data")


@st.cache_data(ttl=60)
def load_json(file_path):

    path = Path(file_path)

    if not path.exists():
        return None

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


def load_all_reports():

    reports = {}

    for symbol in COMPANIES:

        path = DATA_FOLDER / f"{symbol.lower()}_unified_report.json"

        report = load_json(path)

        if report:
            reports[symbol] = report

    return reports


def money(value):

    if value is None:
        return "N/A"

    return f"₹{value:,.2f}"


def number(value):

    if value is None:
        return "N/A"

    return f"{value:,.2f}"


def detect_company_in_question(question):

    question_lower = question.lower()

    for symbol, details in COMPANIES.items():

        aliases = [
            symbol,
            details.get("name", "")
        ]

        aliases.extend(details.get("aliases", []))

        for alias in aliases:

            alias = alias.lower().strip()

            if alias and re.search(
                r"(?<!\w)" + re.escape(alias) + r"(?!\w)",
                question_lower
            ):
                return symbol

    return None


# ==========================================
# DYNAMIC NSE COMPANY SEARCH
# ==========================================


def find_companies_in_question(question):
    """
    Find companies mentioned in the user's question.

    Prioritizes longer, more specific company names
    over shorter names contained within them.
    """

    question_lower = question.lower()

    matches = []

    directory = get_company_directory()

    # Collect all predefined company names.

    company_candidates = []

    for name, ticker in directory.items():

        company_candidates.append({
            "name": name,
            "ticker": ticker
        })

    # Collect saved-report companies and their aliases.

    for symbol, details in COMPANIES.items():

        aliases = [
            symbol,
            details.get("name", "")
        ] + details.get("aliases", [])

        for alias in aliases:

            if alias:

                company_candidates.append({
                    "name": details["name"],
                    "ticker": details["ticker"],
                    "alias": alias
                })

    # Sort by name length, longest first.

    company_candidates.sort(
        key=lambda company: len(
            company.get("alias", company["name"])
        ),
        reverse=True
    )

    # Find matching companies.

    for company in company_candidates:

        aliases = [
            company.get("alias", company["name"]),
            company["name"]
        ]

        found = False

        for alias in aliases:

            if re.search(
                r"(?<!\w)" + re.escape(alias.lower()) + r"(?!\w)",
                question_lower
            ):

                matches.append({
                    "name": company["name"],
                    "ticker": company["ticker"]
                })

                found = True
                break

        if found:
            continue

    # Remove duplicate tickers.

    unique = {}

    for company in matches:

        unique[company["ticker"]] = company

    # Remove shorter company matches contained in longer matches.

    final_matches = []

    for company in unique.values():

        shorter_match = False

        for other in unique.values():

            if company["ticker"] == other["ticker"]:
                continue

            if (
                company["name"].lower() in other["name"].lower()
                and len(other["name"]) > len(company["name"])
            ):

                shorter_match = True
                break

        if not shorter_match:
            final_matches.append(company)

    return final_matches




def extract_company_search_term(question):
    """
    Remove common stock-related phrases to obtain a clean
    company search term.
    """

    cleaned = question.lower().strip()

    phrases = [
        "what is",
        "what's",
        "tell me",
        "show me",
        "give me",
        "please",
        "the",
        "latest",
        "current",
        "available",
        "closing",
        "close",
        "share",
        "shares",
        "stock",
        "market",
        "trading",
        "price",
        "rate",
        "value",
        "quote",
        "nse",
        "listed",
        "company",
        "of",
        "for",
        "in",
        "on",
        "today",
        "right now",
        "now",
        "is",
        "at",
        "what"
    ]

    for phrase in sorted(phrases, key=len, reverse=True):

        cleaned = re.sub(
            r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
            " ",
            cleaned
        )

    # Remove unnecessary punctuation.

    cleaned = re.sub(
        r"[^a-zA-Z0-9\s&.-]",
        " ",
        cleaned
    )

    # Normalize whitespace.

    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    return cleaned

def search_dynamic_companies(search_term):

    if not search_term:
        return []

    return find_nse_companies(search_term)


@st.cache_data(ttl=60)
def retrieve_dynamic_stock(ticker):

    return get_stock_information(ticker)


# ==========================================
# DYNAMIC STOCK RESPONSE
# ==========================================

def format_dynamic_stock(company):

    data = retrieve_dynamic_stock(company["ticker"])

    if not data:

        return (
            f"Unable to retrieve stock information for "
            f"{company['name']} ({company['ticker']}).\n\n"
            "Yahoo Finance may not currently have the required data."
        )

    change = data.get("daily_change")
    percentage = data.get("daily_change_percent")

    if percentage is not None:

        if percentage > 0:
            direction = "increased"

        elif percentage < 0:
            direction = "decreased"

        else:
            direction = "remained unchanged"

        change_text = (
            f"{direction} by ₹{abs(change):,.2f} "
            f"({percentage:+.2f}%)"
        )

    else:
        change_text = "Not available"

    return (
        f"### {company['name']}\n\n"
        f"**NSE Ticker:** {data['ticker']}\n\n"
        f"**Latest available closing price:** "
        f"{money(data['latest_close'])}\n\n"
        f"**Previous closing price:** "
        f"{money(data['previous_close'])}\n\n"
        f"**Daily movement:** {change_text}\n\n"
        f"**Market data date:** {data['data_date']}\n\n"
        f"**Retrieved at:** {data['retrieved_at']}\n\n"
        f"**Source:** {data['source']}\n\n"
        "Note: This is the latest available historical closing "
        "price returned by Yahoo Finance, not a guaranteed "
        "real-time market quote."
    )


# ==========================================
# DYNAMIC STOCK COMPARISON
# ==========================================

def format_dynamic_comparison(companies):

    results = []

    for company in companies:

        data = retrieve_dynamic_stock(company["ticker"])

        if not data:

            return (
                f"Unable to retrieve stock data for "
                f"{company['name']}."
            )

        results.append({
            "name": company["name"],
            "ticker": company["ticker"],
            "price": data["latest_close"],
            "change": data["daily_change_percent"],
            "date": data["data_date"]
        })

    if any(item["change"] is None for item in results):

        return (
            "Daily percentage change is unavailable "
            "for one or more companies."
        )

    results.sort(
        key=lambda item: item["change"],
        reverse=True
    )

    # Preserve the exact figures used in this comparison so follow-up
    # questions use the same date and values instead of older saved reports.
    st.session_state.last_comparison_snapshot = [
        item.copy() for item in results
    ]

    lines = [
        "### NSE Stock Performance Comparison",
        ""
    ]

    for item in results:

        lines.append(
            f"**{item['name']} ({item['ticker']})**"
        )

        lines.append(
            f"- Latest available close: {money(item['price'])}"
        )

        lines.append(
            f"- Daily change: {item['change']:+.2f}%"
        )

        lines.append(
            f"- Data date: {item['date']}"
        )

        lines.append("")

    difference = results[0]["change"] - results[-1]["change"]

    lines.extend([
        f"**Better daily percentage performance:** "
        f"{results[0]['name']}",
        "",
        f"**Difference:** {difference:.2f} percentage points",
        "",
        "Comparison is based on daily percentage changes, "
        "not absolute share prices."
    ])

    return "\n".join(lines)


# ==========================================
# QUESTION DETECTION
# ==========================================

def is_stock_price_question(question):

    keywords = [
        "price",
        "share rate",
        "stock rate",
        "share price",
        "stock price",
        "closing price",
        "market price",
        "trading at",
        "stock quote",
        "share value"
    ]

    question_lower = question.lower()

    return any(word in question_lower for word in keywords)


def is_stock_comparison_question(question):

    keywords = [
        "compare",
        "comparison",
        "versus",
        " vs ",
        "which performed better",
        "which is better",
        "outperform",
        "better performance",
        "percentage difference"
    ]

    question_lower = question.lower()

    return any(word in question_lower for word in keywords)


def resolve_dynamic_companies(question):
    """
    Resolve every company mentioned in a question.

    First use the local company directory. If a comparison contains
    companies that are not in that directory, split the question into
    individual company search terms and look them up through Yahoo Finance.
    Results are deduplicated by ticker.
    """

    resolved = []
    known_tickers = set()

    def add_company(company):
        if not isinstance(company, dict):
            return

        ticker = company.get("ticker")
        name = company.get("name")

        if ticker and name and ticker not in known_tickers:
            resolved.append({
                "name": name,
                "ticker": ticker
            })
            known_tickers.add(ticker)

    # First collect all companies already recognized by the directory.
    for company in find_companies_in_question(question):
        add_company(company)

    if len(resolved) >= 2:
        return resolved, None

    # Remove comparison wording before splitting the company names.
    cleaned = question.lower().strip()
    cleaned = re.sub(r"^\s*please\s+", "", cleaned)
    cleaned = re.sub(r"^\s*compare\s+(?:the\s+)?", "", cleaned)
    cleaned = re.sub(r"^\s*comparison\s+(?:of\s+)?", "", cleaned)
    cleaned = re.sub(r"^\s*between\s+", "", cleaned)
    cleaned = re.sub(r"\b(?:stock|share)\s+performance\s+of\b", " ", cleaned)
    cleaned = re.sub(r"\b(?:stocks|shares)\s+of\b", " ", cleaned)
    cleaned = re.sub(r"[?!.]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    # Separators commonly used when naming two companies.
    parts = re.split(r"\s+(?:and|with|against|versus|vs\.?)\s+|[,;]", cleaned)
    search_terms = []

    for part in parts:
        term = extract_company_search_term(part)
        term = re.sub(r"^\s*(?:the|of)\s+", "", term).strip()

        if term and term not in search_terms:
            search_terms.append(term)

    # Search each company independently. This is important: searching the
    # entire phrase "Company A and Company B" may return no useful match.
    if len(search_terms) >= 2:
        for term in search_terms:
            # A segment may itself contain a known company alias.
            for company in find_companies_in_question(term):
                add_company(company)

            if term and not any(
                term.lower() in company["name"].lower()
                or company["name"].lower() in term.lower()
                for company in resolved
            ):
                results = search_dynamic_companies(term)

                if results:
                    # Yahoo Finance can return related companies too.
                    # Prefer the result with the greatest token overlap.
                    query_tokens = set(re.findall(r"[a-z0-9]+", term.lower()))

                    def match_score(candidate):
                        candidate_tokens = set(
                            re.findall(r"[a-z0-9]+", candidate.get("name", "").lower())
                        )
                        return len(query_tokens & candidate_tokens)

                    best = max(results, key=match_score)
                    add_company(best)

            if len(resolved) >= 2:
                continue

    # Fallback for a single-company lookup or an unusual comparison format.
    if len(resolved) < 2 and len(search_terms) < 2:
        whole_term = extract_company_search_term(cleaned)

        if whole_term:
            results = search_dynamic_companies(whole_term)

            for company in results:
                add_company(company)

                if len(resolved) >= 2:
                    break

    return resolved, None


# ==========================================
# PYTHON FALLBACK FOR CHATBOT
# ==========================================

def create_fallback_answer(question, reports):

    question_lower = question.lower().strip()

    # Greeting responses

    greetings = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    ]

    if question_lower.rstrip("!.,") in greetings:

        return (
            "Hello! 👋 Welcome to Finance Agent.\n\n"
            "I can help you explore:\n"
            "- NSE company stock information\n"
            "- Stock performance and comparisons\n"
            "- Financial news and sentiment analysis\n"
            "- Machine learning stock forecasts\n"
            "- Company financial reports\n\n"
            "Which company would you like to explore?"
        )

    # General capability question

    if any(word in question_lower for word in [
        "what can you do",
        "your features",
        "your capabilities",
        "help me"
    ]):

        return (
            "I am Finance Agent, an AI-powered financial analytics "
            "application.\n\n"
            "My available features include:\n"
            "1. Historical stock analysis\n"
            "2. Machine learning stock forecasting\n"
            "3. Financial news sentiment analysis\n"
            "4. Company performance comparison\n"
            "5. Financial reports and Gemini insights\n"
            "6. Dynamic NSE stock lookup\n\n"
            "You can explore these features using the dashboard navigation."
        )

    # Identify saved-report company

    symbol = detect_company_in_question(question)

    if not symbol:

        return (
            "Gemini is currently unavailable, and I could not identify "
            "a company in your question.\n\n"
            "Please mention a company from your saved reports: "
            + ", ".join(reports.keys())
        )

    if symbol not in reports:

        return (
            f"I identified {symbol}, but its saved financial report "
            "is not available."
        )

    report = reports[symbol]

    stock = report.get("stock_information", {})
    sentiment = report.get("overall_sentiment", {})
    forecast = report.get("stock_forecast", {})

    company_name = COMPANIES[symbol]["name"]

    generated_at = report.get("generated_at", "Not available")

    # Stock price questions

    if is_stock_price_question(question):

        return (
            f"### {company_name}\n\n"
            f"**Ticker:** {report.get('ticker', 'N/A')}\n\n"
            f"**Latest closing price:** "
            f"{money(stock.get('latest_close'))}\n\n"
            f"**Previous closing price:** "
            f"{money(stock.get('previous_close'))}\n\n"
            f"**Daily change:** "
            f"{number(stock.get('daily_change_percent'))}%\n\n"
            f"**Report generated:** {generated_at}\n\n"
            "Source: Saved Finance Agent report. "
            "This is not a guaranteed live market quote."
        )

    # Sentiment questions

    if any(word in question_lower for word in [
        "sentiment",
        "positive news",
        "negative news",
        "news analysis",
        "news score"
    ]):

        return (
            f"### News Sentiment: {company_name}\n\n"
            f"**Overall sentiment:** "
            f"{sentiment.get('overall_sentiment', 'N/A')}\n\n"
            f"**Sentiment score:** "
            f"{number(sentiment.get('sentiment_score'))}\n\n"
            f"**Total articles:** "
            f"{sentiment.get('total_articles', 0)}\n\n"
            f"- Positive: {sentiment.get('positive_articles', 0)}\n"
            f"- Negative: {sentiment.get('negative_articles', 0)}\n"
            f"- Neutral: {sentiment.get('neutral_articles', 0)}\n\n"
            "This score represents the tone of collected news, "
            "not a prediction of stock returns."
        )

    # Forecast questions

    if any(word in question_lower for word in [
        "forecast",
        "prediction",
        "predicted",
        "future price",
        "next close"
    ]):

        return (
            f"### ML Forecast: {company_name}\n\n"
            f"**Model:** {forecast.get('model', 'N/A')}\n\n"
            f"**Predicted next close:** "
            f"{money(forecast.get('predicted_next_close'))}\n\n"
            f"**Model MAE:** {number(forecast.get('model_mae'))}\n\n"
            f"**Baseline MAE:** "
            f"{number(forecast.get('baseline_mae'))}\n\n"
            f"**Model RMSE:** {number(forecast.get('model_rmse'))}\n\n"
            f"**Baseline RMSE:** {number(forecast.get('baseline_rmse'))}\n\n"
            "This is an experimental model estimate, not a guaranteed "
            "future market price."
        )

    # General financial overview

    return (
        f"### Financial Overview: {company_name}\n\n"
        f"**Latest close:** {money(stock.get('latest_close'))}\n\n"
        f"**Daily change:** "
        f"{number(stock.get('daily_change_percent'))}%\n\n"
        f"**News sentiment:** "
        f"{sentiment.get('overall_sentiment', 'N/A')}\n\n"
        f"**Sentiment score:** "
        f"{number(sentiment.get('sentiment_score'))}\n\n"
        f"**Predicted next close:** "
        f"{money(forecast.get('predicted_next_close'))}\n\n"
        f"**Report generated:** {generated_at}\n\n"
        "Gemini is currently unavailable. This answer was generated "
        "using the saved company report."
    )


# ==========================================
# GEMINI RETRY FUNCTION
# ==========================================

def generate_gemini_answer(
    question,
    reports,
    conversation_history
):

    load_dotenv()

    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    client = genai.Client(api_key=api_key)

    context = json.dumps(
        reports,
        indent=2,
        default=str
    )

    prompt = f"""
You are Finance Agent, an intelligent financial information assistant.

Answer the user's questions using the supplied company reports.

IMPORTANT RULES:

1. Never invent or change financial numbers.
2. Mention the company and relevant report date.
3. Distinguish actual closing prices from ML forecasts.
4. Explain sentiment scores as news sentiment, not price predictions.
5. If information is missing, clearly say so.
6. Do not provide personalized investment advice.
7. Keep answers clear, structured and professional.
8. Use Indian Rupees (₹) for stock prices.
9. When comparing companies, compare daily percentage changes,
   not their absolute share prices.
10. Do not claim that saved report information is live market data.
11. If the conversation history contains a recent stock comparison, use
    that comparison's figures and date for follow-up questions. Do not
    replace them with older saved-report figures.
12. Do not claim a news event caused a stock movement unless the supplied
    information directly supports that connection. Distinguish correlation
    or news sentiment from a proven cause.

COMPANY REPORTS:

{context}

CONVERSATION HISTORY:

{json.dumps(conversation_history[-8:], indent=2)}

USER QUESTION:

{question}
"""

    retry_delays = [2, 4, 8]

    temporary_errors = [
        "503",
        "429",
        "500",
        "502",
        "504",
        "unavailable",
        "resource_exhausted",
        "timeout",
        "timed out"
    ]

    for attempt in range(4):

        try:

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except Exception as error:

            error_message = str(error).lower()

            is_temporary = any(
                keyword in error_message
                for keyword in temporary_errors
            )

            if is_temporary and attempt < 3:

                wait_time = retry_delays[attempt]

                st.warning(
                    f"Gemini is temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise error

    raise RuntimeError("Gemini could not generate a response.")


# ==========================================
# LOAD REPORTS
# ==========================================

reports = load_all_reports()


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown(
    "<div style='padding:8px 8px 16px'>"
    "<div style='font-size:30px'>▥</div>"
    "<div style='font-size:25px;font-weight:800;line-height:1.05;color:#ffffff'>Finance<br>Agent</div>"
    "<div style='font-size:12px;color:#aebfdf;margin-top:10px'>Your AI Financial Research Assistant</div>"
    "</div>",
    unsafe_allow_html=True
)
st.sidebar.divider()

page = st.sidebar.radio(
    "WORKSPACE",
    [
        "Overview",
        "Stock Analysis",
        "ML Forecasting",
        "News Intelligence",
        "Company Comparison",
        "AI Finance Chatbot",
        "Financial Reports"
    ],
    format_func=lambda item: {
        "Overview": "▦   Market Overview",
        "Stock Analysis": "⌁   Stock Analysis",
        "ML Forecasting": "◫   ML Forecasting",
        "News Intelligence": "▤   News Intelligence",
        "Company Comparison": "⇄   Comparisons",
        "AI Finance Chatbot": "◉   AI Finance Chat",
        "Financial Reports": "▧   Financial Reports"
    }.get(item, item),
    label_visibility="collapsed"
)

st.sidebar.divider()

available_companies = [
    symbol for symbol in COMPANIES
    if symbol in reports
]

selected_company = None

if available_companies:

    selected_company = st.sidebar.selectbox(
        "Select Company",
        available_companies,
        format_func=lambda x: COMPANIES[x]["name"]
    )

else:
    st.sidebar.warning("No company reports are available.")

st.sidebar.divider()

st.sidebar.markdown("<div style='padding:10px 8px;border-radius:12px;background:#18365e;margin-top:10px'><span style='color:#b9a7ff;font-weight:700'>✦ Powered by GenAI</span><br><span style='font-size:11px;color:#aebfdf'>Financial insights workspace</span></div>", unsafe_allow_html=True)

st.sidebar.caption("DATA SOURCES")
st.sidebar.write("• Yahoo Finance")
st.sidebar.write("• NewsAPI")
st.sidebar.write("• Google Gemini")

st.sidebar.caption(
    "Educational project | Not investment advice"
)


# ==========================================
# DASHBOARD HEADER
# ==========================================

st.markdown(
    '<p class="main-title">Financial Intelligence Workspace</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-title">Explore market data, compare companies, track model forecasts, and ask your AI finance assistant.</p>',
    unsafe_allow_html=True
)


# ==========================================
# SELECTED REPORT DATA
# ==========================================

report = reports.get(selected_company, {}) if selected_company else {}

stock = report.get("stock_information", {})
sentiment = report.get("overall_sentiment", {})
forecast = report.get("stock_forecast", {})
news = report.get("news_sentiment", [])

company_name = (
    COMPANIES[selected_company]["name"]
    if selected_company else "No company selected"
)


# ==========================================
# PAGE 1: OVERVIEW
# ==========================================

if page == "Overview":

    if not report:
        st.warning("No company reports are available.")
        st.stop()

    st.markdown(
        f"""
        <div style="margin-bottom:22px;">
            <div style="font-size:12px;color:#64748b;font-weight:700;letter-spacing:.08em;">FINANCE AGENT / OVERVIEW</div>
            <h1 style="font-size:32px;font-weight:800;color:#0b1f3a;margin:5px 0;">Welcome to Finance Agent</h1>
            <p style="color:#718096;margin:0;">Your financial intelligence workspace at a glance.</p>
        </div>
        <div style="background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:22px 25px;border-radius:16px;color:white;margin-bottom:20px;">
            <div style="font-size:12px;color:#bfdbfe;font-weight:700;">SELECTED COMPANY</div>
            <div style="font-size:26px;font-weight:800;margin-top:5px;">{company_name}</div>
            <div style="font-size:13px;color:#dbeafe;">{report.get('ticker','N/A')} · Report generated: {report.get('generated_at','N/A')}</div>
        </div>
        """, unsafe_allow_html=True
    )

    st.markdown("### Market & Sentiment Snapshot")
    col1, col2, col3, col4 = st.columns(4)
    daily_change = stock.get("daily_change_percent")
    col1.metric("Latest Closing Price", money(stock.get("latest_close")), f"{daily_change:+.2f}%" if daily_change is not None else None)
    col2.metric("News Sentiment", sentiment.get("overall_sentiment", "N/A"))
    col3.metric("Sentiment Score", number(sentiment.get("sentiment_score")))
    col4.metric("Articles Analysed", sentiment.get("total_articles", 0))

    st.divider()
    left, right = st.columns([1, 1.15])
    with left:
        st.markdown("### Stock Performance")
        st.metric("Latest Close", money(stock.get("latest_close")))
        st.metric("Previous Close", money(stock.get("previous_close")))
        st.metric("Daily Change", f"{number(daily_change)}%")
    with right:
        st.markdown("### News Sentiment Analysis")
        sentiment_chart = pd.DataFrame({"Sentiment": ["Positive", "Negative", "Neutral"], "Articles": [sentiment.get("positive_articles", 0), sentiment.get("negative_articles", 0), sentiment.get("neutral_articles", 0)]})
        if sentiment_chart["Articles"].sum() > 0:
            fig = px.pie(sentiment_chart, names="Sentiment", values="Articles", hole=0.62)
            fig.update_traces(marker=dict(colors=["#16a34a", "#dc2626", "#94a3b8"]), textposition="inside", textinfo="percent+label")
            fig.update_layout(template="plotly_white", height=320, margin=dict(l=5,r=5,t=15,b=5), showlegend=False)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No sentiment data is available.")

    st.divider()
    st.markdown("### Machine Learning Insights")
    if forecast:
        a,b,c = st.columns(3)
        a.metric("Predicted Next Close", money(forecast.get("predicted_next_close")))
        b.metric("ML Algorithm", forecast.get("model", "N/A"))
        c.metric("Training Records", forecast.get("training_records", "N/A"))
    else:
        st.info("Forecast data is unavailable.")
    st.caption("For educational and informational purposes only. Market data may be delayed; forecasts are experimental and are not investment advice.")


# ==========================================
# PAGE 2: STOCK ANALYSIS
# ==========================================

elif page == "Stock Analysis":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;letter-spacing:.08em;'>FINANCE AGENT / STOCK ANALYSIS</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>Stock Market Analysis</h1><p style='color:#718096;'>Explore historical stock performance, price movements and trading activity.</p>", unsafe_allow_html=True)
    if not report:
        st.warning("Select a company with an available report.")
        st.stop()

    ticker = report.get("ticker", COMPANIES[selected_company]["ticker"])
    st.markdown(f"<div style='background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:18px 22px;border-radius:15px;color:white;margin:18px 0;'><div style='font-size:12px;color:#bfdbfe;'>SELECTED COMPANY</div><div style='font-size:24px;font-weight:800;'>{company_name}</div><div style='font-size:13px;color:#dbeafe;'>NSE Ticker: {ticker}</div></div>", unsafe_allow_html=True)
    st.markdown("### Analysis Settings")
    c1,c2=st.columns([2,1])
    with c1:
        period=st.selectbox("Select Historical Data Period",["1mo","3mo","6mo","1y","2y","5y"],index=3,key="stock_analysis_period")
    period_labels={"1mo":"1 Month","3mo":"3 Months","6mo":"6 Months","1y":"1 Year","2y":"2 Years","5y":"5 Years"}
    with c2:
        st.markdown("<div style='height:29px'></div>",unsafe_allow_html=True)
        load_data=st.button("Load Stock Market Data",type="primary",use_container_width=True)
    if load_data:
        with st.spinner("Retrieving historical stock data..."):
            try:
                history=yf.Ticker(ticker).history(period=period,auto_adjust=False)
                if history.empty:
                    st.error("No historical stock data returned.")
                else:
                    history=history.reset_index()
                    date_column=history.columns[0]
                    latest_close=history["Close"].iloc[-1]
                    highest_close=history["Close"].max()
                    lowest_close=history["Close"].min()
                    previous_close=history["Close"].iloc[-2] if len(history)>1 else None
                    daily_change=((latest_close-previous_close)/previous_close)*100 if previous_close is not None and previous_close != 0 else None
                    st.divider()
                    st.markdown("### Stock Performance Overview")
                    a,b,c,d=st.columns(4)
                    a.metric("Latest Available Close",money(latest_close),f"{daily_change:+.2f}%" if daily_change is not None else None)
                    b.metric("Highest Closing Price",money(highest_close))
                    c.metric("Lowest Closing Price",money(lowest_close))
                    d.metric("Trading Records",f"{len(history):,}")
                    st.divider()
                    st.markdown("### Historical Price Movement")
                    st.caption(f"Showing {period_labels[period]} of historical closing prices.")
                    fig=px.line(history,x=date_column,y="Close",labels={"Close":"Closing Price (₹)",date_column:"Date"})
                    fig.update_traces(line=dict(color="#2563eb",width=2.5),fill="tozeroy",fillcolor="rgba(37,99,235,0.08)",hovertemplate="Date: %{x}<br>Close: ₹%{y:,.2f}<extra></extra>")
                    fig.update_layout(template="plotly_white",height=430,hovermode="x unified",margin=dict(l=10,r=10,t=20,b=10),xaxis_title="Date",yaxis_title="Closing Price (₹)",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",xaxis=dict(showgrid=False),yaxis=dict(showgrid=True,gridcolor="#e2e8f0"))
                    st.plotly_chart(fig,width="stretch")
                    st.divider()
                    st.markdown("### Historical Trading Records")
                    st.caption("Latest 20 available trading records.")
                    display_history=history.tail(20).copy()
                    for column in ["Close","Open","High","Low"]:
                        if column in display_history.columns:
                            display_history[column]=display_history[column].map(lambda value:f"₹{value:,.2f}")
                    if "Volume" in display_history.columns:
                        display_history["Volume"]=display_history["Volume"].map(lambda value:f"{value:,.0f}")
                    st.dataframe(display_history,width="stretch",hide_index=True)
                    st.caption("Source: Yahoo Finance. Historical prices may be delayed and are not guaranteed to be real-time market prices.")
            except Exception as error:
                st.error(f"Unable to retrieve stock data: {error}")


# ==========================================
# PAGE 3: ML FORECASTING
# ==========================================

elif page == "ML Forecasting":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;'>FINANCE AGENT / MACHINE LEARNING</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>ML Stock Forecasting</h1><p style='color:#718096;'>Review the estimated next closing price and evaluate model performance against a simple baseline.</p>",unsafe_allow_html=True)
    if not report:
        st.warning("Select a company with an available report.")
        st.stop()
    if not forecast:
        st.warning("Forecast information is unavailable.")
        st.stop()
    st.markdown(f"<div style='background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:18px 22px;border-radius:15px;color:white;margin:16px 0;'><div style='font-size:12px;color:#bfdbfe;'>FORECAST FOR</div><div style='font-size:23px;font-weight:800;'>{company_name}</div><div style='font-size:13px;color:#dbeafe;'>{report.get('ticker','N/A')}</div></div>",unsafe_allow_html=True)
    a,b,c=st.columns(3)
    a.metric("Latest Actual Close",money(stock.get("latest_close")))
    b.metric("Predicted Next Close",money(forecast.get("predicted_next_close")))
    c.metric("Forecasting Model",forecast.get("model","N/A"))
    st.divider()
    st.markdown("### Model Performance Evaluation")
    evaluation=pd.DataFrame({"Metric":["MAE","RMSE"],"ML Model":[forecast.get("model_mae"),forecast.get("model_rmse")],"Naive Baseline":[forecast.get("baseline_mae"),forecast.get("baseline_rmse")]})
    st.dataframe(evaluation,width="stretch",hide_index=True)
    model_mae=forecast.get("model_mae")
    baseline_mae=forecast.get("baseline_mae")
    model_rmse=forecast.get("model_rmse")
    baseline_rmse=forecast.get("baseline_rmse")
    if model_mae is not None and baseline_mae is not None:
        chart_data=pd.DataFrame({"Model":["ML Model","Naive Baseline"],"MAE":[model_mae,baseline_mae]})
        fig=px.bar(chart_data,x="Model",y="MAE",text_auto=".2f",color="Model",color_discrete_sequence=["#2563eb","#94a3b8"])
        fig.update_layout(template="plotly_white",height=350,showlegend=False,margin=dict(l=10,r=10,t=20,b=10),yaxis_title="Mean Absolute Error (Lower is Better)")
        st.plotly_chart(fig,width="stretch")
        if model_mae<baseline_mae:
            st.success("The ML model has a lower MAE than the naive baseline on the evaluated test data.")
        else:
            st.warning("The naive baseline has a lower MAE than the ML model. The current model needs further improvement.")
    st.divider()
    st.markdown("### Dataset & Training Information")
    x,y=st.columns(2)
    x.metric("Training Records",forecast.get("training_records","N/A"))
    y.metric("Testing Records",forecast.get("testing_records","N/A"))
    st.info("Forecasts are experimental model estimates, not guaranteed future prices. Compare test metrics carefully; historical performance does not guarantee future results.")


# ==========================================
# PAGE 4: NEWS INTELLIGENCE
# ==========================================

elif page == "News Intelligence":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;'>FINANCE AGENT / NEWS</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>News Intelligence</h1><p style='color:#718096;'>Understand the tone of analysed financial news and review company-specific coverage.</p>",unsafe_allow_html=True)
    if not report:
        st.warning("Select a company with an available report.")
        st.stop()
    st.markdown(f"<div style='background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:18px 22px;border-radius:15px;color:white;margin:16px 0;'><div style='font-size:12px;color:#bfdbfe;'>NEWS COVERAGE FOR</div><div style='font-size:23px;font-weight:800;'>{company_name}</div><div style='font-size:13px;color:#dbeafe;'>{report.get('ticker','N/A')}</div></div>",unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    a.metric("Total Articles",sentiment.get("total_articles",0))
    b.metric("Positive Articles",sentiment.get("positive_articles",0))
    c.metric("Negative Articles",sentiment.get("negative_articles",0))
    d.metric("Neutral Articles",sentiment.get("neutral_articles",0))
    left,right=st.columns([1,1])
    with left:
        st.markdown("### Overall Sentiment")
        st.subheader(sentiment.get("overall_sentiment","N/A"))
        st.metric("Sentiment Score",number(sentiment.get("sentiment_score")))
    with right:
        st.markdown("### Sentiment Distribution")
        distribution=pd.DataFrame({"Sentiment":["Positive","Negative","Neutral"],"Articles":[sentiment.get("positive_articles",0),sentiment.get("negative_articles",0),sentiment.get("neutral_articles",0)]})
        if distribution["Articles"].sum()>0:
            fig=px.pie(distribution,names="Sentiment",values="Articles",hole=.6,color="Sentiment",color_discrete_map={"Positive":"#16a34a","Negative":"#dc2626","Neutral":"#94a3b8"})
            fig.update_layout(template="plotly_white",height=290,margin=dict(l=5,r=5,t=10,b=5),showlegend=True)
            st.plotly_chart(fig,width="stretch")
        else:
            st.info("No sentiment data is available.")
    st.divider()
    st.markdown("### Analysed Company News")
    if news:
        filter_value=st.selectbox("Filter articles by sentiment",["All","Positive","Negative","Neutral"],key="news_sentiment_filter")
        filtered_news=[article for article in news if filter_value=="All" or article.get("sentiment","").lower()==filter_value.lower()]
        st.caption(f"Showing {len(filtered_news)} of {len(news)} analysed articles.")
        for index,article in enumerate(filtered_news,start=1):
            title=article.get("title","Untitled Article")
            with st.expander(f"{index}. {title}"):
                sentiment_value=article.get("sentiment","N/A")
                st.markdown(f"**Sentiment:** {sentiment_value}")
                st.markdown("**Why it matters**")
                st.write(article.get("reason","N/A"))
                st.markdown("**Business Impact**")
                st.write(article.get("business_impact","N/A"))
                st.markdown("**Summary**")
                st.write(article.get("summary","N/A"))
                if article.get("url"):
                    st.markdown(f"[Read Original Article]({article['url']})")
    else:
        st.info("No analysed news articles are available.")
    st.caption("Sentiment reflects the tone of collected articles. It does not predict future share prices or establish the cause of market movements.")


# ==========================================
# PAGE 5: COMPANY COMPARISON
# ==========================================

elif page == "Company Comparison":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;'>FINANCE AGENT / COMPARISON</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>Company Performance Comparison</h1><p style='color:#718096;'>Compare key market indicators and news sentiment for two companies.</p>",unsafe_allow_html=True)
    if len(reports)<2:
        st.warning("At least two company reports are required.")
        st.stop()
    companies=list(reports.keys())
    st.markdown("### Choose Companies")
    col1,col2=st.columns(2)
    with col1:
        company1=st.selectbox("First Company",companies,format_func=lambda x:COMPANIES[x]["name"],key="comparison_company_1")
    with col2:
        company2=st.selectbox("Second Company",companies,index=1,format_func=lambda x:COMPANIES[x]["name"],key="comparison_company_2")
    if company1==company2:
        st.warning("Please select two different companies.")
    else:
        first=reports[company1]
        second=reports[company2]
        first_stock=first.get("stock_information",{})
        second_stock=second.get("stock_information",{})
        first_sentiment=first.get("overall_sentiment",{})
        second_sentiment=second.get("overall_sentiment",{})
        name1=COMPANIES[company1]["name"]
        name2=COMPANIES[company2]["name"]
        st.divider()
        st.markdown("### Performance Snapshot")
        x,y=st.columns(2)
        with x:
            st.markdown(f"**{name1}**")
            st.metric("Latest Close",money(first_stock.get("latest_close")),f"{first_stock.get('daily_change_percent'):+.2f}%" if first_stock.get("daily_change_percent") is not None else None)
            st.metric("News Sentiment",first_sentiment.get("overall_sentiment","N/A"))
        with y:
            st.markdown(f"**{name2}**")
            st.metric("Latest Close",money(second_stock.get("latest_close")),f"{second_stock.get('daily_change_percent'):+.2f}%" if second_stock.get("daily_change_percent") is not None else None)
            st.metric("News Sentiment",second_sentiment.get("overall_sentiment","N/A"))
        comparison_data=pd.DataFrame({"Metric":["Latest Close (₹)","Daily Change (%)","News Sentiment Score"],name1:[first_stock.get("latest_close"),first_stock.get("daily_change_percent"),first_sentiment.get("sentiment_score")],name2:[second_stock.get("latest_close"),second_stock.get("daily_change_percent"),second_sentiment.get("sentiment_score")]})
        st.divider()
        st.markdown("### Detailed Comparison")
        st.dataframe(comparison_data,width="stretch",hide_index=True)
        performance=pd.DataFrame({"Company":[name1,name2],"Daily Change (%)":[first_stock.get("daily_change_percent"),second_stock.get("daily_change_percent")] }).dropna()
        if not performance.empty:
            fig=px.bar(performance,x="Company",y="Daily Change (%)",color="Company",text_auto=".2f",color_discrete_sequence=["#2563eb","#94a3b8"])
            fig.update_layout(template="plotly_white",height=370,showlegend=False,margin=dict(l=10,r=10,t=20,b=10),yaxis_title="Daily Change (%)")
            st.plotly_chart(fig,width="stretch")
        st.caption("Comparison uses saved company reports. Check each report's generated date; values may not represent the same trading session.")


# ==========================================
# PAGE 6: AI FINANCE CHATBOT
# ==========================================

elif page == "AI Finance Chatbot":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;'>FINANCE AGENT / AI ASSISTANT</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>AI Finance Assistant</h1><p style='color:#718096;'>Ask questions about NSE stocks, company performance, news sentiment and financial reports.</p><div style='background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:16px 20px;border-radius:15px;color:white;margin:16px 0 20px;'><div style='font-size:16px;font-weight:800;'>Your conversational market research workspace</div><div style='font-size:13px;color:#dbeafe;margin-top:4px;'>Stock lookups · Multi-company comparisons · Financial report Q&A</div></div>",unsafe_allow_html=True)

    load_dotenv()

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "last_compared_companies" not in st.session_state:
        st.session_state.last_compared_companies = []

    if "last_comparison_snapshot" not in st.session_state:
        st.session_state.last_comparison_snapshot = []

    if st.button("Clear Chat"):

        st.session_state.chat_history = []
        st.session_state.last_compared_companies = []
        st.session_state.last_comparison_snapshot = []

        st.rerun()

    # Display existing messages

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask about a company, stock performance or forecast..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            answer = None

            with st.spinner(
                "Finance Agent is analysing your question..."
            ):

                try:

                    question_lower = question.lower()

                    # Keep predefined matching for individual stock lookups.
                    companies_found = find_companies_in_question(question)

                    comparison_question = (
                        is_stock_comparison_question(question)
                    )

                    price_question = is_stock_price_question(question)

                    explanation_question = (
                        any(term in question_lower for term in [
                            "why did",
                            "why was",
                            "why has",
                            "what caused",
                            "what is the reason",
                            "reason for",
                            "explain why",
                            "why would"
                        ])
                        and any(term in question_lower for term in [
                            "perform",
                            "performance",
                            "better",
                            "outperform",
                            "decline",
                            "drop"
                        ])
                    )

                    # ----------------------------------
                    # COMPARISON EXPLANATION FOLLOW-UP
                    # ----------------------------------

                    if (
                        explanation_question
                        and st.session_state.last_comparison_snapshot
                    ):

                        snapshot = st.session_state.last_comparison_snapshot
                        best = snapshot[0]
                        worst = snapshot[-1]
                        data_date = best["date"]

                        comparison_lines = []
                        for item in snapshot:
                            comparison_lines.append(
                                f"- **{item['name']}:** "
                                f"{item['change']:+.2f}%"
                            )

                        difference = best["change"] - worst["change"]

                        answer = (
                            f"### Why {best['name']} performed better\n\n"
                            f"Based on the comparison from **{data_date}**, "
                            f"{best['name']} recorded the smallest daily "
                            f"decline among the companies compared.\n\n"
                            + "\n".join(comparison_lines)
                            + "\n\n"
                            + f"{best['name']} outperformed "
                            f"{worst['name']} by **{difference:.2f} "
                            "percentage points** in daily percentage "
                            "performance.\n\n"
                            "**Important:** These figures show relative "
                            "performance, but they do not explain what "
                            "caused the share-price movements. The previous "
                            "comparison did not include date-matched news "
                            "or company announcements, so I cannot reliably "
                            "attribute the difference to a particular event. "
                            "I am using the previous comparison figures "
                            "rather than older saved company reports."
                        )

                    # ----------------------------------
                    # DYNAMIC COMPANY COMPARISON
                    # ----------------------------------

                    elif comparison_question:

                        follow_up_words = [
                            "which performed better",
                            "which is better",
                            "percentage difference",
                            "difference between them",
                            "compare them",
                            "who performed better",
                            "which company performed better"
                        ]

                        is_follow_up = any(
                            word in question_lower
                            for word in follow_up_words
                        )

                        # A follow-up without company names reuses the
                        # previous comparison instead of searching again.
                        if (
                            is_follow_up
                            and st.session_state.last_compared_companies
                            and len(find_companies_in_question(question)) == 0
                        ):

                            selected_companies = (
                                st.session_state.last_compared_companies
                            )

                        else:
                            selected_companies, resolution_error = (
                                resolve_dynamic_companies(question)
                            )

                        if len(selected_companies) >= 2:

                            # Keep every identified company. The comparison
                            # formatter supports two or more companies.
                            answer = format_dynamic_comparison(
                                selected_companies
                            )

                            # Save only a successfully retrieved comparison.
                            if not answer.startswith("Unable to retrieve") and not answer.startswith("Daily percentage change is unavailable"):
                                st.session_state.last_compared_companies = (
                                    selected_companies
                                )

                        else:

                            answer = (
                                "I could not identify at least two distinct "
                                "companies for comparison. Please include the "
                                "company names, for example: Compare TCS, "
                                "Infosys, and Wipro."
                            )

                    # ----------------------------------
                    # DYNAMIC STOCK PRICE LOOKUP
                    # ----------------------------------

                    elif price_question:

                        if len(companies_found) == 1:

                            answer = format_dynamic_stock(
                                companies_found[0]
                            )

                        elif len(companies_found) > 1:

                            answer = (
                                "I found multiple companies in your "
                                "question. Please ask about one company "
                                "at a time.\n\n"
                            )

                            for company in companies_found:

                                answer += (
                                    f"- {company['name']} "
                                    f"({company['ticker']})\n"
                                )

                        else:

                            # Try dynamic Yahoo Finance search.

                            search_term = extract_company_search_term(
                                question
                            )

                            search_results = search_dynamic_companies(
                                search_term
                            )

                            if len(search_results) == 1:

                                answer = format_dynamic_stock(
                                    search_results[0]
                                )

                            elif len(search_results) > 1:

                                st.session_state.pending_stock_candidates = (
                                    search_results
                                )

                                answer = (
                                    "I found multiple possible companies. "
                                    "Please select the correct company "
                                    "from the choices below."
                                )

                            else:

                                answer = (
                                    "I could not identify the company "
                                    "or find it through Yahoo Finance.\n\n"
                                    "Try entering its full company name "
                                    "or NSE ticker."
                                )

                    # ----------------------------------
                    # EXISTING GEMINI REPORT QUESTIONS
                    # ----------------------------------

                    else:

                        try:

                            answer = generate_gemini_answer(
                                question,
                                reports,
                                st.session_state.chat_history
                            )

                        except Exception as error:

                            st.warning(
                                "Gemini is currently unavailable. "
                                "Using the local financial report instead."
                            )

                            answer = create_fallback_answer(
                                question,
                                reports
                            )

                            print("Gemini error:", error)

                except Exception as error:

                    answer = (
                        "I encountered an error while processing "
                        "your request. Please try again.\n\n"
                        f"Technical details: {error}"
                    )

                    print("Finance Agent error:", error)

            st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

    # ------------------------------------------
    # AMBIGUOUS COMPANY SELECTION
    # ------------------------------------------

    if "pending_stock_candidates" in st.session_state:

        candidates = st.session_state.pending_stock_candidates

        if candidates:

            st.divider()

            st.subheader("Select the Company")

            candidate_labels = [
                f"{item['name']} ({item['ticker']})"
                for item in candidates
            ]

            selected_index = st.selectbox(
                "Matching NSE companies",
                range(len(candidates)),
                format_func=lambda index: candidate_labels[index],
                key="dynamic_company_selection"
            )

            if st.button("Get Stock Information"):

                selected = candidates[selected_index]

                with st.spinner("Retrieving stock information..."):

                    result = format_dynamic_stock(selected)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": result
                })

                del st.session_state.pending_stock_candidates

                st.rerun()


# ==========================================
# PAGE 7: FINANCIAL REPORTS
# ==========================================

elif page == "Financial Reports":

    st.markdown("<div style='font-size:12px;color:#64748b;font-weight:700;'>FINANCE AGENT / REPORTS</div><h1 style='font-size:32px;color:#0b1f3a;margin:5px 0;'>Financial Reports</h1><p style='color:#718096;'>Review generated company data, AI-assisted insights and download the underlying report.</p>",unsafe_allow_html=True)
    if not report:
        st.warning("Select a company with an available report.")
        st.stop()
    insights_file=DATA_FOLDER/f"{selected_company.lower()}_gemini_insights.json"
    insights_data=load_json(insights_file)
    st.markdown(f"<div style='background:linear-gradient(120deg,#0b1f3a,#1d4ed8);padding:18px 22px;border-radius:15px;color:white;margin:16px 0;'><div style='font-size:12px;color:#bfdbfe;'>COMPANY REPORT</div><div style='font-size:23px;font-weight:800;'>{company_name}</div><div style='font-size:13px;color:#dbeafe;'>Ticker: {report.get('ticker','N/A')} · Generated: {report.get('generated_at','N/A')}</div></div>",unsafe_allow_html=True)
    a,b=st.columns(2)
    a.metric("Latest Closing Price",money(stock.get("latest_close")))
    b.metric("Articles Analysed",sentiment.get("total_articles",0))
    st.divider()
    st.markdown("### Gemini Financial Insights")
    if insights_data:
        st.markdown(insights_data.get("financial_insights","No insights available."))
    else:
        st.info("Gemini insights are not available for this company yet.")
    st.divider()
    st.markdown("### Unified Financial Report")
    st.caption("The raw JSON contains the structured data used by the Finance Agent.")
    with st.expander("View Raw Unified Report"):
        st.json(report)
    st.download_button(label="Download Unified Report (JSON)",data=json.dumps(report,indent=4,default=str),file_name=f"{selected_company.lower()}_unified_report.json",mime="application/json",type="primary")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Finance Agent | Python | Machine Learning | Gemini | Streamlit"
)

st.caption(
    "For educational and informational purposes only. "
    "Market data may be delayed. Forecasts are experimental "
    "and this application does not provide investment advice."
)
