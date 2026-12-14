# 💹 Finance Agent – AI-Powered Financial Analysis Platform

An interactive, AI-powered financial analysis application built with Python and Streamlit. Finance Agent helps users explore stock market performance, analyze financial news, generate machine learning-based stock forecasts, compare companies, and obtain financial insights through an AI-powered chatbot.

---

## 📌 1. Project Overview

Finance Agent is a financial analysis platform designed to bring multiple financial research capabilities into a single application.

The application combines financial market data, machine learning, natural language processing, data visualization, and Generative AI to help users understand stock market information more efficiently.

Users can select companies, explore historical stock prices, analyze financial news sentiment, generate stock forecasts, compare company performance, and interact with an AI finance chatbot.

**Project Goal:** To develop an intelligent financial assistant that simplifies stock market research and provides interactive, data-driven financial insights.

## 🎯 2. Key Objectives

- Retrieve and analyze historical stock market data.
- Visualize stock price movements and trading trends.
- Apply machine learning techniques for stock price forecasting.
- Analyze financial news and identify sentiment.
- Compare the performance of multiple companies.
- Integrate a Generative AI-powered financial chatbot.
- Present financial information through interactive dashboards.
- Provide company financial reports and insights.

## 🚀 3. Application Features

The application contains seven main modules.

### 1. Overview Dashboard

- Displays an overview of selected companies.
- Presents important stock market information.
- Provides an interactive financial dashboard.
- Helps users quickly understand available financial insights.

### 2. Stock Market Analysis

- Retrieves historical stock market data using Yahoo Finance.
- Displays historical stock prices.
- Visualizes stock price movements and trading activity.
- Allows users to explore different historical data periods.
- Presents stock performance using interactive charts.

### 3. Machine Learning Forecasting

- Uses machine learning techniques for stock price forecasting.
- Includes Random Forest-based forecasting models.
- Processes historical stock market information.
- Displays forecast results and visualizations.
- Supports model performance evaluation against a baseline.

### 4. News Intelligence

- Retrieves financial and business-related news.
- Analyzes news content using sentiment analysis.
- Identifies positive, negative, and neutral sentiment.
- Helps users understand the general tone of financial news.
- Presents relevant news articles and sentiment insights.

### 5. Company Comparison

- Allows users to compare two companies.
- Compares historical stock performance.
- Displays stock price movements and daily changes.
- Helps users understand differences in company performance.

### 6. AI Finance Chatbot

- Integrates Google's Gemini Generative AI model.
- Allows users to ask finance-related questions.
- Provides conversational financial explanations.
- Supports company-related questions and financial insights.
- Combines AI capabilities with available application data where supported.

### 7. Financial Reports

- Provides access to available company financial reports.
- Organizes saved financial information.
- Helps users explore company-related financial insights.
- Connects report information with other application modules.

## 🛠️ 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web application |
| Pandas | Data processing and analysis |
| NumPy | Numerical computations |
| Scikit-learn | Machine learning |
| Random Forest | Stock forecasting model |
| Yahoo Finance (yfinance) | Historical stock market data |
| Plotly | Interactive charts and visualizations |
| Google Gemini API | Generative AI chatbot |
| News API | Financial news retrieval |
| Python-dotenv | Environment variable management |
| Joblib / Pickle | Saving and loading trained models |

## 🏗️ 5. System Architecture

The application follows a modular architecture.

**Application workflow:**

1. The user interacts with the Streamlit interface.
2. The application retrieves the selected company's information.
3. External APIs provide market data, news, and AI capabilities.
4. Python modules process and analyze the collected information.
5. Machine learning models generate forecasts using available historical data.
6. The application presents the results through dashboards, charts, reports, and chatbot responses.

### Architecture Overview

