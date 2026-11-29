import os
import json

from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

from database import (
    init_db,
    get_price_history_for_product,
    create_price_alert,
    get_all_price_alerts,
    get_cached_search,
    save_cached_search
)

from serpapi_service import SerpApiService
from models import Product
from price_predictor import PricePredictor

app = Flask(__name__)
load_dotenv()

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing. Set it in your .env file."
    )
SERPAPI_KEY = os.getenv("SERPAPI_KEY")

# Initialize database
init_db()



@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/test-api')
def test_api():
    """Test SerpAPI connection"""
    serpapi_service = SerpApiService(SERPAPI_KEY)
    success = serpapi_service.test_api_connection()

    return jsonify({
        'success': success,
        'message': 'API test completed - check console for details'
    })


import json


def serialize_product(product):
    """Serialize product dict or object to JSON dictionary including sentiment & price prediction data"""
    predictor = PricePredictor()

    if isinstance(product, dict) or hasattr(product, 'keys'):
        pros_raw = product['pros'] if 'pros' in product.keys() and product['pros'] else '[]'
        cons_raw = product['cons'] if 'cons' in product.keys() and product['cons'] else '[]'
        try:
            pros = json.loads(pros_raw) if isinstance(pros_raw, str) else (pros_raw or [])
        except Exception:
            pros = []
        try:
            cons = json.loads(cons_raw) if isinstance(cons_raw, str) else (cons_raw or [])
        except Exception:
            cons = []

        p_name = product['product_name']
        p_price = product['price']
        prediction = predictor.analyze_price_trend(p_name, p_price)

        return {
            'id': product['id'] if 'id' in product.keys() else None,
            'product_name': p_name,
            'description': product['description'],
            'price': p_price,
            'reviews': product['reviews'],
            'latest_reviews': product['latest_reviews'],
            'site_source': product['site_source'],
            'image_url': product['image_url'],
            'product_url': product['product_url'],
            'rating': product['rating'] if 'rating' in product.keys() else 0,
            'review_count': product['review_count'] if 'review_count' in product.keys() else 0,
            'sentiment_score': product['sentiment_score'] if 'sentiment_score' in product.keys() else 0.0,
            'sentiment_label': product['sentiment_label'] if 'sentiment_label' in product.keys() else 'Neutral',
            'positive_pct': product['positive_pct'] if 'positive_pct' in product.keys() else 70,
            'neutral_pct': product['neutral_pct'] if 'neutral_pct' in product.keys() else 20,
            'negative_pct': product['negative_pct'] if 'negative_pct' in product.keys() else 10,
            'pros': pros,
            'cons': cons,
            'prediction': prediction,
            'created_at': str(product['created_at']) if 'created_at' in product.keys() else None
        }
    else:
        pros_raw = getattr(product, 'pros', '[]')
        cons_raw = getattr(product, 'cons', '[]')
        try:
            pros = json.loads(pros_raw) if isinstance(pros_raw, str) else (pros_raw or [])
        except Exception:
            pros = []
        try:
            cons = json.loads(cons_raw) if isinstance(cons_raw, str) else (cons_raw or [])
        except Exception:
            cons = []

        prediction = predictor.analyze_price_trend(product.product_name, product.price)

        return {
            'product_name': product.product_name,
            'description': product.description,
            'price': product.price,
            'reviews': product.reviews,
            'latest_reviews': product.latest_reviews,
            'site_source': product.site_source,
            'image_url': product.image_url,
            'product_url': product.product_url,
            'rating': product.rating,
            'review_count': product.review_count,
            'sentiment_score': getattr(product, 'sentiment_score', 0.0),
            'sentiment_label': getattr(product, 'sentiment_label', 'Neutral'),
            'positive_pct': getattr(product, 'positive_pct', 70),
            'neutral_pct': getattr(product, 'neutral_pct', 20),
            'negative_pct': getattr(product, 'negative_pct', 10),
            'pros': pros,
            'cons': cons,
            'prediction': prediction
        }


@app.route('/debug-search')
def debug_search():
    """Debug search with a known working query"""
    serpapi_service = SerpApiService(SERPAPI_KEY)
    test_products = serpapi_service.search_products("iphone")
    products_data = [serialize_product(p) for p in test_products]

    return jsonify({
        'success': True,
        'products': products_data,
        'count': len(products_data)
    })


