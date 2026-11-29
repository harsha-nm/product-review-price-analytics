
<div align="center">

# 🛒 Product Review & Price Analytics

### E-Commerce Product Comparison, Price Intelligence & AI Sentiment Analysis

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![NLTK](https://img.shields.io/badge/NLTK-VADER_NLP-green?style=for-the-badge)
![SerpAPI](https://img.shields.io/badge/SerpAPI-Google_Shopping-blue?style=for-the-badge)

**A Python Flask web application for searching products, comparing prices, analyzing review sentiment, and exploring price trends across online stores.**

[![Source Code](https://img.shields.io/badge/Source_Code-GitHub-181717?style=for-the-badge&logo=github)](https://github.com/harsha-nm/product-review-price-analytics)

</div>

---

## 📌 Project Overview

Product Review & Price Analytics is an e-commerce analytics application developed as an MCA project.

It combines live product search, product comparison, review sentiment analysis, and price intelligence into a single web interface.

The application uses SerpAPI to retrieve Google Shopping results, Python and Flask for backend processing, SQLite for local data storage, and NLTK VADER for sentiment analysis.

### 🎯 Project Objectives

- Aggregate product listings from online shopping sources.
- Compare product prices and ratings.
- Analyze available review text using natural language processing.
- Identify positive and negative product characteristics.
- Visualize product pricing and sentiment information.
- Support product research through interactive filters and comparisons.

---

## 📸 Application Screenshots

### 🔍 1. Live Product Search

Search for products using keywords and apply filters for price, ratings, sentiment, and sorting.

![Live Product Search](product-search.png)

### 📊 2. Market Overview & Store Comparison

View product search results, price comparisons, store information, ratings, and sentiment classifications.

![Market Overview Analytics](product-analytics.png)

### 🤖 3. Product Cards & Sentiment Analysis

Explore individual product cards with prices, sentiment breakdowns, highlights, drawbacks, bookmarks, and price tracking controls.

![Product Sentiment Analysis](product-sentiment.png)

---

## ✨ Key Features

### 🔎 1. Live Product Search

- Google Shopping integration through SerpAPI.
- Product search using keywords.
- Optional store filtering.
- Product prices and ratings.
- Sorting and filtering options.
- SQLite-based search result caching.

### 🤖 2. AI Review Sentiment Analysis

Uses NLTK VADER to analyze available product review text.

**Sentiment Categories:**

- Positive
- Neutral
- Negative

The application also presents sentiment percentage breakdowns and extracts product highlights and potential drawbacks.

**Note:** Sentiment results depend on the quality and availability of source review data.

### 💰 3. Product Price Comparison

- Compare prices across returned shopping listings.
- View store information and product ratings.
- Identify the lowest listed price.
- Display smart badges such as Lowest Price and Top Rated.
- Select products for side-by-side comparison.

**Important:** Listings may represent different product models or configurations. Prices should be compared only after verifying that the products are equivalent.

### 📈 4. Price History & Analytics

- Store observed product prices in SQLite.
- Retrieve available price history.
- Visualize historical prices using Chart.js.
- Display price trend analysis.
- Provide price prediction indicators.

Price predictions are analytical estimates, not guaranteed future prices.

### 🔔 5. Price Alerts & Bookmarks

- Set target price alerts.
- Store alert information in SQLite.
- Bookmark products for later reference.
- Access saved product information.

### 📤 6. Export & Reporting

- Export product information to CSV.
- Generate print-friendly reports.
- Use browser printing to save reports as PDF.

### 🎨 7. Interactive User Interface

- Responsive product search interface.
- Glassmorphism-inspired design.
- Light and dark mode.
- Product cards and comparison tables.
- Search loading indicators.
- Interactive filtering and sorting.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Product Search API | SerpAPI |
| NLP / Sentiment Analysis | NLTK VADER |
| Data Visualization | Chart.js |
| Environment Configuration | python-dotenv |
| Version Control | Git and GitHub |

---

## 🏗️ System Architecture

```text
                  USER
                   |
                   v
         Web Interface (HTML/CSS/JS)
                   |
                   v
              Flask Backend
                   |
        +----------+-----------+
        |          |           |
        v          v           v
     SerpAPI    NLTK VADER    SQLite
        |          |           |
        v          v           v
    Shopping    Sentiment    Products
     Results    Analysis     Price History
                             Search Cache
                             Price Alerts
        |          |           |
        +----------+-----------+
                   |
                   v
         Product Analytics Engine
                   |
                   v
          Interactive Dashboard
```

---

## 🔄 Application Workflow

1. The user enters a product keyword.
2. Flask checks the local search cache.
3. If necessary, SerpAPI retrieves shopping results.
4. Product data is processed and stored locally.
5. The application prepares sentiment and price analytics.
6. The frontend displays product cards and comparison information.
7. The user can filter results, inspect price history, bookmark products, and export reports.

---

## 🚀 Installation & Local Setup

### Prerequisites

- Python 3.13 (used during development)
- Git
- Internet connection for live product search
- A valid SerpAPI key

### Step 1 — Clone the Repository

```powershell
git clone https://github.com/harsha-nm/product-review-price-analytics.git

cd product-review-price-analytics
```

### Step 2 — Create a Virtual Environment

```powershell
python -m venv venv
```

Activate the virtual environment in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3 — Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

Create a file named `.env` in the project root.

Add:

```env
FLASK_SECRET_KEY=replace_with_a_random_secret_key
SERPAPI_KEY=replace_with_your_serpapi_key
```

Generate a secure Flask secret key using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the example values with your actual configuration.

**Never commit your `.env` file or API keys to GitHub.**

### Step 5 — Run the Flask Application

```powershell
python app.py
```

Open the application in your browser:

**http://127.0.0.1:5000**

### Step 6 — Test Product Search

1. Enter a product keyword such as `iPhone 15`.
2. Click **Search Live Products**.
3. Wait for the API response.
4. Explore product cards, prices, ratings, and sentiment information.
5. Try filtering and comparing products.

---

## 📁 Project Structure

```text
product-review-price-analytics/
|
|-- app.py
|-- database.py
|-- models.py
|-- price_predictor.py
|-- sentiment_analyzer.py
|-- serpapi_service.py
|-- scraper.py
|-- requirements.txt
|-- dockerfile
|-- .gitignore
|-- README.md
|
|-- templates/
|   |-- index.html
|
|-- product-search.png
|-- product-analytics.png
|-- product-sentiment.png
|
|-- products.db
```

**File descriptions:**

| File | Purpose |
|---|---|
| `app.py` | Flask application and API endpoints |
| `database.py` | SQLite database operations |
| `models.py` | Product model and data operations |
| `price_predictor.py` | Price trend and prediction logic |
| `sentiment_analyzer.py` | NLP sentiment analysis |
| `serpapi_service.py` | Google Shopping API integration |
| `scraper.py` | Alternative product retrieval logic |
| `templates/index.html` | Application frontend |
| `requirements.txt` | Python dependencies |

---

## 🗄️ Database Components

The application uses SQLite to manage product-related information.

Key data components include:

- Products
- Price history
- Search cache
- Price alerts
- Sentiment information

SQLite supports local persistence and retrieval of application data.

---

## 📊 Demonstration Results

During a local demonstration using the keyword `iphone 15`, the application displayed:

| Metric | Observed Result |
|---|---|
| Search Query | iphone 15 |
| Returned Product Listings | 40 |
| Price Comparison | Available |
| Sentiment Breakdown | Displayed |
| Store Comparison Matrix | Displayed |
| Product Cards | Displayed |

These are demonstration results, not fixed benchmark values. Live results may change based on API responses and search conditions.

---

## 🎓 Skills Demonstrated

- Python Programming
- Flask Backend Development
- REST API Integration
- SQLite Database Management
- Natural Language Processing
- Sentiment Analysis
- Data Visualization
- E-Commerce Analytics
- Frontend Development
- API Error Handling
- Git and GitHub

---

## ⚠️ Limitations & Future Improvements

### Current Limitations

- Live product search requires a valid SerpAPI key.
- Search results may include unrelated products.
- Product listings may represent different configurations or variants.
- Review sentiment quality depends on available text.
- Price history grows as observations are collected.
- Price predictions should not be interpreted as guaranteed outcomes.

### Planned Improvements

- Improve product search relevance and filtering.
- Normalize product names and model configurations.
- Improve product matching across sellers.
- Add automated testing.
- Enhance price prediction evaluation.
- Strengthen authentication and deployment security.
- Improve analytics dashboard reporting.

---

## 🔐 Security Notes

- Keep API keys and Flask secrets in `.env`.
- Never commit credentials to version control.
- Use a newly generated Flask secret key for each deployment.
- Do not expose Flask's development server publicly.
- Disable debug mode and use a production WSGI server before deployment.
- Review local database contents before publishing them.

---

## 👨‍💻 Author

**Harsha N M**

MCA Student | Aspiring Data Analyst & Full-Stack Developer

📍 Bengaluru, Karnataka, India

[![GitHub](https://img.shields.io/badge/GitHub-harsha--nm-181717?style=for-the-badge&logo=github)](https://github.com/harsha-nm)

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin)](https://www.linkedin.com/in/harsha-nm-463934251/)

---

<div align="center">

### ⭐ Thank you for visiting this project!

**Built with Python, Flask, SQLite, and Natural Language Processing.**

</div>
