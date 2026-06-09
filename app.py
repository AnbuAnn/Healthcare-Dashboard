import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import date

# ---------------- PAGE CONFIG ----------------

st.set_page_config(page_title="Business Dashboard", layout="wide")

# ---------------- DATABASE ----------------

conn = sqlite3.connect("business.db", check_same_thread=False)
cur = conn.cursor()

# ---------------- CREATE TABLES ----------------

cur.execute("""
CREATE TABLE IF NOT EXISTS products(
    Claim_ID  PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    cost_price REAL,
    selling_price REAL,
    stock INTEGER,
    category TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS sales(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    quantity INTEGER,
    total REAL,
    date TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS expenses(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    amount REAL,
    category TEXT,
    date TEXT
)
""")

conn.commit()

# ---------------- INSERT DEMO PRODUCTS ----------------

cur.execute("SELECT COUNT(*) FROM products")
count = cur.fetchone()[0]

if count == 0:

    demo = [
        ("Laptop", 50000, 60000, 20, "Electronics"),
        ("Mouse", 300, 500, 50, "Accessories"),
        ("Keyboard", 700, 1200, 15, "Accessories"),
        ("Monitor", 7000, 9000, 10, "Electronics")
    ]

    cur.executemany("""
    INSERT INTO products(product,cost_price,selling_price,stock,category)
    VALUES(?,?,?,?,?)
    """, demo)

    conn.commit()

# ---------------- SIDEBAR ----------------

menu = st.sidebar.selectbox(
    "Select Menu",
    [
        "Dashboard",
        "Inventory",
        "Sales",
        "Expenses",
        "Upload Excel",
        "Forecast"
    ]
)

# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.title("📊 Business Dashboard")

    products = pd.read_sql("SELECT * FROM products", conn)
    sales = pd.read_sql("SELECT * FROM sales", conn)
    expenses = pd.read_sql("SELECT * FROM expenses", conn)

    inventory = (products["cost_price"] * products["stock"]).sum()

    revenue = (products["selling_price"] * products["stock"]).sum()

    profit = revenue - inventory

    total_expense = expenses["amount"].sum() if not expenses.empty else 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Inventory", f"₹ {inventory}")
    col2.metric("Revenue", f"₹ {revenue}")
    col3.metric("Profit", f"₹ {profit}")
    col4.metric("Expenses", f"₹ {total_expense}")

# ---------------- INVENTORY ----------------

elif menu == "Inventory":

    st.title("📦 Inventory")

    df = pd.read_sql("SELECT * FROM products", conn)

    st.dataframe(df)

# ---------------- SALES ----------------

elif menu == "Sales":

    st.title("💰 Sales Entry")

    products = pd.read_sql("SELECT * FROM products", conn)

    product = st.selectbox("Select Product", products["product"])

    quantity = st.number_input("Quantity", 1)

    if st.button("Add Sale"):

        row = products[products["product"] == product].iloc[0]

        total = row["selling_price"] * quantity

        new_stock = row["stock"] - quantity

        cur.execute("""
        UPDATE products
        SET stock=?
        WHERE product=?
        """, (new_stock, product))

        cur.execute("""
        INSERT INTO sales(product,quantity,total,date)
        VALUES(?,?,?,?)
        """, (product, quantity, total, str(date.today())))

        conn.commit()

        st.success("Sale Added Successfully")

    sales_df = pd.read_sql("SELECT * FROM sales", conn)

    st.dataframe(sales_df)

# ---------------- EXPENSES ----------------

elif menu == "Expenses":

    st.title("💸 Expenses")

    title = st.text_input("Expense Title")

    amount = st.number_input("Amount")

    category = st.selectbox(
        "Category",
        ["Transport", "Office", "Salary", "Electricity"]
    )

    if st.button("Add Expense"):

        cur.execute("""
        INSERT INTO expenses(title,amount,category,date)
        VALUES(?,?,?,?)
        """, (title, amount, category, str(date.today())))

        conn.commit()

        st.success("Expense Added")

    exp_df = pd.read_sql("SELECT * FROM expenses", conn)

    st.dataframe(exp_df)

# ---------------- EXCEL UPLOAD ----------------

elif menu == "Upload Excel":

    st.title("📁 Upload Excel / CSV")

    file = st.file_uploader(
        "Upload File",
        type=["csv", "xlsx"]
    )

    if file is not None:

        if file.name.endswith(".csv"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        st.subheader("Original Data")
        st.dataframe(df)

        # Fill Null
        if st.button("Fill Null Values"):
            df = df.fillna(0)
            st.success("Null Values Filled")

        # Remove Duplicate
        if st.button("Remove Duplicates"):
            df = df.drop_duplicates()
            st.success("Duplicates Removed")

        st.subheader("Cleaned Data")
        st.dataframe(df)

        # Charts
        st.subheader("Charts")

        numeric_cols = df.select_dtypes(include=np.number).columns

        if len(numeric_cols) > 0:

            x = st.selectbox("X Axis", numeric_cols)
            y = st.selectbox("Y Axis", numeric_cols)

            chart = st.selectbox(
                "Chart Type",
                ["Line", "Bar", "Pie"]
            )

            fig, ax = plt.subplots()

            if chart == "Line":
                ax.plot(df[x], df[y])

            elif chart == "Bar":
                ax.bar(df[x], df[y])

            elif chart == "Pie":
                pie = df[y].value_counts()
                ax.pie(pie, labels=pie.index, autopct="%1.1f%%")

            st.pyplot(fig)

# ---------------- FORECAST ----------------

elif menu == "Forecast":

    st.title("📈 Sales Forecast")

    sales = pd.read_sql("SELECT * FROM sales", conn)

    if len(sales) < 2:

        st.warning("Not Enough Sales Data")

    else:

        y = sales["total"].values

        x = np.arange(len(y))

        slope, intercept = np.polyfit(x, y, 1)

        future_x = np.arange(len(y), len(y) + 7)

        predictions = slope * future_x + intercept

        fig, ax = plt.subplots()

        ax.plot(x, y, marker="o", label="Current Sales")

        ax.plot(
            future_x,
            predictions,
            marker="o",
            linestyle="dashed",
            label="Forecast"
        )

        ax.legend()

        st.pyplot(fig)

        forecast_df = pd.DataFrame({
            "Day": future_x,
            "Predicted Sales": predictions
        })

        st.dataframe(forecast_df)

