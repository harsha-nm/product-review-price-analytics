
import os
import json
import math

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from database import (
    init_db,
    get_price_history_for_product,
    create_price_alert,
    get_cached_search,
    save_cached_search
)

from serpapi_service import SerpApiService
from models import Product
from price_predictor import PricePredictor


# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing. Set it in your .env file."
    )

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=1024 * 1024
)

init_db()


# ============================================================
# 2. HOME PAGE
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")


# ============================================================
# 3. PRODUCT SERIALIZATION
# ============================================================

def parse_json_list(value):
    """Safely convert stored JSON lists into Python lists."""

    if isinstance(value, list):
        return value

    if not value:
        return []

    if isinstance(value, str):
        try:
            result = json.loads(value)
            return result if isinstance(result, list) else []
        except (ValueError, TypeError):
            return []

    return []


def serialize_product(product):
    """Convert a product object or SQLite row to JSON."""

    predictor = PricePredictor()

    if isinstance(product, dict) or hasattr(product, "keys"):

        keys = product.keys()

        def get_value(key, default=None):
            return product[key] if key in keys else default

    else:

        def get_value(key, default=None):
            return getattr(product, key, default)

    product_name = get_value("product_name", "")
    price = get_value("price", 0)

    prediction = predictor.analyze_price_trend(
        product_name,
        price
    )

    return {
        "id": get_value("id"),
        "product_name": product_name,
        "description": get_value("description"),
        "price": price,
        "reviews": get_value("reviews"),
        "latest_reviews": get_value("latest_reviews"),
        "site_source": get_value("site_source"),
        "image_url": get_value("image_url"),
        "product_url": get_value("product_url"),
        "rating": get_value("rating", 0),
        "review_count": get_value("review_count", 0),
        "sentiment_score": get_value("sentiment_score", 0.0),
        "sentiment_label": get_value("sentiment_label", "Neutral"),
        "positive_pct": get_value("positive_pct", 70),
        "neutral_pct": get_value("neutral_pct", 20),
        "negative_pct": get_value("negative_pct", 10),
        "pros": parse_json_list(get_value("pros", "[]")),
        "cons": parse_json_list(get_value("cons", "[]")),
        "prediction": prediction,
        "created_at": (
            str(get_value("created_at"))
            if get_value("created_at") is not None
            else None
        )
    }


# ============================================================
# 4. LIVE PRODUCT SEARCH
# ============================================================

@app.route("/search", methods=["POST"])
def search_products():

    query = request.form.get("query", "").strip()
    sites_input = request.form.get("sites", "").strip()

    if not query:
        return jsonify({
            "error": "Query is required"
        }), 400

    if len(query) > 200:
        return jsonify({
            "error": "Search query is too long"
        }), 400

    sites = [
        site.strip()
        for site in sites_input.split(",")
        if site.strip()
    ]

    if len(sites) > 10:
        return jsonify({
            "error": "Too many store filters"
        }), 400

    try:

        # Return cached results when available.
        if not sites:

            cached_data = get_cached_search(query)

            if cached_data:

                print(f"[CACHE HIT] {query}")

                return jsonify({
                    "success": True,
                    "products": cached_data,
                    "count": len(cached_data),
                    "cached": True
                })

        if not SERPAPI_KEY:
            return jsonify({
                "error": "Product search API is not configured"
            }), 503

        print(f"[SEARCH] {query}")

        service = SerpApiService(SERPAPI_KEY)

        if sites:
            products = service.search_multiple_sites(
                query,
                sites
            )
        else:
            products = service.search_multiple_sites(query)

        # Save products to SQLite.
        for product in products:

            try:
                product.save()
            except Exception:
                app.logger.exception(
                    "Could not save a product"
                )

        products_data = [
            serialize_product(product)
            for product in products
        ]

        # Cache results.
        if not sites and products_data:

            save_cached_search(
                query,
                products_data
            )

        print(
            f"[OK] Found {len(products_data)} products"
        )

        return jsonify({
            "success": True,
            "products": products_data,
            "count": len(products_data),
            "cached": False
        })

    except Exception:

        app.logger.exception("Product search failed")

        return jsonify({
            "error": "Product search failed. Check server logs."
        }), 500


# ============================================================
# 5. GET STORED PRODUCTS
# ============================================================

@app.route("/products", methods=["GET"])
def get_products():

    try:

        products = Product.get_all()

        products_data = [
            serialize_product(product)
            for product in products
        ]

        return jsonify({
            "success": True,
            "products": products_data,
            "count": len(products_data)
        })

    except Exception:

        app.logger.exception("Unable to retrieve products")

        return jsonify({
            "error": "Unable to retrieve products"
        }), 500


