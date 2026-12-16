"""Streamlit demo storefront; no real payments or customer data."""
import streamlit as st
from store import Store

st.set_page_config(page_title="Shop smarter | E-commerce", page_icon="🛒", layout="wide")
store = Store()
if "cart" not in st.session_state:
    st.session_state.cart = {}
cart = st.session_state.cart


def money(cents):
    return f"${cents / 100:,.2f}"


def add(product):
    pid = product["id"]
    quantity = cart.get(pid, 0) + 1
    if product["stock"] is None or quantity <= product["stock"]:
        cart[pid] = quantity
        st.rerun()
    else:
        st.warning("No more units available.")


st.title("🛒 Enhanced E-commerce Shopping Application")
st.caption("Python • SQLite • Interactive shopping and sales analytics")
if "receipt" in st.session_state:
    st.success(f"Demo order #{st.session_state.pop('receipt')} placed successfully.")
page = st.sidebar.radio("Explore", ["Shop", "Shopping cart", "Order history", "Sales dashboard"])
st.sidebar.metric("Items in cart", sum(cart.values()))
st.sidebar.caption("Local demonstration store · no real payments")
products = store.catalog()
by_id = {p["id"]: p for p in products}

if page == "Shop":
    search = st.text_input("Search products")
    a, b, c = st.columns(3)
    category = a.selectbox("Category", ["All"] + sorted({p["category"] for p in products}))
    kind = b.selectbox("Product type", ["All", "Physical", "Digital"])
    sort = c.selectbox("Sort", ["Name", "Price: low to high", "Price: high to low"])
    shown = [p for p in products if search.casefold() in p["name"].casefold()
             and (category == "All" or category == p["category"])
             and (kind == "All" or kind == p["kind"])]
    shown.sort(key=lambda p: p["name"] if sort == "Name" else p["price"],
               reverse=sort == "Price: high to low")
    st.caption(f"{len(shown)} products")
    if not shown:
        st.info("No products match your filters. Try another search or category.")
    for i in range(0, len(shown), 3):
        for col, product in zip(st.columns(3), shown[i:i+3]):
            with col:
                with st.container(border=True):
                    st.subheader(product["name"])
                    st.caption(f"{product['category']} · {product['kind']}")
                    st.write(money(product["price"]))
                    st.caption("Digital download" if product["stock"] is None
                               else f"{product['stock']} in stock")
                    if st.button("Add to cart", key=f"add_{product['id']}",
                                 disabled=product["stock"] == 0):
                        add(product)
    st.divider()
    st.subheader("Recommended for you")
    st.caption("Based on cart categories and historical sales popularity, not machine learning.")
    for col, product in zip(st.columns(3), store.recommendations(cart)):
        with col:
            st.write(f"**{product['name']}** — {money(product['price'])}")
            if st.button("Add recommended item", key=f"rec_{product['id']}"):
                add(product)

elif page == "Shopping cart":
    st.header("Your cart")
    if not cart:
        st.info("Add products from the Shop page.")
    for pid, qty in list(cart.items()):
        product = by_id[pid]
        a, b, c = st.columns([3, 2, 1])
        a.write(f"**{product['name']}** · {money(product['price'])} each")
        new_qty = b.number_input("Quantity", min_value=1, value=qty, step=1,
                                 key=f"quantity_{pid}", label_visibility="collapsed")
        if new_qty != qty:
            cart[pid] = new_qty
            st.rerun()
        if c.button("Remove", key=f"remove_{pid}"):
            del cart[pid]
            st.session_state.pop(f"quantity_{pid}", None)
            st.rerun()
    if cart:
        coupon = st.text_input("Coupon code (try SAVE10 or SAVE20)")
        try:
            quote = store.quote(cart, coupon)
            for key in ("subtotal", "discount", "shipping", "total"):
                st.write(f"**{key.title()}:** {money(quote[key])}")
            st.caption("Free shipping on physical orders of $75 or more after discounts. No tax or real payment is modeled.")
            if st.button("Place demo order", type="primary"):
                try:
                    st.session_state.receipt = store.checkout(cart, coupon)
                    for pid in cart:
                        st.session_state.pop(f"quantity_{pid}", None)
                    cart.clear()
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        except ValueError as exc:
            st.warning(str(exc))

elif page == "Order history":
    st.header("Demo order history")
    orders = store.orders()
    if not orders:
        st.info("No orders yet.")
    for order in orders:
        with st.expander(f"Order #{order['id']} · {order['created_at']} UTC · {money(order['total'])}"):
            for item in store.order_items(order["id"]):
                st.write(f"{item['name']} × {item['quantity']} — {money(item['price'] * item['quantity'])}")
            st.write(f"Discount: {money(order['discount'])} · Shipping: {money(order['shipping'])}")

else:
    st.header("Sales and inventory dashboard")
    data = store.analytics()
    a, b, c, d = st.columns(4)
    a.metric("Demo order revenue", money(data["revenue"]))
    b.metric("Orders", data["orders"])
    c.metric("Units sold", data["units"])
    d.metric("Average order value", money(data["revenue"] / data["orders"]) if data["orders"] else "$0.00")
    st.caption("Order revenue includes shipping and excludes discounts. All figures are simulated.")
    if data["orders"]:
        st.subheader("Revenue by day (USD)")
        st.line_chart([{"Day": row["day"], "Revenue": row["revenue"] / 100}
                       for row in data["daily"]], x="Day", y="Revenue")
        st.subheader("Gross product sales by category (USD, before discounts)")
        st.bar_chart([{"Category": row["category"], "Sales": row["gross_sales"] / 100}
                      for row in data["categories"]], x="Category", y="Sales")
        st.subheader("Top products by units sold")
        st.bar_chart(data["top_products"], x="name", y="units")
    else:
        st.info("Place demo orders to populate the sales charts.")
    st.subheader("Inventory")
    st.dataframe([{"Product": p["name"], "Type": p["kind"],
                   "Stock": "Unlimited" if p["stock"] is None else str(p["stock"]),
                   "Status": ("Out of stock" if p["stock"] == 0 else
                              "Low stock" if p["stock"] is not None and p["stock"] <= 5 else "Available")}
                  for p in products], hide_index=True, use_container_width=True)
