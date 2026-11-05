# 🛒 Product Review Aggregator & Price Analytics Suite (MCA Project)

An intelligent e-commerce product aggregator, sentiment analysis, price comparison, and price history tracking web application built using **Python (Flask)**, **SQLite**, **NLTK NLP VADER**, **SerpAPI (Google Shopping)**, and **Chart.js**.

---

## 🌟 Key Features

1. **🤖 AI Review Sentiment Analysis & Pros/Cons Extraction**:
   - Uses `NLTK VADER` sentiment intensity analyzer to compute compound sentiment scores and polarity breakdowns (% Positive, Neutral, Negative).
   - Domain-specific feature keyword extraction to classify product **Pros (✓)** (e.g. *High Quality Display*, *Long Battery Endurance*) and **Cons (✗)** (e.g. *Battery Drain*, *Higher Price Point*).

2. **📊 Price Analytics & Side-by-Side Comparison**:
   - Stores historical price points in SQLite database (`price_history` table).
   - Interactive line graphs using **Chart.js** displaying price trends over time.
   - Side-by-Side Product Comparison Matrix allowing users to compare up to 4 selected products.

3. **🏷️ Smart Deal Badging Engine**:
   - 🏷️ **Lowest Price**: Highlights cheapest product across sellers.
   - 💎 **Best Value**: Calculates optimal price-to-rating/sentiment score ratio.
   - 🌟 **Top Rated**: Highlights products with highest star ratings.

4. **👤 User Authentication & Price Drop Alerts**:
   - User Registration (`/register`) and Login (`/login`) with Werkzeug password hashing.
   - Target price drop alerts stored per user account.

5. **🎨 Modern Glassmorphism UI & Dark Mode**:
   - Glassmorphism translucent interface with smooth micro-animations.
   - Toggle switch (`🌙 Dark Mode` / `☀️ Light Mode`).
   - Animated Shimmer Skeleton Loaders while fetching live API search results.

6. **📄 CSV Export & Printable PDF Reports**:
   - One-click **CSV Report Exporter** (`products_report.csv`).
   - Clean printable PDF stylesheet for project submission.

---

## 🛠️ Technology Stack

- **Backend Framework**: Python 3.13, Flask
- **NLP Engine**: NLTK VADER (SentimentIntensityAnalyzer)
- **Database**: SQLite3 (Auto-migrating schema with `products`, `price_history`, `users`, `price_alerts` tables)
- **API Integration**: SerpAPI (Google Shopping & Multi-store engine)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism & CSS Variables), JavaScript (ES6+ async/await)
- **Charts & Visualizations**: Chart.js CDN

---

## 🚀 Installation & Running Locally

### 1. Prerequisites
Ensure you have Python 3.9+ installed on your system.

### 2. Setup Virtual Environment & Install Dependencies
```powershell
# Navigate to the project directory
cd "c:\productr Review\mca project\productreview\productreview"

# Install requirements
.\venv\Scripts\pip.exe install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the project folder with your SerpAPI key:
```env
SERPAPI_KEY=your_serpapi_key_here
```

### 4. Run the Server
```powershell
.\venv\Scripts\python.exe app.py
```
Open **`http://localhost:5000`** in your browser!

---

## 📁 Project Structure

```
productreview/
│
├── app.py                   # Main Flask application & API routes
├── database.py              # SQLite database schema, connections & migrations
├── models.py                # Product data model & database queries
├── sentiment_analyzer.py    # NLTK VADER NLP sentiment engine & pros/cons extractor
├── serpapi_service.py       # Live product scraping service via SerpAPI
├── scraper.py               # Alternative fallback scraper module
├── requirements.txt         # Project dependencies
├── dockerfile               # Docker container build script
└── templates/
    └── index.html           # Glassmorphism Single Page Interface
```
