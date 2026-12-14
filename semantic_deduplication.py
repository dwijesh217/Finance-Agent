
import os
import json
from dotenv import load_dotenv
from google import genai
from config import COMPANIES

print("FINANCE AGENT - SEMANTIC NEWS DEDUPLICATION")
print("------------------------------------------")

# Load Gemini API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key not found in .env!")
    raise SystemExit

client = genai.Client(api_key=api_key)

# Display companies
for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

# Load relevant news
input_file = f"data/{company_symbol.lower()}_relevant_news.json"

try:
    with open(input_file, "r", encoding="utf-8") as file:
        articles = json.load(file)
except FileNotFoundError:
    print("Relevant news file not found:", input_file)
    raise SystemExit

if not articles:
    print("No articles available.")
    raise SystemExit

# Prepare article information for Gemini
article_text = ""

for i, article in enumerate(articles, start=1):
    title = article.get("title") or "No title"
    description = article.get("description") or "No description"

    article_text += (
        f"\nArticle {i}:\n"
        f"Title: {title}\n"
        f"Description: {description}\n"
    )

prompt = f"""
You are a financial news deduplication assistant.

Your task is to identify articles that report the SAME real-world news event.

Important rules:
1. Group articles only when they describe the same specific event.
2. Different headlines about the same partnership, announcement,
   court ruling or business event should be grouped together.
3. Do not group articles merely because they mention the same company.
4. Keep unrelated events in separate groups.
5. Every article must appear in exactly one group.
6. Use the article numbers provided below.
7. Do not invent article numbers.

Return valid JSON only, in this exact format:

{{
    "groups": [
        [1, 2, 3],
        [4],
        [5, 6]
    ]
}}

Articles:

{article_text}
"""

print("\nSending headlines to Gemini...")
print("Identifying articles covering the same events...")

try:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    response_text = response.text.strip()

    # Remove Markdown code fences if Gemini includes them
    if response_text.startswith("```"):
        response_text = response_text.replace("```json", "", 1)
        response_text = response_text.replace("```", "").strip()

    result = json.loads(response_text)
    groups = result["groups"]

except Exception as error:
    print("\nGemini analysis failed:", error)
    raise SystemExit

# Validate Gemini's article groups
try:
    normalized_groups = []

    for group in groups:
        if not isinstance(group, list) or not group:
            raise ValueError("Invalid or empty group.")

        if any(type(index) is not int for index in group):
            raise ValueError("Article numbers must be integers.")

        normalized_groups.append(group)

    all_indices = [
        index
        for group in normalized_groups
        for index in group
    ]

    expected_indices = list(range(1, len(articles) + 1))

    if sorted(all_indices) != expected_indices:
        raise ValueError(
            "Gemini returned missing, repeated or invalid article numbers."
        )

except (KeyError, TypeError, ValueError) as error:
    print("\nInvalid grouping returned by Gemini:", error)
    print("No output file was created.")
    raise SystemExit

# Sort groups by their first article number
normalized_groups.sort(key=lambda group: min(group))

# Keep one representative article per group
unique_articles = []
duplicate_articles = []

print("\nNEWS EVENT GROUPS")
print("-----------------")

for group_number, group in enumerate(normalized_groups, start=1):

    group = sorted(group)
    representative_index = group[0] - 1

    representative = articles[representative_index]
    unique_articles.append(representative)

    print(f"\nEvent Group {group_number}:")
    print("Representative:", representative.get("title", "No title"))

    for article_number in group[1:]:
        duplicate = articles[article_number - 1]
        duplicate_articles.append(duplicate)

        print("Duplicate:", duplicate.get("title", "No title"))

# Save unique news
output_file = f"data/{company_symbol.lower()}_unique_news.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(
        unique_articles,
        file,
        indent=4,
        ensure_ascii=False
    )

print("\n================================")
print("SEMANTIC DEDUPLICATION COMPLETED")
print("================================")

print("Company:", company["name"])
print("Original Articles:", len(articles))
print("Unique Articles:", len(unique_articles))
print("Duplicate Articles:", len(duplicate_articles))
print("Saved File:", output_file)
