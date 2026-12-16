# Enhanced E-commerce Shopping Application

An interactive Python e-commerce portfolio project, extending the original object-oriented shopping-cart exercise into a local demo store with a persistent SQLite backend and a Streamlit interface.

## Features

- Search, filter, and sort a nine-product catalog of physical and digital products.
- Add products to a cart, edit quantities, remove items, and preview checkout totals.
- Apply percentage coupons (SAVE10 and SAVE20); calculate demo shipping and free-shipping thresholds.
- Save order history and automatically decrement physical stock using atomic SQLite transactions.
- Discover related products using category affinity and historical purchase popularity.
- Analyze order revenue, average order value, units sold, category sales, popular products, and low-stock inventory.

## Run locally

Python 3.10+ is required. From the repository folder:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501). The SQLite database and sample catalog are created automatically.

## Try the demo

1. Add a physical product and a digital product to your cart.
2. Change the quantities and apply SAVE10.
3. Place a simulated order and inspect the saved receipt.
4. Visit the sales dashboard to see the order reflected in the metrics and charts.
5. Return to the shop and confirm that physical stock has decreased.

## Architecture

- `app.py`: Streamlit user interface and session-specific cart.
- `store.py`: catalog, pricing, stock validation, transactional checkout, recommendations, and SQL analytics.
- `tests/test_store.py`: standard-library unit tests using isolated temporary databases.
- `main.py`: unchanged original object-oriented demonstration.
- `Project Report.pdf`: original project report.

Money is stored as integer cents to avoid floating-point rounding errors. Shipping is $5.99 for physical orders below $75 after discounts; digital-only orders ship free. The recommendation system is a deterministic content-based heuristic, not a trained ML model.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover coupons, quantity totals, shipping, persistence, invalid inputs, recommendations, analytics, and concurrent stock updates.

## Demo scope

No real payments, taxes, authentication, digital file fulfillment, or personal customer data are handled. Orders and inventory are shared locally; this is not a production multi-user store. Stop the app and delete shop.db to reset demo data. The generated database is excluded from Git.
