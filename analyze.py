#!/usr/bin/env python3
"""Run inventory analytics queries against inventory.db and print a report.

Standard library only. Run make_data.py first to build the database.
"""
import sqlite3, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "inventory.db")

if not os.path.exists(DB):
    sys.exit("inventory.db not found — run `python make_data.py` first.")

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()


def q(title, sql, limit=12):
    print("\n== " + title + " ==")
    rows = cur.execute(sql).fetchall()
    if not rows:
        print("  (none)")
        return
    cols = rows[0].keys()
    print("  " + " | ".join(cols))
    for r in rows[:limit]:
        print("  " + " | ".join(str(r[c]) for c in cols))


# 1. Reorder alerts — on_hand at or below reorder point
q("Reorder now (on_hand <= reorder_point)", """
 SELECT sku, name, category, on_hand, reorder_point,
        (reorder_point - on_hand) AS units_short
 FROM products
 WHERE on_hand <= reorder_point
 ORDER BY units_short DESC;
""")

# 2. Days of cover — stockout risk from recent demand
q("Lowest days-of-cover (stockout risk, last 30d demand)", """
 WITH d AS (
   SELECT sku, AVG(units) AS adu FROM sales
   WHERE sale_date >= date((SELECT MAX(sale_date) FROM sales), '-30 day')
   GROUP BY sku)
 SELECT p.sku, p.name, p.on_hand, ROUND(d.adu, 2) AS avg_daily_units,
        ROUND(p.on_hand / NULLIF(d.adu, 0), 1) AS days_of_cover
 FROM products p JOIN d ON d.sku = p.sku
 ORDER BY days_of_cover ASC;
""")

# 3. ABC analysis — revenue concentration
q("ABC analysis (share of total revenue)", """
 WITH rev AS (SELECT sku, SUM(revenue) AS r FROM sales GROUP BY sku)
 SELECT sku, ROUND(r, 2) AS revenue,
        ROUND(100.0 * r / (SELECT SUM(r) FROM rev), 1) AS pct_of_revenue
 FROM rev ORDER BY r DESC;
""")

# 4. Top sellers — units moved in the last 30 days
q("Top sellers (units, last 30 days)", """
 SELECT s.sku, p.name, SUM(s.units) AS units
 FROM sales s JOIN products p ON p.sku = s.sku
 WHERE s.sale_date >= date((SELECT MAX(sale_date) FROM sales), '-30 day')
 GROUP BY s.sku ORDER BY units DESC;
""")

con.close()
