
import json
from config import COMPANIES
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

print("FINANCE AGENT - NEWS DEDUPLICATION")
print("---------------------------------")

for symbol, details in COMPANIES.items():
    print(symbol, "-", details["name"])

company_symbol = input("\nEnter company symbol: ").upper()

if company_symbol not in COMPANIES:
    print("Invalid company selection!")
    raise SystemExit

company = COMPANIES[company_symbol]

input_file = f"data/{company_symbol.lower()}_relevant_news.json"

try:
    with open(input_file, "r", encoding="utf-8") as file:
        articles = json.load(file)
except FileNotFoundError:
    print("News file not found:", input_file)
    raise SystemExit

if not articles:
    print("No articles available.")
    raise SystemExit

# Extract headlines
titles = [
    article.get("title") or ""
    for article in articles
]

# Convert headlines into numerical vectors
vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2)
)

tfidf_matrix = vectorizer.fit_transform(titles)

# Calculate headline similarity
similarity_matrix = cosine_similarity(tfidf_matrix)
print("\nHEADLINE SIMILARITY SCORES")
print("--------------------------")

for i in range(len(titles)):
    for j in range(i + 1, len(titles)):
        print(
            f"Article {i + 1} vs Article {j + 1}: "
            f"{similarity_matrix[i][j]:.2f}"
        )

unique_articles = []
duplicate_articles = []

threshold = 0.30

for i, article in enumerate(articles):

    is_duplicate = False

    for j in range(i):

        if similarity_matrix[i][j] >= threshold:
            is_duplicate = True
            break

    if is_duplicate:
        duplicate_articles.append(article)
    else:
        unique_articles.append(article)

# Save unique articles
output_file = f"data/{company_symbol.lower()}_unique_news.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(unique_articles, file, indent=4, ensure_ascii=False)

print("\n================================")
print("NEWS DEDUPLICATION COMPLETED")
print("================================")

print("Company:", company["name"])
print("Original Articles:", len(articles))
print("Unique Articles:", len(unique_articles))
print("Duplicate Articles:", len(duplicate_articles))

print("\nSaved File:", output_file)

print("\nDuplicate Articles:")

for article in duplicate_articles:
    print("-", article.get("title", "No title"))
