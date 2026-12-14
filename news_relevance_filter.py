
import json
from config import COMPANIES

print("FINANCE AGENT - NEWS RELEVANCE FILTER")
print("------------------------------------")

# Display companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]
company_name = company["name"]

# Get company aliases
aliases = company.get("aliases", [company_name, company_symbol])

# Load company news
input_file = f"data/{company_symbol.lower()}_news.json"

try:
    with open(input_file, "r", encoding="utf-8") as file:
        articles = json.load(file)
except FileNotFoundError:
    print("News file not found:", input_file)
    raise SystemExit

relevant_articles = []
unrelated_articles = []

# Check each article
for article in articles:

    title = article.get("title") or ""
    description = article.get("description") or ""
    content = article.get("content") or ""

    article_text = " ".join([title, description, content]).lower()

    # Check all company aliases
    if any(alias.lower() in article_text for alias in aliases):
        relevant_articles.append(article)
    else:
        unrelated_articles.append(article)

# Save relevant articles
output_file = f"data/{company_symbol.lower()}_relevant_news.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        relevant_articles,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n================================")
print("NEWS RELEVANCE FILTER COMPLETED")
print("================================")

print("Total Articles:", len(articles))
print("Relevant Articles:", len(relevant_articles))
print("Unrelated Articles:", len(unrelated_articles))

print("\nSaved File:", output_file)

print("\nUnrelated Articles:")

for article in unrelated_articles:
    print("-", article.get("title", "No title"))
