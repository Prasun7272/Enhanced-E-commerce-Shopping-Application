"""SQLite-backed demo store. Monetary values are integer cents."""
from contextlib import contextmanager
from pathlib import Path
import sqlite3

DEFAULT_DB = Path(__file__).with_name("shop.db")
PRODUCTS = [
    (1, "Wireless Headphones", "Electronics", "Physical", 7999, 15),
    (2, "Mechanical Keyboard", "Electronics", "Physical", 8999, 12),
    (3, "USB-C Hub", "Electronics", "Physical", 3499, 25),
    (4, "Python Programming eBook", "Learning", "Digital", 1999, None),
    (5, "Data Science Course", "Learning", "Digital", 4999, None),
    (6, "SQL Practice Guide", "Learning", "Digital", 1299, None),
    (7, "Travel Backpack", "Lifestyle", "Physical", 5999, 10),
    (8, "Insulated Water Bottle", "Lifestyle", "Physical", 2499, 20),
    (9, "Desk Organizer", "Lifestyle", "Physical", 1899, 18),
]
COUPONS = {"SAVE10": 10, "SAVE20": 20}


class Store:
    def __init__(self, path=DEFAULT_DB):
        self.path = path
        with self.connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                    category TEXT NOT NULL, kind TEXT NOT NULL,
                    price INTEGER NOT NULL CHECK(price >= 0),
                    stock INTEGER CHECK(stock >= 0)
                );
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    subtotal INTEGER NOT NULL, discount INTEGER NOT NULL,
                    shipping INTEGER NOT NULL, total INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS order_items (
                    order_id INTEGER REFERENCES orders(id), product_id INTEGER REFERENCES products(id),
                    name TEXT NOT NULL, category TEXT NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    price INTEGER NOT NULL, PRIMARY KEY(order_id, product_id)
                );
            """)
            db.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?,?,?)", PRODUCTS)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys = ON")
            with db:
                yield db
        finally:
            db.close()

    def catalog(self):
        with self.connection() as db:
            return [dict(row) for row in db.execute("SELECT * FROM products ORDER BY id")]

    @staticmethod
    def _quote(db, cart, coupon):
        if not cart:
            raise ValueError("Your cart is empty.")
        coupon = coupon.strip().upper()
        if coupon and coupon not in COUPONS:
            raise ValueError("Invalid coupon code.")
        items = []
        for pid, quantity in cart.items():
            if type(pid) is not int or type(quantity) is not int or quantity <= 0:
                raise ValueError("Invalid product or quantity.")
            product = db.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
            if product is None:
                raise ValueError("Product not found.")
            if product["stock"] is not None and quantity > product["stock"]:
                raise ValueError(f"Not enough stock for {product['name']}.")
            items.append(dict(product) | {"quantity": quantity})
        subtotal = sum(item["price"] * item["quantity"] for item in items)
        discount = (subtotal * COUPONS.get(coupon, 0) + 50) // 100
        shipping = 599 if any(item["kind"] == "Physical" for item in items) and subtotal - discount < 7500 else 0
        return {"items": items, "subtotal": subtotal, "discount": discount,
                "shipping": shipping, "total": subtotal - discount + shipping}

    def quote(self, cart, coupon=""):
        with self.connection() as db:
            return self._quote(db, cart, coupon)

    def checkout(self, cart, coupon=""):
        # Reserve the write transaction before checking stock to prevent overselling.
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            quote = self._quote(db, cart, coupon)
            order_id = db.execute(
                "INSERT INTO orders (subtotal,discount,shipping,total) VALUES (?,?,?,?)",
                tuple(quote[key] for key in ("subtotal", "discount", "shipping", "total"))
            ).lastrowid
            for item in quote["items"]:
                db.execute("INSERT INTO order_items VALUES (?,?,?,?,?,?)",
                           (order_id, item["id"], item["name"], item["category"],
                            item["quantity"], item["price"]))
                if item["stock"] is not None:
                    db.execute("UPDATE products SET stock=stock-? WHERE id=?",
                               (item["quantity"], item["id"]))
            return order_id

    def orders(self):
        with self.connection() as db:
            return [dict(row) for row in db.execute("SELECT * FROM orders ORDER BY id DESC")]

    def order_items(self, order_id):
        with self.connection() as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM order_items WHERE order_id=? ORDER BY product_id", (order_id,))]

    def recommendations(self, cart, limit=3):
        """Content-based category affinity, with sales popularity as a tie-breaker."""
        products = self.catalog()
        affinity = {}
        for product in products:
            if product["id"] in cart:
                category = product["category"]
                affinity[category] = affinity.get(category, 0) + cart[product["id"]]
        with self.connection() as db:
            popularity = dict(db.execute(
                "SELECT product_id, SUM(quantity) FROM order_items GROUP BY product_id"))
        available = [p for p in products if p["id"] not in cart and p["stock"] != 0]
        return sorted(available, key=lambda p: (
            -affinity.get(p["category"], 0), -popularity.get(p["id"], 0), p["id"]
        ))[:limit]

    def analytics(self):
        with self.connection() as db:
            summary = dict(db.execute("""
                SELECT COUNT(*) AS orders, COALESCE(SUM(total),0) AS revenue,
                       COALESCE(SUM(discount),0) AS discounts FROM orders
            """).fetchone())
            summary["units"] = db.execute(
                "SELECT COALESCE(SUM(quantity),0) FROM order_items").fetchone()[0]
            summary["categories"] = [dict(row) for row in db.execute("""
                SELECT category, SUM(quantity) AS units,
                       SUM(quantity*price) AS gross_sales
                FROM order_items GROUP BY category ORDER BY gross_sales DESC
            """)]
            summary["daily"] = [dict(row) for row in db.execute("""
                SELECT date(created_at) AS day, SUM(total) AS revenue
                FROM orders GROUP BY date(created_at) ORDER BY day
            """)]
            summary["top_products"] = [dict(row) for row in db.execute("""
                SELECT name, SUM(quantity) AS units FROM order_items
                GROUP BY product_id,name ORDER BY units DESC,name LIMIT 5
            """)]
            return summary