```text
                 USER
                   |
                   v
          STREAMLIT APPLICATION
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
   Stock Data    News Data   AI Chatbot
       |           |           |
       v           v           v
   yfinance     News API    Gemini API
       |           |           |
       +-----------+-----------+
                   |
                   v
          DATA PROCESSING
                   |
        +----------+----------+
        |          |          |
        v          v          v
    Analysis   Sentiment   Machine Learning
        |          |          |
        +----------+----------+
                   |
                   v
         FINANCIAL INSIGHTS
                   |
                   v
       STREAMLIT DASHBOARDS
```

## 📂 6. Project Structure

```text
Finance-Agent/
│
├── app.py
├── config.py
├── company_search.py
├── requirements.txt
├── README.md
│
├── data/
│   └── Saved financial data, reports and news
│
├── models/
│   └── Saved machine learning models
│
├── .gitignore
│
└── Other Python modules
```

*The project also contains additional Python modules used for data processing, financial analysis, forecasting, news intelligence, and chatbot functionality.*

## ⚙️ 7. Installation and Setup

Follow these instructions to run the application locally.

### Prerequisites

- Python 3.10 or later
- Git
- Internet connection
- Google Gemini API key
- News API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/dwijesh217/Finance-Agent.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Finance-Agent
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

If Windows blocks script execution, you can use the virtual environment's Python executable directly.

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure API Keys

Create a `.env` file in the project root directory.

Add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
NEWS_API_KEY=your_news_api_key
```

Replace the placeholder values with your own API keys.

**Important:** Never upload your `.env` file or expose API keys on GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 🔑 8. API Integrations

### Yahoo Finance

Used to retrieve historical stock market information, including stock prices and trading data.

### Google Gemini API

Used to power the AI finance chatbot and generate conversational financial insights.

### News API

Used to retrieve financial and business news articles for news intelligence and sentiment analysis.

## 🤖 9. Machine Learning

The project incorporates machine learning for stock price forecasting.

**Random Forest Regression** is used to model relationships in historical stock market data and generate forecasts.

The application also includes model evaluation and baseline comparisons to help assess forecasting performance.

Machine learning predictions are experimental estimates. They cannot guarantee future stock prices or market movements.

## 📊 10. Data Visualization

Plotly is used to create interactive financial visualizations.

The application provides visual representations of:

- Historical stock prices.
- Stock performance trends.
- Company comparisons.
- Machine learning forecasts.
- Financial news sentiment.

## 🔐 11. Security and Configuration

- API keys are stored in environment variables.
- The `.env` file is excluded from Git tracking.
- API credentials should never be hardcoded into source files.
- Users should configure their own API credentials.
- Avoid committing personal or confidential financial information.

## ⚠️ 12. Limitations

- Stock market information depends on the availability and update frequency of external data providers.
- Yahoo Finance data may be delayed.
- Machine learning forecasts are estimates and may not accurately predict actual market movements.
- News sentiment represents the tone of retrieved articles, not a guaranteed prediction of stock performance.
- AI-generated responses may occasionally contain inaccurate information.
- External API availability and rate limits can affect application functionality.

## 🔮 13. Future Enhancements

- Add more advanced machine learning forecasting models.
- Improve model evaluation and forecasting accuracy.
- Introduce additional technical indicators.
- Add portfolio tracking and performance analytics.
- Implement personalized watchlists.
- Improve financial report analysis.
- Add more financial news sources.
- Enhance the AI chatbot with document-based financial question answering.
- Deploy the application on Streamlit Community Cloud.

## 👨‍💻 14. Developer

**Project:** Finance Agent

**Category:** Generative AI | Machine Learning | Data Science | Financial Analytics

**GitHub:** [dwijesh217](https://github.com/dwijesh217)

**Repository:** [Finance-Agent](https://github.com/dwijesh217/Finance-Agent)

## ⚖️ 15. Disclaimer

Finance Agent is an educational and analytical project developed for learning and demonstration purposes.

The information, forecasts, and AI-generated responses provided by this application are not financial advice. Users should conduct independent research before making any investment decisions.

---

**Built with Python, Machine Learning, Generative AI, and Streamlit.**