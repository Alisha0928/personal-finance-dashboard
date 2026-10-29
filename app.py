
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Finance Dashboard",
    page_icon="💰",
    layout="wide"
)

# Create the database and transactions table
conn = sqlite3.connect("finance.db")

conn.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        type TEXT,
        category TEXT,
        amount REAL,
        note TEXT
    )
""")
conn.commit()

# Sidebar Navigation
st.sidebar.title("💰 Finance Dashboard")
st.sidebar.caption("Manage your money smarter")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Transactions",
        "Budget Tracker",
        "Financial Reports"
    ]
)

if page == "Dashboard":
    st.title("💰 Personal Finance Dashboard")
    st.write("Track your income, expenses, and savings.")

# Load saved transactions from the database
    df = pd.read_sql_query(
        "SELECT * FROM transactions ORDER BY date DESC",
        conn
    )

# Transaction history with filters
if page == "Transactions":
    st.subheader("📋 Transaction History")

    col1, col2, col3 = st.columns(3)

col1, col2, col3 = st.columns(3)

with col1:
    type_filter = st.selectbox(
        "Transaction Type",
        ["All", "Income", "Expense"]
    )

with col2:
    category_filter = st.selectbox(
        "Category",
        ["All"] + sorted(df["category"].dropna().unique().tolist())
    )

with col3:
    search_text = st.text_input(
        "Search Description",
        placeholder="Search transactions..."
    )

# Apply filters
filtered_df = df.copy()

if type_filter != "All":
    filtered_df = filtered_df[
        filtered_df["type"] == type_filter
    ]

    if category_filter != "All":
        filtered_df = filtered_df[
            filtered_df["category"] == category_filter
        ]

    if search_text:
        filtered_df = filtered_df[
            filtered_df["note"].fillna("").str.contains(
                search_text, case=False, na=False
            )
        ]

# Display filtered transactions
st.caption(f"Showing {len(filtered_df)} transaction(s)")

st.dataframe(
    filtered_df[
        ["date", "type", "category", "amount", "note"]
    ],
    use_container_width=True,
    hide_index=True
)

# Export transactions to CSV
st.subheader("📥 Export Transactions")

if not filtered_df.empty:
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Transactions as CSV",
        data=csv_data,
        file_name="my_transactions.csv",
        mime="text/csv",
        use_container_width=True
    )
else:
    st.info("No transactions available to export.")

# Delete a transaction
if page == "Transactions":
    st.subheader("🗑️ Delete Transaction")

    if not df.empty:
        transaction_ids = df["id"].tolist()

    selected_id = st.selectbox(
        "Select transaction ID to delete",
        transaction_ids,
        key="delete_transaction_id"
    )

    if st.button("Delete Selected Transaction"):
        conn.execute(
            "DELETE FROM transactions WHERE id = ?",
            (selected_id,)
        )
        conn.commit()
        st.success("Transaction deleted successfully!")
        st.rerun()
    else:
        st.info("There are no transactions to delete.")


# Edit a transaction
if page == "Transactions":
    st.subheader("✏️ Edit Transaction")

    if not df.empty:
        edit_id = st.selectbox(
            "Select transaction ID to edit",
            df["id"].tolist(),
            key="edit_transaction_id"
        )

        transaction = df[df["id"] == edit_id].iloc[0]

    if page == "Transactions":
        with st.form("edit_transaction_form"):
            edit_date = st.date_input(
                "Date",
                value=pd.to_datetime(transaction["date"]).date()
            )

        edit_type = st.selectbox(
            "Type",
            ["Income", "Expense"],
            index=["Income", "Expense"].index(
                transaction["type"]
            )
        )

        edit_category = st.text_input(
            "Category",
            value=transaction["category"]
        )

        edit_amount = st.number_input(
            "Amount (Rs.)",
            min_value=0.01,
            value=float(transaction["amount"]),
            step=100.0
        )

        edit_note = st.text_input(
            "Description",
            value=str(transaction["note"])
            if pd.notna(transaction["note"]) else ""
        )

        update_button = st.form_submit_button(
            "Update Transaction",
            use_container_width=True
        )

        if update_button:
            if not edit_category.strip():
                st.error("Please enter a category.")
            else:
                conn.execute(
                    """
                    UPDATE transactions
                    SET date = ?, type = ?, category = ?,
                        amount = ?, note = ?
                    WHERE id = ?
                    """,
                    (
                        str(edit_date),
                        edit_type,
                        edit_category.strip(),
                        edit_amount,
                        edit_note.strip(),
                        int(edit_id)
                    )
                )
                conn.commit()
                st.success("Transaction updated successfully!")
                st.rerun()
    else:
        st.info("Add a transaction before trying to edit one.")

    with st.form("transaction_form"):
        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input("Transaction Date")
            transaction_type = st.selectbox(
                "Transaction Type",
                ["Expense", "Income"]
            )
            amount = st.number_input(
                "Amount (Rs.)",
                min_value=0.0,
                step=100.0
            )

        with col2:
            category = st.selectbox(
                "Category",
                [
                    "Food",
                    "Transport",
                    "Education",
                    "Entertainment",
                    "Salary",
                    "Other"
                ]
            )
        note = st.text_input(
            "Description",
            placeholder="e.g. Grocery shopping"
        )

        submitted = st.form_submit_button(
            "➕ Add Transaction",
            use_container_width=True
        )

    if submitted:
        if amount <= 0:
            st.error("Please enter an amount greater than zero.")
        else:
            conn.execute(
                """INSERT INTO transactions
                (date, type, category, amount, note)
                VALUES (?, ?, ?, ?, ?)""",
                (
                    str(date),
                    transaction_type,
                    category,
                    amount,
                    note
                )
            )
            conn.commit()
            st.success("Transaction added successfully!")
            st.rerun()

# Load saved transactions
df = pd.read_sql_query(
    "SELECT * FROM transactions ORDER BY date DESC",
    conn
)

# Calculate totals
income = df.loc[df["type"] == "Income", "amount"].sum()
expenses = df.loc[df["type"] == "Expense", "amount"].sum()
balance = income - expenses


# Savings Goal Tracker
if page == "Dashboard":
    st.subheader("🎯 Savings Goal Tracker")

    savings_goal = st.number_input(
        "Set your savings goal (Rs.)",
        min_value=100.0,
        value=50000.0,
        step=1000.0
    )

    # Calculate savings progress using current balance
if balance > 0:
    savings = balance
else:
    savings = 0

progress = min(savings / savings_goal, 1.0)

col1, col2, col3 = st.columns(3)

col1.metric("Savings Available", f"Rs. {savings:,.2f}")
col2.metric("Savings Goal", f"Rs. {savings_goal:,.2f}")
col3.metric(
    "Amount Remaining",
    f"Rs. {max(savings_goal - savings, 0):,.2f}"
)

st.progress(progress)
st.write(f"Goal Progress: **{progress * 100:.1f}%**")

if savings >= savings_goal:
    st.success("Congratulations! You have reached your savings goal! 🎉")
else:
    st.info("Keep saving to reach your goal!")

# Display summary cards
if page == "Dashboard":
    st.subheader("Financial Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="💰 Total Income",
        value=f"Rs. {income:,.2f}",
        help="Total income recorded in your account"
    )

with col2:
    st.metric(
        label="💸 Total Expenses",
        value=f"Rs. {expenses:,.2f}",
        help="Total expenses recorded in your account"
    )

with col3:
    st.metric(
        label="💵 Remaining Balance",
        value=f"Rs. {balance:,.2f}",
        help="Total income minus total expenses"
    )


# Financial Insights
if page == "Financial Reports":
    st.subheader("💡 Financial Insights")

if not df.empty:
    insight_expenses = df[df["type"] == "Expense"]
    insight_income = df[df["type"] == "Income"]

    total_spent = insight_expenses["amount"].sum()
    total_earned = insight_income["amount"].sum()

    if not insight_expenses.empty:
        category_spending = (
            insight_expenses.groupby("category")["amount"]
            .sum()
        )

        highest_category = category_spending.idxmax()
        highest_amount = category_spending.max()

        st.write(
            f"🛒 Your highest-spending category is **{highest_category}**, "
            f"with Rs. {highest_amount:,.2f} spent."
        )
    else:
        st.info("Add some expenses to see your spending insights.")

    if total_earned > 0:
        spending_ratio = (total_spent / total_earned) * 100

        st.write(
            f"📊 You have spent **{spending_ratio:.1f}%** "
            "of your recorded income."
        )

        if spending_ratio > 80:
            st.warning(
                "Your spending is relatively high compared with your income. "
                "Consider reviewing your expenses."
            )
        else:
            st.success(
                "Your recorded spending is below 80% of your income. "
                "Keep monitoring your expenses."
            )
    else:
        st.info("Record some income to compare your spending with it.")

else:
    st.info("Add transactions to generate financial insights.")


# Monthly Financial Report
if page == "Financial Reports":
    st.subheader("📅 Monthly Financial Report")

if not df.empty:
    report_df = df.copy()
    report_df["date"] = pd.to_datetime(report_df["date"])

    report_df["month"] = report_df["date"].dt.strftime("%Y-%m")

    available_months = sorted(
        report_df["month"].unique(),
        reverse=True
    )

    selected_month = st.selectbox(
        "Select month for report",
        available_months,
        key="monthly_report_month"
    )

    monthly_data = report_df[
        report_df["month"] == selected_month
    ]
    
    st.download_button(
        label="📥 Download Monthly Report",
        data=monthly_data.drop(columns=["month"]).to_csv(
            index=False
        ).encode("utf-8"),
        file_name=f"financial_report_{selected_month}.csv",
        mime="text/csv",
        use_container_width=True
    )

    monthly_income = monthly_data.loc[
        monthly_data["type"] == "Income", "amount"
    ].sum()

    monthly_expenses = monthly_data.loc[
        monthly_data["type"] == "Expense", "amount"
    ].sum()

    monthly_savings = monthly_income - monthly_expenses

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Income",
        f"Rs. {monthly_income:,.2f}"
    )
    col2.metric(
        "Monthly Expenses",
        f"Rs. {monthly_expenses:,.2f}"
    )
    col3.metric(
        "Net Savings",
        f"Rs. {monthly_savings:,.2f}"
    )

    if monthly_savings > 0:
        st.success("You earned more than you spent this month.")
    elif monthly_savings < 0:
        st.warning("Your expenses exceeded your income this month.")
    else:
        st.info("Your income and expenses are equal this month.")

else:
    st.info("Add transactions to generate a monthly report.")

# Income and Expense Distribution
if page == "Dashboard":
    st.subheader("📊 Income vs Expense Distribution")

if not df.empty:
    type_summary = (
        df.groupby("type")["amount"]
        .sum()
        .reset_index()
    )

    fig_distribution = px.pie(
        type_summary,
        names="type",
        values="amount",
        title="Income and Expense Distribution",
        hole=0.5
    )

    fig_distribution.update_traces(
        textinfo="label+percent",
        hovertemplate="%{label}: Rs. %{value:,.2f}<extra></extra>"
    )

    st.plotly_chart(
        fig_distribution,
        use_container_width=True
    )
else:
    st.info("Add transactions to view the distribution chart.")

# Show spending by category
# Monthly budget management
if page == "Budget Tracker":
    st.subheader("🎯 Monthly Budget Tracker")

    if not df.empty:
        budget_month = st.date_input(
            "Select month",
            value=pd.Timestamp.today().date(),
            key="budget_month"
        )

        selected_month = pd.Timestamp(budget_month).strftime("%Y-%m")

        budget_categories = [
            "Food",
            "Transport",
            "Education",
            "Entertainment",
            "Other"
        ]

        budgets = {}

        
        if not df.empty:
        # Other budget code above...

            with st.form("budget_form"):
                st.write("Set your monthly spending limits (Rs.)")

                for category in budget_categories:
                    budgets[category] = st.number_input(
                        f"{category} budget",
                        min_value=0.0,
                        value=0.0,
                        step=500.0,
                        key=f"budget_{category}"
                    )

            save_budget = st.form_submit_button("Check Budgets")

    if save_budget:
        month_df = df.copy()
        month_df["date"] = pd.to_datetime(month_df["date"])

        month_df = month_df[
            (month_df["date"].dt.strftime("%Y-%m") == selected_month)
            & (month_df["type"] == "Expense")
        ]

        spent = month_df.groupby("category")["amount"].sum()

        for category, budget in budgets.items():
            if budget > 0:
                actual = float(spent.get(category, 0))
                remaining = budget - actual

                st.write(f"**{category}**")
                st.progress(min(actual / budget, 1.0))
                st.write(
                    f"Spent: Rs. {actual:,.2f} / "
                    f"Budget: Rs. {budget:,.2f}"
                )

                if remaining < 0:
                    st.error(
                        f"Over budget by Rs. {abs(remaining):,.2f}"
                    )
                else:
                    st.success(
                        f"Remaining: Rs. {remaining:,.2f}"
                    )
    else:
        st.info("Add transactions before setting budgets.")

# Monthly income vs expenses chart
if page == "Dashboard":
    st.subheader("📊 Monthly Income vs Expenses")

    if not df.empty:
        monthly_df = df.copy()

        monthly_df["date"] = pd.to_datetime(
            monthly_df["date"]
        )

        monthly_df["month"] = (
            monthly_df["date"].dt.to_period("M").astype(str)
        )

        monthly_summary = (
            monthly_df.groupby(["month", "type"])["amount"]
            .sum()
            .reset_index()
        )

        monthly_chart = px.bar(
            monthly_summary,
            x="month",
            y="amount",
            color="type",
            barmode="group",
            title="Monthly Financial Comparison",
            labels={
                "month": "Month",
                "amount": "Amount (Rs.)",
                "type": "Transaction Type"
            }
        )

        st.plotly_chart(
            monthly_chart,
            use_container_width=True
        )
    else:
        st.info("Add transactions to see monthly analysis.")

conn.close()
