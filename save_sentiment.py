
import os
import json
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Gemini API key not found!")

else:
    try:
        client = genai.Client(api_key=API_KEY)

        # Read TCS news
        with open("data/tcs_news.json", "r", encoding="utf-8") as file:
            articles = json.load(file)

        sentiment_results = []

        for article in articles:

            title = article.get("title", "")
            description = article.get("description", "")
            content = article.get("content", "")

            prompt = f"""
            Analyze this TCS news article.

            Title: {title}
            Description: {description}
            Content: {content}

            Return your analysis with these sections:

            Sentiment: Positive, Negative, or Neutral
            Reason: Explain the sentiment.
            Business Impact: Explain possible impact on TCS.
            Summary: Summarize in 3 sentences.

            Use only information supported by the article.
            Do not guarantee stock price movement.
            """

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            result = {
                "title": title,
                "url": article.get("url", ""),
                "sentiment_analysis": response.text
            }

            sentiment_results.append(result)

            print("\nAnalyzed:", title)
            print(response.text)

        # Save results
        os.makedirs("data", exist_ok=True)

        with open("data/sentiment_results.json", "w", encoding="utf-8") as file:
            json.dump(
                sentiment_results,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\n================================")
        print("SENTIMENT ANALYSIS COMPLETED")
        print("================================")
        print("Articles Analyzed:", len(sentiment_results))
        print("Results saved to: data/sentiment_results.json")

    except Exception as error:
        print("Analysis Error:", error)
