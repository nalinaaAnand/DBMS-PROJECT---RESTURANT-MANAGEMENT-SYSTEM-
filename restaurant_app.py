# ==============================
# RESTAURANT MANAGEMENT SYSTEM
# Streamlit + MySQL + PDF Bill
# ==============================

# INSTALL:
# pip install streamlit pandas mysql-connector-python reportlab

import streamlit as st
import mysql.connector
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

# ==============================
# DATABASE CONNECTION
# ==============================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Thulasi2005*",   # <-- add your password
    database="restaurant_db"
)
cursor = conn.cursor()

# ==============================
# UI
# ==============================
st.set_page_config(page_title="Restaurant System", layout="wide")
st.title("🍽️ Restaurant Management System")

menu = st.sidebar.radio("Navigation", [
    "Customer", "Menu", "Order", "Billing",
    "Staff", "Tables", "Reservation"
])

# ==============================
# CUSTOMER MODULE
# ==============================
if menu == "Customer":
    st.header("Customer Module")

    cid = st.number_input("Customer ID", step=1)
    name = st.text_input("Name")
    phone = st.text_input("Phone")
    email = st.text_input("Email")

    if st.button("Add Customer"):
        if len(phone) != 10:
            st.error("Phone must be 10 digits")
        else:
            cursor.execute(
                "INSERT INTO customers (name, phone, email) VALUES (%s,%s,%s)",
                (name, phone, email)
            )
            conn.commit()
            st.success("Customer Added")

    if st.button("Update Customer"):
        cursor.execute(
            "UPDATE customers SET name=%s, phone=%s, email=%s WHERE customer_id=%s",
            (name, phone, email, cid)
        )
        conn.commit()
        st.success("Updated")

    if st.button("Delete Customer"):
        cursor.execute("DELETE FROM customers WHERE customer_id=%s", (cid,))
        conn.commit()
        st.success("Deleted")

    if st.button("View Customers"):
        df = pd.read_sql("SELECT * FROM customers", conn)
        st.dataframe(df)

# ==============================
# MENU MODULE
# ==============================
if menu == "Menu":
    st.header("Menu Module")

    mid = st.number_input("Item ID", step=1)
    name = st.text_input("Item Name")
    category = st.selectbox("Category", ["Veg", "Non-Veg", "Beverage"])
    price = st.number_input("Price")

    if st.button("Add Item"):
        cursor.execute(
            "INSERT INTO menu (name, category, price) VALUES (%s,%s,%s)",
            (name, category, price)
        )
        conn.commit()
        st.success("Item Added")

    if st.button("Update Item"):
        cursor.execute(
            "UPDATE menu SET name=%s, category=%s, price=%s WHERE item_id=%s",
            (name, category, price, mid)
        )
        conn.commit()
        st.success("Updated")

    if st.button("Delete Item"):
        cursor.execute("DELETE FROM menu WHERE item_id=%s", (mid,))
        conn.commit()
        st.success("Deleted")

    if st.button("View Menu"):
        df = pd.read_sql("SELECT * FROM menu", conn)
        st.dataframe(df)

# ==============================
# ORDER MODULE
# ==============================
if menu == "Order":
    st.header("Order Module")

    customer_id = st.number_input("Customer ID")
    table_id = st.number_input("Table ID")

    cursor.execute("SELECT * FROM menu")
    items = cursor.fetchall()

    item_dict = {f"{i[1]} (₹{i[3]})": (i[0], i[3]) for i in items}
    selected_items = st.multiselect("Select Items", list(item_dict.keys()))

    quantities = {}
    for item in selected_items:
        quantities[item] = st.number_input(f"Qty for {item}", min_value=1)

    if st.button("Create Order"):
        now = datetime.now()
        cursor.execute(
            "INSERT INTO orders (customer_id, table_id, order_time) VALUES (%s,%s,%s)",
            (customer_id, table_id, now)
        )
        conn.commit()
        order_id = cursor.lastrowid

        for item in selected_items:
            item_id, price = item_dict[item]
            qty = quantities[item]

            cursor.execute(
                "INSERT INTO order_items (order_id,item_id,quantity,price) VALUES (%s,%s,%s,%s)",
                (order_id, item_id, qty, price)
            )

        conn.commit()
        st.success(f"Order Created: {order_id}")

