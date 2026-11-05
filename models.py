from database import get_db_connection, record_price_point


class Product:


    def __init__(
        self,
        product_name,
        description="",
        price="",
        reviews="",
        latest_reviews="",
        site_source="",
        image_url="",
        product_url="",
        rating=0,
        review_count=0,
        sentiment_score=0.0,
        sentiment_label="Neutral",
        positive_pct=70,
        neutral_pct=20,
        negative_pct=10,
        pros="[]",
        cons="[]"
    ):
        self.product_name = product_name
        self.description = description
        self.price = price
        self.reviews = reviews
        self.latest_reviews = latest_reviews
        self.site_source = site_source
        self.image_url = image_url
        self.product_url = product_url
        self.rating = rating
        self.review_count = review_count
        self.sentiment_score = sentiment_score
        self.sentiment_label = sentiment_label
        self.positive_pct = positive_pct
        self.neutral_pct = neutral_pct
        self.negative_pct = negative_pct
        self.pros = pros
        self.cons = cons

    def save(self):
        conn = get_db_connection()

        conn.execute("""
            INSERT INTO products (
                product_name,
                description,
                price,
                reviews,
                latest_reviews,
                site_source,
                image_url,
                product_url,
                rating,
                review_count,
                sentiment_score,
                sentiment_label,
                positive_pct,
                neutral_pct,
                negative_pct,
                pros,
                cons
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            self.product_name,
            self.description,
            self.price,
            self.reviews,
            self.latest_reviews,
            self.site_source,
            self.image_url,
            self.product_url,
            self.rating,
            self.review_count,
            self.sentiment_score,
            self.sentiment_label,
            self.positive_pct,
            self.neutral_pct,
            self.negative_pct,
            self.pros,
            self.cons
        ))

        conn.commit()
        conn.close()

        # Log price history point
        try:
            record_price_point(self.product_name, self.site_source, self.price)
        except Exception as e:
            print(f"[WARNING] Could not record price history point: {e}")


    @staticmethod
    def get_all():
        conn = get_db_connection()

        products = conn.execute("""
            SELECT *
            FROM products
            ORDER BY created_at DESC
        """).fetchall()

        conn.close()

        return products

    @staticmethod
    def search_by_name(query):
        conn = get_db_connection()

        products = conn.execute("""
            SELECT *
            FROM products
            WHERE product_name LIKE ?
            ORDER BY created_at DESC
        """, (f"%{query}%",)).fetchall()

        conn.close()

        return products

    @staticmethod
    def clear_all():
        conn = get_db_connection()

        conn.execute("DELETE FROM products")

        conn.commit()
        conn.close()