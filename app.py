
import streamlit as st
import sqlite3
from datetime import datetime
import pandas as pd

conn = sqlite3.connect("business.db", check_same_thread=False)
c = conn.cursor()

c.execute("""CREATE TABLE IF NOT EXISTS inventory(
id INTEGER PRIMARY KEY AUTOINCREMENT,
item_number TEXT,
item_name TEXT,
buy_price REAL,
quantity INTEGER
)""")

c.execute("""CREATE TABLE IF NOT EXISTS sales(
id INTEGER PRIMARY KEY AUTOINCREMENT,
date TEXT,
item_number TEXT,
item_name TEXT,
quantity INTEGER,
sell_price REAL,
profit REAL
)""")

c.execute("""CREATE TABLE IF NOT EXISTS expenses(
id INTEGER PRIMARY KEY AUTOINCREMENT,
date TEXT,
category TEXT,
amount REAL,
notes TEXT
)""")

conn.commit()

st.set_page_config(page_title="Business Inventory System", layout="centered")

st.title("Business Inventory System")

menu = st.sidebar.selectbox(
    "Menu",
    ["Dashboard","Sell Item","Add Inventory","Lookup Inventory","Expenses","Reports"]
)

# DASHBOARD
if menu == "Dashboard":
    st.header("Dashboard")

    inventory = pd.read_sql("SELECT * FROM inventory", conn)
    sales = pd.read_sql("SELECT * FROM sales", conn)
    expenses = pd.read_sql("SELECT * FROM expenses", conn)

    total_items = inventory["quantity"].sum() if not inventory.empty else 0
    inventory_value = (inventory["buy_price"] * inventory["quantity"]).sum() if not inventory.empty else 0
    total_profit = sales["profit"].sum() if not sales.empty else 0
    total_expenses = expenses["amount"].sum() if not expenses.empty else 0
    net_profit = total_profit - total_expenses

    st.metric("Items In Stock", int(total_items))
    st.metric("Inventory Value", f"${inventory_value:,.2f}")
    st.metric("Total Profit", f"${total_profit:,.2f}")
    st.metric("Expenses", f"${total_expenses:,.2f}")
    st.metric("Net Profit", f"${net_profit:,.2f}")

# SELL ITEM
elif menu == "Sell Item":
    st.header("Sell Item")

    item_number = st.text_input("Item Number")
    quantity = st.number_input("Quantity", min_value=1, step=1)
    sell_price = st.number_input("Sell Price", min_value=0.0, step=0.01)

    if st.button("Complete Sale"):
        item = pd.read_sql(
            "SELECT * FROM inventory WHERE item_number=?",
            conn,
            params=(item_number,)
        )

        if item.empty:
            st.error("Item not found in inventory")
        else:
            buy_price = item.iloc[0]["buy_price"]
            item_name = item.iloc[0]["item_name"]
            current_qty = item.iloc[0]["quantity"]

            if quantity > current_qty:
                st.error("Not enough inventory")
            else:
                profit = (sell_price - buy_price) * quantity

                c.execute(
                    "INSERT INTO sales(date,item_number,item_name,quantity,sell_price,profit) VALUES(?,?,?,?,?,?)",
                    (datetime.now(), item_number, item_name, quantity, sell_price, profit)
                )

                c.execute(
                    "UPDATE inventory SET quantity = quantity - ? WHERE item_number=?",
                    (quantity, item_number)
                )

                conn.commit()

                st.success("Sale recorded")

# ADD INVENTORY
elif menu == "Add Inventory":
    st.header("Add Inventory")

    item_name = st.text_input("Item Name")
    item_number = st.text_input("Item Number")
    buy_price = st.number_input("Buy Price", min_value=0.0, step=0.01)
    quantity = st.number_input("Quantity", min_value=1, step=1)

    if st.button("Save Item"):
        c.execute(
            "INSERT INTO inventory(item_number,item_name,buy_price,quantity) VALUES(?,?,?,?)",
            (item_number, item_name, buy_price, quantity)
        )

        conn.commit()

        st.success("Inventory added")

# LOOKUP
elif menu == "Lookup Inventory":
    st.header("Lookup Inventory")

    search = st.text_input("Search Item Name")

    if search:
        result = pd.read_sql(
            "SELECT * FROM inventory WHERE item_name LIKE ?",
            conn,
            params=(f"%{search}%",)
        )

        st.dataframe(result)

# EXPENSES
elif menu == "Expenses":
    st.header("Add Expense")

    category = st.selectbox(
        "Category",
        ["Gas","Employee","Rent","Supplies","Other"]
    )

    amount = st.number_input("Amount", min_value=0.0, step=0.01)
    notes = st.text_input("Notes")

    if st.button("Save Expense"):
        c.execute(
            "INSERT INTO expenses(date,category,amount,notes) VALUES(?,?,?,?)",
            (datetime.now(), category, amount, notes)
        )

        conn.commit()

        st.success("Expense recorded")

# REPORTS
elif menu == "Reports":
    st.header("Business Reports")

    sales = pd.read_sql("SELECT * FROM sales", conn)
    expenses = pd.read_sql("SELECT * FROM expenses", conn)

    st.subheader("Sales")
    st.dataframe(sales)

    st.subheader("Expenses")
    st.dataframe(expenses)
