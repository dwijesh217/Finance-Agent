
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Gemini API key not found!")
else:
    try:
        # Connect to Gemini
        client = genai.Client(api_key=API_KEY)

        # Send a test prompt
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Explain what a stock market is in simple words."
        )

        print("Gemini API Connected Successfully!")
        print("\nGemini Response:")
        print(response.text)

    except Exception as error:
        print("Gemini API Error:", error)
