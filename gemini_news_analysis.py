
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
        # Connect to Gemini
        client = genai.Client(api_key=API_KEY)

        # Read filtered TCS news
        with open("data/tcs_news.json", "r", encoding="utf-8") as file:
            articles = json.load(file)

        if not articles:
            print("No TCS news articles available for analysis.")

        else:
            for article in articles:

                title = article.get("title", "")
                description = article.get("description", "")
                content = article.get("content", "")

                prompt = f"""
                You are a financial news analysis assistant.

                Analyze the following news article about TCS.

                Article Title: {title}
                Description: {description}
                Content: {content}

                Provide your analysis using these sections:

                1. Sentiment: Positive, Negative, or Neutral
                2. Reason: Explain why you selected this sentiment.
                3. Business Impact: Explain the possible impact on TCS.
                4. Summary: Summarize the article in 3 sentences.

                Important:
                - Use only information supported by the article.
                - Do not invent financial figures or company benefits.
                - Distinguish between direct company impact and indirect impact.
                - Do not treat sentiment as a guaranteed stock price movement.
                """

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                print("\n================================")
                print("TCS FINANCIAL NEWS ANALYSIS")
                print("================================")

                print("\nArticle:", title)
                print("\nGemini Analysis:")
                print(response.text)

    except Exception as error:
        print("Analysis Error:", error)
