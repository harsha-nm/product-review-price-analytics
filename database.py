import sqlite3

DATABASE = "products.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            description TEXT,
            price TEXT,
            reviews TEXT,
            latest_reviews TEXT,
            site_source TEXT,
            product_url TEXT,
            image_url TEXT,
            rating REAL DEFAULT 0,
            review_count INTEGER DEFAULT 0,
            sentiment_score REAL DEFAULT 0,
            sentiment_label TEXT DEFAULT 'Neutral',
            positive_pct INTEGER DEFAULT 70,
            neutral_pct INTEGER DEFAULT 20,
            negative_pct INTEGER DEFAULT 10,
            pros TEXT DEFAULT '[]',
            cons TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Auto-migration for missing columns on existing tables
    existing_columns = [row['name'] for row in cursor.execute("PRAGMA table_info(products)").fetchall()]

    new_columns = [
        ("product_url", "TEXT"),
        ("image_url", "TEXT"),
        ("rating", "REAL DEFAULT 0"),
        ("review_count", "INTEGER DEFAULT 0"),
        ("sentiment_score", "REAL DEFAULT 0"),
        ("sentiment_label", "TEXT DEFAULT 'Neutral'"),
        ("positive_pct", "INTEGER DEFAULT 70"),
        ("neutral_pct", "INTEGER DEFAULT 20"),
        ("negative_pct", "INTEGER DEFAULT 10"),
        ("pros", "TEXT DEFAULT '[]'"),
        ("cons", "TEXT DEFAULT '[]'")
    ]

    for col_name, col_type in new_columns:
        if col_name not in existing_columns:
            try:
                cursor.execute(f"ALTER TABLE products ADD COLUMN {col_name} {col_type}")
                print(f"Added column {col_name} to products table")
            except Exception as e:
                print(f"Could not add column {col_name}: {e}")

    # Create price_history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            site_source TEXT,
            price_val REAL,
            price_str TEXT,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create price_alerts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS price_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            target_price REAL NOT NULL,
            current_price REAL,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create search_cache table for 24h SerpAPI caching
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS search_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_hash TEXT UNIQUE NOT NULL,
            results_json TEXT NOT NULL,
            cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    print("[OK] Database initialized successfully with price_alerts, search_cache, sentiment and price_history tables")


def record_price_point(product_name, site_source, price_str):
    """Parse numeric price and record historical price point in SQLite"""
    if not product_name or not price_str:
        return

    import re
    clean_price = re.sub(r'[^\d.]', '', str(price_str))
    try:
        price_val = float(clean_price) if clean_price else 0.0
    except ValueError:
        price_val = 0.0

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO price_history (product_name, site_source, price_val, price_str)
        VALUES (?, ?, ?, ?)
    """, (product_name, site_source, price_val, price_str))

    conn.commit()
    conn.close()


def get_price_history_for_product(product_name):
    """Retrieve historical price records for a product ordered by recorded_at ASC"""
    conn = get_db_connection()
    cursor = conn.cursor()

    rows = cursor.execute("""
        SELECT price_val, price_str, site_source, recorded_at
        FROM price_history
        WHERE product_name LIKE ?
        ORDER BY recorded_at ASC
    """, (f"%{product_name}%",)).fetchall()

    conn.close()
    return [dict(row) for row in rows]


def create_price_alert(product_name, target_price, current_price=0.0):
    """Create a new price drop alert"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO price_alerts (product_name, target_price, current_price)
        VALUES (?, ?, ?)
    """, (product_name, target_price, current_price))
    conn.commit()
    alert_id = cursor.lastrowid
    conn.close()
    return alert_id


def get_all_price_alerts():
    """Retrieve all active price alerts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    rows = cursor.execute("SELECT * FROM price_alerts ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


import json
import hashlib

def get_cached_search(query_text, max_age_seconds=86400):
    """Fetch cached search results if created within max_age_seconds (24h)"""
    if not query_text:
        return None
    q_hash = hashlib.md5(query_text.strip().lower().encode('utf-8')).hexdigest()
    conn = get_db_connection()
    cursor = conn.cursor()
    row = cursor.execute("""
        SELECT results_json, strftime('%s', 'now') - strftime('%s', cached_at) as age
        FROM search_cache
        WHERE query_hash = ?
    """, (q_hash,)).fetchone()
    conn.close()

    if row and row['age'] is not None and row['age'] <= max_age_seconds:
        try:
            return json.loads(row['results_json'])
        except Exception:
            return None
    return None


def save_cached_search(query_text, products):
    """Store search results in SQLite search_cache table"""
    if not query_text or not products:
        return
    q_hash = hashlib.md5(query_text.strip().lower().encode('utf-8')).hexdigest()
    results_json = json.dumps(products)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO search_cache (query_hash, results_json, cached_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(query_hash) DO UPDATE SET
            results_json = excluded.results_json,
            cached_at = CURRENT_TIMESTAMP
    """, (q_hash, results_json))
    conn.commit()
    conn.close()



