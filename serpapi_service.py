import requests
import json
from models import Product
from sentiment_analyzer import SentimentAnalyzer

analyzer = SentimentAnalyzer()


class SerpApiService:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://serpapi.com/search"

    def search_products(self, query, site=None):
        """Search for products using SerpAPI with reviews extraction"""
        query = query.strip()

        params = {
            'engine': 'google_shopping',
            'q': query,
            'api_key': self.api_key,
            'hl': 'en',
            'gl': 'in',
            'no_cache': 'true'
        }

        if site:
            params['q'] = f'{query} site:{site}'

        print(f"Searching with params: { {k: v for k, v in params.items() if k != 'api_key'} }")

        products = []
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()
            print(f"Raw API response keys: {list(data.keys())}")

            if 'error' in data:
                print(f"API error: {data.get('error')}")
                return products

            for key, value in data.items():
                if key == 'shopping_results' and isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict) and any(k in item for k in ['title', 'name', 'price']):
                            product = self._create_product_from_item(item)
                            if product:
                                products.append(product)
                    break

            print(f"Parsed {len(products)} products")

        except requests.exceptions.RequestException as e:
            print(f"Error fetching data from SerpAPI: {e}")

        return products

    def search_multiple_sites(self, query, sites=None):
        """Search for products across multiple sites"""
        if sites is None:
            sites = ['amazon.com', 'walmart.com', 'ebay.com', 'bestbuy.com']

        all_products = []

        print("Trying general search without site filter...")
        general_products = self.search_products(query)
        all_products.extend(general_products)

        for site in sites:
            print(f"Searching {site} for: {query}")
            try:
                site_products = self.search_products(query, site)
                print(f"Found {len(site_products)} products from {site}")

                for product in site_products:
                    try:
                        product.save()
                    except Exception as e:
                        print(f"Error saving product to database: {e}")

                all_products.extend(site_products)

            except Exception as e:
                print(f"Error searching {site}: {e}")
                continue

        unique_products = []
        seen = set()
        for product in all_products:
            identifier = f"{product.product_name}_{product.site_source}"
            if identifier not in seen:
                seen.add(identifier)
                unique_products.append(product)

        print(f"Total unique products found: {len(unique_products)}")
        return unique_products

    def test_api_connection(self):
        """Test SerpAPI connection with detailed debugging"""
        test_params = {
            'engine': 'google_shopping',
            'q': 'iphone',
            'api_key': self.api_key,
            'hl': 'en',
            'gl': 'in'
        }

        try:
            response = requests.get(self.base_url, params=test_params, timeout=30)
            data = response.json()

            print("=" * 60)
            print("API Connection Test Results:")
            print("=" * 60)
            print(f"Status Code: {response.status_code}")
            print(f"Response Keys: {list(data.keys())}")

            if 'shopping_results' in data:
                results = data['shopping_results']
                print(f"Success! Found {len(results)} products")
                if results:
                    sample = results[0]
                    print(f"Sample product: {sample.get('title', 'N/A')}")
                    print(f"Price: {sample.get('price', 'N/A')}")
            else:
                print("No shopping_results key in response")

            return response.status_code == 200

        except Exception as e:
            print(f"Error testing API connection: {e}")
            return False

    def _create_product_from_item(self, item):
        """Create Product object from item data with reviews extraction"""
        try:
            product_name = (
                item.get('title') or
                item.get('name') or
                item.get('product') or
                item.get('offer', {}).get('title') or
                'Unknown Product'
            )

            description = (
                item.get('description') or
                item.get('snippet') or
                item.get('summary') or
                item.get('offer', {}).get('snippet') or
                'No description available'
            )

            price_raw = (
                item.get('price') or
                item.get('price_with_shipping') or
                item.get('current_price') or
                item.get('extracted_price') or
                item.get('offer', {}).get('price') or
                item.get('prices') or
                'Price not available'
            )

            price = self._format_price(price_raw)
            reviews_summary = self._format_reviews_summary(item)
            latest_reviews = self._extract_latest_reviews(item)

            site_source = (
                item.get('source') or
                item.get('seller') or
                item.get('store') or
                item.get('merchant', {}).get('name') or
                'Unknown'
            )

            image_url = self._extract_image_url(item)

            product_url = (
                item.get('link') or
                item.get('product_link') or
                item.get('url') or
                item.get('offer', {}).get('link') or
                ''
            )

            rating = item.get('rating') or 0
            review_count = (
                item.get('reviews') or
                item.get('review_count') or
                item.get('total_reviews') or
                0
            )

            rating_val = float(rating) if isinstance(rating, (int, float)) else 0
            count_val = int(review_count) if isinstance(review_count, (int, float)) else 0

            # Run sentiment & pros/cons extraction
            sentiment_res = analyzer.analyze_product(
                product_name=str(product_name),
                description=str(description),
                reviews=reviews_summary,
                latest_reviews=latest_reviews,
                rating=rating_val,
                review_count=count_val
            )

            return Product(
                product_name=str(product_name)[:500],
                description=str(description)[:1000],
                price=str(price)[:100],
                reviews=reviews_summary[:500],
                latest_reviews=latest_reviews[:2000],
                site_source=str(site_source)[:100],
                image_url=image_url,
                product_url=str(product_url)[:500],
                rating=rating_val,
                review_count=count_val,
                sentiment_score=sentiment_res['sentiment_score'],
                sentiment_label=sentiment_res['sentiment_label'],
                positive_pct=sentiment_res['positive_pct'],
                neutral_pct=sentiment_res['neutral_pct'],
                negative_pct=sentiment_res['negative_pct'],
                pros=sentiment_res['pros'],
                cons=sentiment_res['cons']
            )


        except Exception as e:
            print(f"Error creating product from item: {e}")
            return None

    def _format_price(self, price_raw):
        """Format raw price value into a display string"""
        if isinstance(price_raw, (int, float)):
            return f"₹{price_raw:,.2f}"
        return str(price_raw) if price_raw else "Price not available"

    def _format_reviews_summary(self, item):
        """Build a short reviews summary string from item data"""
        rating = item.get('rating')
        review_count = item.get('reviews') or item.get('review_count') or item.get('total_reviews')
        if rating and review_count:
            return f"Rating: {rating}/5 | Total Reviews: {review_count}"
        elif rating:
            return f"Rating: {rating}/5"
        return "No rating available"

    def _extract_latest_reviews(self, item):
        """Extract any preview review text if present"""
        reviews = item.get('reviews_data') or item.get('review_snippets')
        if reviews:
            return str(reviews)
        return "No detailed reviews available"

    def _extract_image_url(self, item):
        """Extract the best available image URL"""
        return (
            item.get('thumbnail') or
            item.get('image') or
            item.get('image_url') or
            ''
        )