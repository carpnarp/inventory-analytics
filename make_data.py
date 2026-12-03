#!/usr/bin/env python3
"""Generate synthetic retail inventory + sales data into a SQLite database.

Deterministic (seeded) so results are reproducible. Standard library only.
Data is SYNTHETIC — no real company data.
"""
import sqlite3, random, math, datetime, os

SEED = 42
DAYS = 180
random.seed(SEED)
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "inventory.db")

CATEGORIES = {
    "Tops": (12, 35), "Bottoms": (18, 55), "Dresses": (25, 80),
    "Outerwear": (40, 120), "Accessories": (5, 25), "Footwear": (30, 90),
}
ADJS = ["Classic", "Modern", "Vintage", "Slim", "Relaxed", "Premium", "Everyday", "Signature"]
NOUNS = {
    "Tops": ["Tee", "Blouse", "Henley", "Polo"],
    "Bottoms": ["Jeans", "Chinos", "Shorts", "Skirt"],
    "Dresses": ["Midi Dress", "Maxi Dress", "Shift Dress"],
    "Outerwear": ["Jacket", "Coat", "Parka"],
    "Accessories": ["Belt", "Scarf", "Cap", "Tote"],
    "Footwear": ["Sneaker", "Boot", "Loafer"],
}


def build():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.executescript("""
    CREATE TABLE products(
      sku TEXT PRIMARY KEY, name TEXT, category TEXT,
      unit_cost REAL, price REAL, lead_time_days INT,
      reorder_point INT, safety_stock INT, on_hand INT);
    CREATE TABLE sales(
      sale_date TEXT, sku TEXT, units INT, revenue REAL);
    """)

    products = []
    i = 1
    for cat, (lo, hi) in CATEGORIES.items():
        for _ in range(7):  # 7 SKUs x 6 categories = 42
            sku = f"{cat[:2].upper()}-{i:03d}"
            i += 1
            cost = round(random.uniform(lo, hi), 2)
            price = round(cost * random.uniform(1.8, 2.6), 2)
            lead = random.choice([5, 7, 10, 14])
            base_daily = random.uniform(0.5, 8.0)            # avg units/day
            safety = max(2, int(base_daily * lead * 0.5))
            rop = int(base_daily * lead + safety)            # reorder point
            on_hand = random.randint(0, int(rop * 1.8))
            name = f"{random.choice(ADJS)} {random.choice(NOUNS[cat])}"
            products.append((sku, name, cat, cost, price, lead, rop, safety, on_hand, base_daily))

    cur.executemany(
        "INSERT INTO products VALUES(?,?,?,?,?,?,?,?,?)",
        [p[:9] for p in products],
    )

    start = datetime.date.today() - datetime.timedelta(days=DAYS)
    rows = []
    for d in range(DAYS):
        day = start + datetime.timedelta(days=d)
        season = 1 + 0.3 * math.sin(2 * math.pi * d / 90)    # mild seasonality
        weekend = 1.25 if day.weekday() >= 5 else 1.0
        for p in products:
            base = p[9]
            lam = base * season * weekend
            units = max(0, int(random.gauss(lam, lam * 0.5)))
            if units > 0:
                rows.append((day.isoformat(), p[0], units, round(units * p[4], 2)))
    cur.executemany("INSERT INTO sales VALUES(?,?,?,?)", rows)

    con.commit()
    np = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    ns = cur.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    con.close()
    print(f"Built {DB}: {np} products, {ns} sales rows over {DAYS} days.")


if __name__ == "__main__":
    build()
