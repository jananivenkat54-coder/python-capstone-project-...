import sqlite3
import logging
from datetime import date

import streamlit as st

# -------------------- Configuration --------------------
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="centered"
)

logging.basicConfig(
    filename="expense.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

DB_NAME = "expenses.db"


# -------------------- Database --------------------
def connect_db():
    return sqlite3.connect(DB_NAME)


def create_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL
            )
        """)


def add_expense(title, amount, category, expense_date):
    with connect_db() as conn:
        conn.execute(
            """
            INSERT INTO expenses (title, amount, category, date)
            VALUES (?, ?, ?, ?)
            """,
            (title.strip(), float(amount), category.strip(), expense_date.isoformat())
        )
    logging.info("Expense added: %s", title)


def get_expenses():
    with connect_db() as conn:
        rows = conn.execute(
            """
            SELECT id, title, amount, category, date
            FROM expenses
            ORDER BY date DESC, id DESC
            """
        ).fetchall()
    return rows


def delete_expense(expense_id):
    with connect_db() as conn:
        cursor = conn.execute(
            "DELETE FROM expenses WHERE id = ?",
            (int(expense_id),)
        )
        deleted = cursor.rowcount
    if deleted:
        logging.info("Expense deleted: ID %s", expense_id)
    return deleted


# -------------------- User Interface --------------------
create_table()

st.title("💰 Expense Tracker")
st.caption("Add, view, and manage your daily expenses.")

expenses = get_expenses()
total = sum(row[2] for row in expenses)

metric_col1, metric_col2 = st.columns(2)
metric_col1.metric("Total expenses", f"₹{total:,.2f}")
metric_col2.metric("Number of records", len(expenses))

st.divider()

st.subheader("➕ Add an expense")
with st.form("add_expense_form", clear_on_submit=True):
    title = st.text_input("Expense name", placeholder="Example: Groceries")
    amount = st.number_input("Amount (₹)", min_value=0.01, step=1.0, format="%.2f")
    category = st.text_input("Category", placeholder="Example: Food")
    expense_date = st.date_input("Date", value=date.today())
    submitted = st.form_submit_button("Add expense", type="primary")

    if submitted:
        if not title.strip():
            st.error("Please enter an expense name.")
        elif not category.strip():
            st.error("Please enter a category.")
        elif amount <= 0:
            st.error("Amount must be greater than zero.")
        else:
            add_expense(title, amount, category, expense_date)
            st.success("Expense added successfully!")
            st.rerun()

st.divider()

st.subheader("📋 Expense details")
expenses = get_expenses()

if expenses:
    display_rows = [
        {
            "ID": row[0],
            "Name": row[1],
            "Amount (₹)": f"₹{row[2]:,.2f}",
            "Category": row[3],
            "Date": row[4],
        }
        for row in expenses
    ]
    st.dataframe(display_rows, use_container_width=True, hide_index=True)

    st.subheader("🗑️ Delete an expense")
    options = {
        f"#{row[0]} — {row[1]} — ₹{row[2]:,.2f} ({row[4]})": row[0]
        for row in expenses
    }
    selected_label = st.selectbox("Choose the expense to delete", list(options.keys()))
    if st.button("Delete selected expense", type="secondary"):
        deleted = delete_expense(options[selected_label])
        if deleted:
            st.success("Expense deleted successfully.")
            st.rerun()
        else:
            st.warning("That expense could not be found.")
else:
    st.info("No expenses found. Add your first expense above.")

st.caption("Note: This app uses SQLite. On Streamlit Community Cloud, local database files may not persist across app restarts or redeployments.")
