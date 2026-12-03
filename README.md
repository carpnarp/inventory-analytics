# Inventory Analytics (SQL + Python)

Turns retail inventory and sales data into operational decisions — **reorder alerts, stockout risk, ABC revenue analysis, and demand trends** — using SQL over a SQLite database I generate. Built to pair hands-on SQL/Python with three years of real inventory-management experience.

**Stack:** Python (standard library only — no dependencies), SQLite, SQL.
**Data:** synthetic and reproducible (seeded). ~42 SKUs across 6 categories, ~6,500 sales rows over 180 days with mild seasonality and weekend lift. Clearly synthetic — no real company data.

## Run
```bash
python make_data.py     # builds inventory.db (synthetic products + 180 days of sales)
python analyze.py       # runs the SQL analytics and prints the report
```

## What the SQL answers
| Report | Question it answers |
|---|---|
| **Reorder now** | Which SKUs are at or below their reorder point, and how many units short? |
| **Days of cover** | Which SKUs will stock out soonest, based on the last 30 days of demand? |
| **ABC analysis** | How is revenue concentrated across SKUs (the 80/20)? |
| **Top sellers** | What moved most in the last 30 days? |

## Sample output (from a seeded run)
- Flags SKUs under reorder point (e.g. a Modern Parka at **0 on hand** against a reorder point of 51).
- Lowest days-of-cover surfaces the Parka at **0.0 days** (already stocked out) and several items under 2 days.
- ABC analysis shows the top SKU at **~10.6%** of revenue and outerwear dominating the A-items.

## Method
- **Reorder point** = average daily demand × lead time + safety stock.
- **Days of cover** = on-hand ÷ average daily units (trailing 30 days).
- **ABC** = each SKU's revenue as a share of the total, ranked.

## Why this project
Three years as an inventory manager — stock monitoring, reorder decisions, demand forecasting, shipment QC — translated into the SQL and Python an operations/data-analyst role runs on.