# ==============================
# BILLING MODULE
# ==============================
if menu == "Billing":
    st.header("Billing Module")

    order_id = st.number_input("Order ID")
    gst_rate = st.number_input("GST %", value=5)
    payment_method = st.selectbox("Payment", ["Cash", "UPI", "Card"])

    if st.button("Generate Bill"):
        cursor.execute(
            "SELECT SUM(price*quantity) FROM order_items WHERE order_id=%s",
            (order_id,)
        )
        total = cursor.fetchone()[0] or 0

        gst = total * gst_rate / 100
        grand = total + gst

        cursor.execute(
            "INSERT INTO billing (order_id,total,gst,grand_total) VALUES (%s,%s,%s,%s)",
            (order_id, total, gst, grand)
        )
        conn.commit()

        bill_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO payments (bill_id,method,status) VALUES (%s,%s,%s)",
            (bill_id, payment_method, "Paid")
        )
        conn.commit()

        st.success("Bill Generated")
        st.write("Total:", total)
        st.write("GST:", gst)
        st.write("Grand Total:", grand)

        # PDF GENERATION
        file = f"bill_{order_id}.pdf"
        c = canvas.Canvas(file, pagesize=letter)

        c.drawString(100, 750, f"Restaurant Bill")
        c.drawString(100, 730, f"Order ID: {order_id}")
        c.drawString(100, 710, f"Total: {total}")
        c.drawString(100, 690, f"GST: {gst}")
        c.drawString(100, 670, f"Grand Total: {grand}")

        c.save()

        with open(file, "rb") as f:
            st.download_button("Download Bill", f, file_name=file)

# ==============================
# STAFF MODULE
# ==============================
if menu == "Staff":
    st.header("Staff Module")

    sid = st.number_input("Staff ID")
    name = st.text_input("Name")
    role = st.selectbox("Role", ["Chef", "Waiter", "Manager"])
    phone = st.text_input("Phone")

    if st.button("Add Staff"):
        cursor.execute(
            "INSERT INTO staff (name,role,phone) VALUES (%s,%s,%s)",
            (name, role, phone)
        )
        conn.commit()
        st.success("Added")

    if st.button("Update Staff"):
        cursor.execute(
            "UPDATE staff SET name=%s,role=%s,phone=%s WHERE staff_id=%s",
            (name, role, phone, sid)
        )
        conn.commit()
        st.success("Updated")

    if st.button("Delete Staff"):
        cursor.execute("DELETE FROM staff WHERE staff_id=%s", (sid,))
        conn.commit()
        st.success("Deleted")

    if st.button("View Staff"):
        df = pd.read_sql("SELECT * FROM staff", conn)
        st.dataframe(df)

# ==============================
# TABLE MODULE
# ==============================
if menu == "Tables":
    st.header("Table Management")

    tid = st.number_input("Table ID")
    capacity = st.number_input("Capacity")
    status = st.selectbox("Status", ["Available", "Occupied"])

    if st.button("Add Table"):
        cursor.execute(
            "INSERT INTO tables (capacity,status) VALUES (%s,%s)",
            (capacity, status)
        )
        conn.commit()
        st.success("Added")

    if st.button("Update Table"):
        cursor.execute(
            "UPDATE tables SET capacity=%s,status=%s WHERE table_id=%s",
            (capacity, status, tid)
        )
        conn.commit()
        st.success("Updated")

    if st.button("View Tables"):
        df = pd.read_sql("SELECT * FROM tables", conn)
        st.dataframe(df)

# ==============================
# RESERVATION MODULE
# ==============================
if menu == "Reservation":
    st.header("Reservation Module")

    customer_id = st.number_input("Customer ID")
    table_id = st.number_input("Table ID")
    date = st.date_input("Date")

    if st.button("Book Table"):
        cursor.execute(
            "SELECT status FROM tables WHERE table_id=%s",
            (table_id,)
        )
        status = cursor.fetchone()

        if status and status[0] == "Available":
            cursor.execute(
                "INSERT INTO reservations (customer_id,table_id,date) VALUES (%s,%s,%s)",
                (customer_id, table_id, date)
            )
            conn.commit()
            st.success("Table Reserved")
        else:
            st.error("Table not available")

# ==============================
# END
# ==============================