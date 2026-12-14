
import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Gemini API key not found!")
    raise SystemExit

print("FINANCE AGENT - GEMINI FINANCIAL INSIGHTS")
print("-----------------------------------------")

# Display available companies
from config import COMPANIES

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

# Load unified financial report
input_file = (
    f"data/{company_symbol.lower()}_unified_report.json"
)

if not os.path.exists(input_file):
    print("Unified report not found:", input_file)
    raise SystemExit

with open(input_file, "r", encoding="utf-8") as file:
    report = json.load(file)

print("\nGenerating Gemini financial insights...")

# Connect to Gemini
client = genai.Client(api_key=API_KEY)

# Prepare prompt
prompt = f"""
You are a financial news analysis assistant.

Analyse the following financial report for
{company['name']}.

FINANCIAL REPORT:
{json.dumps(report, indent=2)}

Generate a structured analysis containing:

1. Company Overview
   Briefly explain the available stock and news information.

2. Stock Performance Analysis
   Interpret the latest closing price and daily percentage change.

3. News Sentiment Analysis
   Explain the overall news sentiment and important developments.

4. Positive Factors
   Identify important positive developments from the news.

5. Negative Factors and Risks
   Identify negative developments or risks.
   If none are present in the supplied articles, clearly say so.
   Do not invent risks.

6. ML Forecast Evaluation
   Explain the predicted price and compare Random Forest
   evaluation metrics with the naive baseline.
   Clearly mention which model performed better.

7. Overall Assessment
   Summarise the available evidence and its limitations.

IMPORTANT RULES:
- Use only the information in the supplied report.
- Do not invent financial figures or company developments.
- Do not treat news sentiment as a stock price prediction.
- Do not present the ML forecast as a guaranteed result.
- Do not provide buy, sell or hold recommendations.
- Mention when the available number of news articles is limited.
- Use simple, professional language.

Return the analysis with clear headings.
"""

try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    insights = response.text

    if not insights:
        print("Gemini returned an empty response.")
        raise SystemExit

    # Prepare output
    result = {
        "company": company["name"],
        "ticker": company["ticker"],
        "financial_insights": insights
    }

    # Save insights
    output_file = (
        f"data/{company_symbol.lower()}_gemini_insights.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("\n================================")
    print("GEMINI FINANCIAL INSIGHTS")
    print("================================")

    print(insights)

    print("\n================================")
    print("INSIGHTS SAVED SUCCESSFULLY")
    print("================================")

    print("File:", output_file)

except Exception as error:
    print("\nGemini API Error:", error)