# ============================================================
# 6. SEARCH LOCAL DATABASE
# ============================================================

@app.route("/search-db", methods=["POST"])
def search_database():

    query = request.form.get("query", "").strip()

    if not query:
        return jsonify({
            "error": "Query is required"
        }), 400

    if len(query) > 200:
        return jsonify({
            "error": "Search query is too long"
        }), 400

    try:

        products = Product.search_by_name(query)

        products_data = [
            serialize_product(product)
            for product in products
        ]

        return jsonify({
            "success": True,
            "products": products_data,
            "count": len(products_data)
        })

    except Exception:

        app.logger.exception("Database search failed")

        return jsonify({
            "error": "Database search failed"
        }), 500


# ============================================================
# 7. PRICE HISTORY AND PREDICTION
# ============================================================

@app.route("/price-history", methods=["GET", "POST"])
def price_history():

    if request.method == "POST":

        product_name = request.form.get(
            "product_name", ""
        ).strip()

        price_str = request.form.get(
            "price", ""
        ).strip()

    else:

        product_name = request.args.get(
            "product_name", ""
        ).strip()

        price_str = request.args.get(
            "price", ""
        ).strip()

    if not product_name:
        return jsonify({
            "error": "Product name is required"
        }), 400

    if len(product_name) > 300:
        return jsonify({
            "error": "Product name is too long"
        }), 400

    try:

        history = get_price_history_for_product(
            product_name
        )

        prediction = PricePredictor().analyze_price_trend(
            product_name,
            price_str,
            history
        )

        return jsonify({
            "success": True,
            "product_name": product_name,
            "history": history,
            "prediction": prediction,
            "count": len(history)
        })

    except Exception:

        app.logger.exception("Price history request failed")

        return jsonify({
            "error": "Unable to retrieve price history"
        }), 500


# ============================================================
# 8. PRICE ALERT ACCESS CONTROL
# ============================================================

@app.route("/alerts/all", methods=["GET"])
def get_alerts():

    # This application does not yet implement
    # authenticated user-specific alert retrieval.
    #
    # Returning every saved alert publicly would
    # expose other users' information.
    #
    # Keep this endpoint disabled until authentication
    # and per-user database queries are implemented.

    return jsonify({
        "success": False,
        "error": (
            "Alert listing is unavailable until "
            "user authentication is implemented."
        )
    }), 403


# ============================================================
# 9. TRENDING PRODUCT KEYWORDS
# ============================================================

@app.route("/trending", methods=["GET"])
def trending_keywords():

    trending = [
        "iPhone 15 Pro",
        "Wireless Noise Cancelling Headphones",
        "Gaming Laptop 16GB RAM",
        "Smart Watch Series 9",
        "4K Ultra HD Smart TV",
        "Mechanical Gaming Keyboard"
    ]

    return jsonify({
        "success": True,
        "trending": trending
    })


# ============================================================
# 10. CREATE PRICE ALERT
# ============================================================

@app.route("/set-alert", methods=["POST"])
def set_alert():

    product_name = request.form.get(
        "product_name", ""
    ).strip()

    target_price = request.form.get(
        "target_price", ""
    ).strip()

    if not product_name or not target_price:

        return jsonify({
            "error": "Product name and target price are required"
        }), 400

    if len(product_name) > 300:

        return jsonify({
            "error": "Product name is too long"
        }), 400

    try:

        price = float(target_price)

        if not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid price")

    except (ValueError, OverflowError):

        return jsonify({
            "error": "Invalid target price"
        }), 400

    try:

        alert_id = create_price_alert(
            product_name,
            price
        )

        return jsonify({
            "success": True,
            "message": (
                f"Price alert set for {product_name} "
                f"at ₹{price:,.2f}"
            ),
            "alert_id": alert_id
        })

    except Exception:

        app.logger.exception("Price alert creation failed")

        return jsonify({
            "error": "Unable to create price alert"
        }), 500


# ============================================================
# 11. SECURITY RESPONSE HEADERS
# ============================================================

@app.after_request
def add_security_headers(response):

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )

    response.headers["Cache-Control"] = "no-store"

    return response


# ============================================================
# 12. LOCAL DEVELOPMENT SERVER
# ============================================================

if __name__ == "__main__":

    print("=" * 55)
    print("PRODUCT REVIEW & PRICE ANALYTICS")
    print("=" * 55)
    print("Starting Flask application...")
    print("URL: http://127.0.0.1:5000")
    print("Debug Mode: OFF")
    print("=" * 55)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
