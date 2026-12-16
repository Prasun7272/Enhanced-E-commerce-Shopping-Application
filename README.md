# Enhanced E-commerce Shopping Application

[![Python tests](https://github.com/Prasun7272/Enhanced-E-commerce-Shopping-Application/actions/workflows/python-tests.yml/badge.svg)](https://github.com/Prasun7272/Enhanced-E-commerce-Shopping-Application/actions/workflows/python-tests.yml)

An interactive e-commerce simulation built with **Python, Streamlit, and SQLite**. The application combines a searchable product catalog, shopping cart, transactional checkout, product recommendations, and a sales analytics dashboard.

Designed as an end-to-end software and data analytics portfolio project, it demonstrates how a user-facing application can integrate business logic, relational databases, and analytical reporting.

## Features

| Feature | Description |
| --- | --- |
| Product catalog | Browse nine physical and digital products; search, filter by category and type, and sort by price or name. |
| Shopping cart | Add and remove products, update quantities, and preview checkout totals. |
| Pricing engine | Apply SAVE10 or SAVE20 coupons and calculate discounts and shipping using integer cents. |
| Checkout and inventory | Save simulated orders, validate stock, and decrement physical inventory in an atomic SQLite transaction. |
| Order history | Review persisted orders and itemized receipts. |
| Product recommendations | Rank available products by cart-category affinity and historical purchase popularity. |
| Sales analytics | Explore order revenue, average order value, units sold, category sales, popular products, and inventory status. |

## Technology stack

- **Python** — application and business logic
- **Streamlit** — interactive storefront and analytics dashboard
- **SQLite / SQL** — relational storage, transactional updates, aggregation and reporting
- **unittest** — automated tests using isolated temporary databases
- **GitHub Actions** — continuous integration

## Getting started

Requires Python 3.10 or newer and Git.

```bash
git clone https://github.com/Prasun7272/Enhanced-E-commerce-Shopping-Application.git
cd Enhanced-E-commerce-Shopping-Application
python -m venv .venv
```

On Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501). The database and sample catalog are initialized automatically. No external API key or database server is required.

## Try the application

1. Open **Shop** and add two USB-C hubs and one Python Programming eBook.
2. Open **Shopping cart**, apply `SAVE10`, and review the itemized totals.
3. Place a simulated order, then open **Order history** to inspect the receipt.
4. Open **Sales dashboard** to see revenue, units sold, category sales, and product rankings.
5. Return to the catalog and verify that physical inventory has decreased while digital inventory remains unlimited.

## System architecture

```mermaid
flowchart TD
    UI[Streamlit interface] --> Cart[Session-specific shopping cart]
    UI --> Store[Store service]
    Cart --> Store
    Store --> Pricing[Pricing and stock validation]
    Store --> Rec[Recommendation ranking]
    Store --> Analytics[SQL analytics]
    Pricing --> DB[(SQLite database)]
    Rec --> DB
    Analytics --> DB
```

The storefront maintains cart state separately from persistent inventory and orders. The service layer handles pricing, inventory checks, order creation, and reporting.

### Database design

| Table | Purpose |
| --- | --- |
| `products` | Product metadata, integer-cent pricing and available stock; digital stock is unlimited. |
| `orders` | Order timestamps, subtotals, discounts, shipping and totals. |
| `order_items` | Purchased product references, names, categories, quantities and prices at checkout. |

The order-to-item relationship is one-to-many. Foreign keys connect order items to their corresponding orders and products. Parameterized SQL queries are used for user-controlled values.

### Business logic and analytics

- **Pricing:** Monetary amounts are stored as integer cents to avoid floating-point rounding errors. Physical orders below $75 after discounts incur $5.99 shipping; digital-only orders ship free.
- **Transactions:** Checkout uses `BEGIN IMMEDIATE` to reserve the write transaction before validating inventory, reducing the risk of overselling. Order creation, line items, and stock updates commit together or roll back on failure.
- **Recommendations:** A deterministic heuristic ranks products using category affinity and historical units sold. It is not a trained machine learning model.
- **Reporting:** SQL aggregation calculates order revenue (after discounts, including shipping), average order value, units sold, daily revenue, and gross category sales before discounts.

## Repository structure

```text
.
├── app.py                       # Streamlit interface
├── store.py                     # Database and business logic
├── requirements.txt             # Python dependencies
├── tests/
│   └── test_store.py            # Automated tests
└── .github/workflows/
    └── python-tests.yml         # Continuous integration
```

The generated `shop.db` database and local virtual environment are excluded from Git.

## Testing

From the repository directory, run:

```bash
python -m unittest discover -s tests -v
```

The tests cover discounts, shipping thresholds, invalid carts, persistence, stock validation, concurrent checkouts, recommendation ranking, and reconciliation of analytics totals. GitHub Actions runs the suite on pushes and pull requests.

## Project scope

This is a local educational simulation, not a production e-commerce platform. It does not process real payments, taxes, authentication, personal customer data, or digital file fulfillment. Inventory and order history are shared by sessions using the same local database. To reset the demo, stop Streamlit and delete the generated `shop.db` file.

## Author

Prasun Gajurel — [GitHub profile](https://github.com/Prasun7272)