@app.route('/search', methods=['POST'])
def search_products():
    """Search for products with 24h SQLite caching"""
    query = request.form.get('query', '').strip()
    sites_input = request.form.get('sites', '').strip()

    if not query:
        return jsonify({'error': 'Query is required'}), 400

    sites = []
    if sites_input:
        sites = [site.strip() for site in sites_input.split(',') if site.strip()]

    # 1. Check 24h SQLite cache first (if no custom site filters specified)
    if not sites:
        cached_data = get_cached_search(query)
        if cached_data:
            print(f"[CACHE HIT] Returning 24h cached results for '{query}'")
            return jsonify({
                'success': True,
                'products': cached_data,
                'count': len(cached_data),
                'cached': True
            })

    print(f"[SEARCH] Fetching live SerpAPI results - Query: '{query}', Sites: {sites}")
    serpapi_service = SerpApiService(SERPAPI_KEY)

    try:
        if sites:
            products = serpapi_service.search_multiple_sites(query, sites)
        else:
            products = serpapi_service.search_multiple_sites(query)

        # Save products to database
        for product in products:
            try:
                product.save()
            except Exception as e:
                print(f"[WARNING] Could not save product: {e}")

        products_data = [serialize_product(p) for p in products]

        # Save to SQLite cache
        if not sites and products_data:
            save_cached_search(query, products_data)

        print(f"[OK] Search completed - Found {len(products_data)} products")

        return jsonify({
            'success': True,
            'products': products_data,
            'count': len(products_data),
            'cached': False
        })

    except Exception as e:
        print(f"[ERROR] Search error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/products')
def get_products():
    """Get all products from database"""
    try:
        products = Product.get_all()
        products_data = [serialize_product(p) for p in products]

        return jsonify({
            'success': True,
            'products': products_data,
            'count': len(products_data)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/search-db', methods=['POST'])
def search_database():
    """Search products in database"""
    query = request.form.get('query', '')

    if not query:
        return jsonify({'error': 'Query is required'}), 400

    try:
        products = Product.search_by_name(query)
        products_data = [serialize_product(p) for p in products]

        return jsonify({
            'success': True,
            'products': products_data,
            'count': len(products_data)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/price-history', methods=['GET', 'POST'])
def price_history():
    """Get price history records and AI price prediction for a product"""
    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        price_str = request.form.get('price', '').strip()
    else:
        product_name = request.args.get('product_name', '').strip()
        price_str = request.args.get('price', '').strip()

    if not product_name:
        return jsonify({'error': 'Product name is required'}), 400

    try:
        history = get_price_history_for_product(product_name)
        prediction = PricePredictor().analyze_price_trend(product_name, price_str, history)

        return jsonify({
            'success': True,
            'product_name': product_name,
            'history': history,
            'prediction': prediction,
            'count': len(history)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/alerts/all')
def get_alerts():
    """Get all active price alerts"""
    try:
        alerts = get_all_price_alerts()
        return jsonify({'success': True, 'alerts': alerts, 'count': len(alerts)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/trending')
def trending_keywords():
    """Get trending search queries and categories"""
    trending = [
        "iPhone 15 Pro",
        "Wireless Noise Cancelling Headphones",
        "Gaming Laptop 16GB RAM",
        "Smart Watch Series 9",
        "4K Ultra HD Smart TV",
        "Mechanical Gaming Keyboard"
    ]
    return jsonify({'success': True, 'trending': trending})


@app.route('/set-alert', methods=['POST'])
def set_alert():
    """Create a price drop alert"""
    product_name = request.form.get('product_name', '').strip()
    target_price = request.form.get('target_price', '').strip()

    if not product_name or not target_price:
        return jsonify({'error': 'Product name and target price are required'}), 400

    try:
        t_price = float(target_price)
    except ValueError:
        return jsonify({'error': 'Invalid target price'}), 400

    alert_id = create_price_alert(product_name, t_price)

    return jsonify({
        'success': True,
        'message': f'Price alert set for {product_name} at ₹{t_price:,.2f}',
        'alert_id': alert_id
    })


@app.route('/db-status')
def db_status():



    """Check database status"""
    try:
        products = Product.get_all()
        return jsonify({
            'success': True,
            'total_products': len(products),
            'products': [dict(product) for product in products]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
