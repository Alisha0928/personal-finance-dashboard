
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st
import os
import tempfile

st.set_page_config(
    page_title="Finance Dashboard",
    page_icon="💰",
    layout="wide"
)

# Custom dashboard styling
st.markdown("""
<style>

/* Make bordered containers stand out */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 3px solid #222222 !important;
    border-radius: 12px !important;
    box-shadow: 0 3px 8px rgba(0, 0, 0, 0.12) !important;
}

/* Give metric cards a stronger outline */
div[data-testid="stMetric"] {
    border: 1px solid #444444 !important;
    border-radius: 8px !important;
    padding: 12px !important;
}

/* Darker input borders */
div[data-baseweb="input"] > div {
    border: 2px solid #333333 !important;
}

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #1E293B !important;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #F8FAFC !important;
}

/* Sidebar navigation radio buttons */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: #334155;
    border-radius: 8px;
    padding: 8px;
    margin-bottom: 5px;
}

/* Sidebar title */
[data-testid="stSidebar"] h1 {
    color: #FFFFFF !important;
}

/* Transaction table vertical column borders */
div[class*="st-key-transaction_table"] div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
    border-right: 2px solid #333333 !important;
    padding: 10px 12px !important;
}

/* Remove border after Actions column */
div[class*="st-key-transaction_table"] div[data-testid="stHorizontalBlock"] > div[data-testid="column"]:last-child {
    border-right: none !important;
}

/* Horizontal separators between transaction rows */
div[class*="st-key-transaction_table"] div[data-testid="stHorizontalBlock"] {
    border-bottom: 1px solid #777777 !important;
    padding-bottom: 8px;
    margin-bottom: 8px;
}

/* Remove the border after the last column */
.st-key-transaction_table [data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child {
    border-right: none !important;
}

</style>
""", unsafe_allow_html=True)

from database import (
    create_connection,
    create_tables,
    add_transaction,
    get_transactions,
    delete_transaction,
    update_transaction
)

# Initialize database
create_tables()
conn = create_connection()

# Load saved transactions
df = pd.DataFrame(
    get_transactions(),
    columns=["id", "date", "type", "category", "amount", "note"]
)

# Sidebar Navigation
st.sidebar.title("💰 Finance Dashboard")
st.sidebar.caption("Manage your money smarter")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Transactions",
        "Budget Tracker",
        "Financial Reports",
        "Data Backup & Restore"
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

# Dashboard date filter
if page == "Dashboard":
    st.subheader("📅 Select Period")

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"]).dt.date

        min_date = df["date"].min()
        max_date = df["date"].max()

        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=min_date,
                min_value=min_date,
                max_value=max_date
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=max_date,
                min_value=min_date,
                max_value=max_date
            )

        if start_date <= end_date:
            dashboard_df = df[
                (df["date"] >= start_date) &
                (df["date"] <= end_date)
            ].copy()
        else:
            st.warning("Start date must be before or equal to end date.")
            dashboard_df = df.copy()
    else:
        st.info("Add transactions to use the date filter.")
        dashboard_df = df.copy()

# TRANSACTIONS PAGE
if page == "Transactions":

    st.title("📋 Transactions")

    # Add Transaction Form
    with st.expander("➕ Add New Transaction", expanded=True):

        new_type = st.selectbox(
            "Transaction Type",
            ["Income", "Expense"],
            key="new_transaction_type"
        )

        if new_type == "Income":
            categories = [
                "Salary",
                "Business",
                "Other"
            ]
        else:
            categories = [
                "Food",
                "Transport",
                "Education",
                "Entertainment",
                "Other"
            ]

        with st.form("add_transaction_form"):

            new_date = st.date_input("Date")

            new_category = st.selectbox(
                "Category",
                categories
            )

            new_amount = st.number_input(
                "Amount (Rs.)",
                min_value=0.01,
                step=100.0
            )

            new_note = st.text_input(
                "Description",
                placeholder="Enter transaction description"
            )

            add_button = st.form_submit_button(
                "➕ Add Transaction",
                use_container_width=True
            )

        if add_button:

            add_transaction(
                new_date,
                new_type,
                new_category,
                new_amount,
                new_note.strip()
            )

            st.success("Transaction added successfully!")
            st.rerun()

    st.subheader("Search Transaction")

    # Transaction filters
    col1, col2, col3 = st.columns(3)

    with col1:
        type_filter = st.selectbox(
            "Transaction Type",
            ["All", "Income", "Expense"],
            key="type_filter"
        )

    with col2:
        category_filter = st.selectbox(
            "Category",
            ["All"] + sorted(
                df["category"].dropna().unique().tolist()
            ),
            key="category_filter"
        )

    with col3:
        search_text = st.text_input(
            "Description",
            placeholder="Search transactions...",
            key="search_transactions"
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
                search_text,
                case=False,
                na=False
            )
        ]

    # Transaction Table
    col_title, col_export = st.columns([5, 1])

    with col_title:
        st.subheader("Transaction List")
        st.caption(f"Showing {len(filtered_df)} transaction(s)")

    with col_export:
        with st.popover("⋮"):
            if not filtered_df.empty:
                csv_data = filtered_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "📥 Export All",
                    data=csv_data,
                    file_name="my_transactions.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            else:
                st.info("No transactions to export.")

    if not filtered_df.empty:

        # Table headings
        col1, col2, col3, col4, col5, col6 = st.columns(
            [1.2, 0.9, 1, 1.2, 1.5, 0.6]
        )

        col1.markdown("**Date**")
        col2.markdown("**Type**")
        col3.markdown("**Category**")
        col4.markdown("**Amount (Rs.)**")
        col5.markdown("**Description**")
        col6.markdown("**Actions**")


        
    if not filtered_df.empty:

        # Display transactions as a proper table
        st.dataframe(
            filtered_df[
                ["date", "type", "category", "amount", "note"]
            ].rename(
                columns={
                    "date": "Date",
                    "type": "Type",
                    "category": "Category",
                    "amount": "Amount (Rs.)",
                    "note": "Description"
                }
            ),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Amount (Rs.)": st.column_config.NumberColumn(
                    "Amount (Rs.)",
                    format="Rs. %.2f"
                )
            }
        )
        
        # Transaction Actions
        with st.expander("⚙️ Manage Selected Transaction", expanded=False):

            transaction_ids = filtered_df["id"].astype(int).tolist()

            selected_id = st.selectbox(
                "Select a transaction",
                transaction_ids,
                format_func=lambda x: (
                    f"ID {x} | "
                    f"{filtered_df.loc[filtered_df['id'] == x, 'date'].iloc[0]} | "
                    f"{filtered_df.loc[filtered_df['id'] == x, 'type'].iloc[0]} | "
                    f"{filtered_df.loc[filtered_df['id'] == x, 'category'].iloc[0]}"
                ),
                key="manage_transaction"
            )

            action_col1, action_col2, action_col3 = st.columns(3)

            with action_col1:
                if st.button("✏️ Edit", use_container_width=True):
                    st.session_state["edit_transaction_id"] = selected_id
                    st.rerun()

            with action_col2:
                if st.button("🗑️ Delete", use_container_width=True):
                    st.session_state["confirm_delete_id"] = selected_id
                    st.rerun()

            with action_col3:
                selected_transaction = filtered_df[
                    filtered_df["id"] == selected_id
                ]

                transaction_csv = selected_transaction.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "📥 Export",
                    data=transaction_csv,
                    file_name=f"transaction_{selected_id}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        # Delete confirmation
    if "confirm_delete_id" in st.session_state:

        st.warning("Are you sure you want to delete this transaction?")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Delete", type="primary"):

                delete_transaction(
                    st.session_state["confirm_delete_id"]
                )

                del st.session_state["confirm_delete_id"]
                st.success("Transaction deleted successfully!")
                st.rerun()

        with col2:
            if st.button("Cancel"):
                del st.session_state["confirm_delete_id"]
                st.rerun()

    # Edit transaction form
if "edit_transaction_id" in st.session_state:

    edit_id = st.session_state["edit_transaction_id"]
    selected_transaction = df[df["id"] == edit_id]

    if not selected_transaction.empty:

        transaction = selected_transaction.iloc[0]

        st.subheader("✏️ Edit Transaction")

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

            cancel_button = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )

        # Handle form buttons
        if update_button:

            if not edit_category.strip():
                st.error("Please enter a category.")

            else:
                update_transaction(
                    int(edit_id),
                    edit_date,
                    edit_type,
                    edit_category.strip(),
                    edit_amount,
                    edit_note.strip()
                )

                del st.session_state["edit_transaction_id"]
                st.success("Transaction updated successfully!")
                st.rerun()

        if cancel_button:
            del st.session_state["edit_transaction_id"]
            st.rerun()

    else:
        del st.session_state["edit_transaction_id"]

# BUDGET TRACKER
if page == "Budget Tracker":

    st.title("💰 Monthly Budget Tracker")
    st.write("Set spending limits and monitor your monthly expenses.")

    # Create budget table if it does not exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT,
            category TEXT,
            amount REAL,
            UNIQUE(month, category)
        )
    """)
    conn.commit()

    # Select month
    selected_budget_date = st.date_input(
        "Select Month",
        value=pd.Timestamp.today().date().replace(day=1),
        key="budget_month"
    )

    selected_month = selected_budget_date.strftime("%Y-%m")

    categories = [
        "Food",
        "Transport",
        "Education",
        "Entertainment",
        "Salary",
        "Business",
        "Other"
    ]

    # Add or update budget
    st.subheader("Set Your Monthly Budget")

    with st.form("budget_form"):

        budget_category = st.selectbox(
            "Select Category",
            categories
        )

        budget_amount = st.number_input(
            "Budget Amount (Rs.)",
            min_value=100.0,
            step=500.0
        )

        save_budget = st.form_submit_button(
            "Save Budget",
            use_container_width=True
        )

    if save_budget:

        conn.execute("""
            INSERT INTO budgets (month, category, amount)
            VALUES (?, ?, ?)
            ON CONFLICT(month, category)
            DO UPDATE SET amount = excluded.amount
        """, (
            selected_month,
            budget_category,
            budget_amount
        ))

        conn.commit()
        st.success("Budget saved successfully!")
        st.rerun()

   
    # Display budget comparison
    st.subheader("📊 Budget Overview")

    saved_budgets = pd.read_sql_query(
        "SELECT * FROM budgets WHERE month = ?",
        conn,
        params=(selected_month,)
    )

    if not saved_budgets.empty:

        # Manage selected budget
        with st.expander("⚙️ Manage Selected Budget", expanded=False):

            selected_budget_id = st.selectbox(
                "Select a budget",
                saved_budgets["id"].astype(int).tolist(),
                format_func=lambda x: (
                    f"{saved_budgets.loc[saved_budgets['id'] == x, 'category'].iloc[0]} | "
                    f"Rs. {saved_budgets.loc[saved_budgets['id'] == x, 'amount'].iloc[0]:,.2f}"
                ),
                key="manage_budget"
            )

            selected_budget = saved_budgets[
                saved_budgets["id"] == selected_budget_id
            ].iloc[0]

            with st.form("manage_budget_form"):

                new_budget_amount = st.number_input(
                    "Budget Amount (Rs.)",
                    min_value=100.0,
                    value=float(selected_budget["amount"]),
                    step=500.0
                )

                confirm_delete = st.checkbox(
                    "I confirm that I want to delete this budget"
                )

                action_col1, action_col2 = st.columns(2)

                with action_col1:
                    update_budget = st.form_submit_button(
                        "✏️ Update Budget",
                        use_container_width=True
                    )

                with action_col2:
                    delete_budget = st.form_submit_button(
                        "🗑️ Delete Budget",
                        use_container_width=True
                    )

            if update_budget:

                conn.execute(
                    """
                    UPDATE budgets
                    SET amount = ?
                    WHERE id = ?
                    """,
                    (new_budget_amount, selected_budget_id)
                )

                conn.commit()
                st.success("Budget updated successfully!")
                st.rerun()

            if delete_budget:

                if confirm_delete:

                    conn.execute(
                        "DELETE FROM budgets WHERE id = ?",
                        (selected_budget_id,)
                    )

                    conn.commit()
                    st.success("Budget deleted successfully!")
                    st.rerun()

                else:
                    st.warning("Please confirm before deleting the budget.")

        # Show budget comparison
        report_df = df.copy()
        report_df["date"] = pd.to_datetime(report_df["date"])

        monthly_expenses = report_df[
            (report_df["date"].dt.strftime("%Y-%m") == selected_month) &
            (report_df["type"] == "Expense")
        ]

        for _, budget in saved_budgets.iterrows():

            category = budget["category"]
            budget_limit = budget["amount"]

            actual_spending = monthly_expenses.loc[
                monthly_expenses["category"] == category,
                "amount"
            ].sum()

            remaining = budget_limit - actual_spending

            st.write(f"**{category}**")

            col1, col2, col3 = st.columns(3)

            col1.metric("Budget", f"Rs. {budget_limit:,.2f}")
            col2.metric("Spent", f"Rs. {actual_spending:,.2f}")
            col3.metric("Remaining", f"Rs. {remaining:,.2f}")

            progress = min(actual_spending / budget_limit, 1.0)
            st.progress(progress)

            if actual_spending > budget_limit:
                st.warning(f"You exceeded your {category} budget!")
            else:
                st.success(f"You are within your {category} budget.")


    else:
        st.info("No budgets set for this month. Add a budget to get started.")

# Calculate totals for the selected dashboard date range
if page == "Dashboard":
    income = dashboard_df.loc[
        dashboard_df["type"] == "Income", "amount"
    ].sum()

    expenses = dashboard_df.loc[
        dashboard_df["type"] == "Expense", "amount"
    ].sum()
else:
    income = df.loc[df["type"] == "Income", "amount"].sum()
    expenses = df.loc[df["type"] == "Expense", "amount"].sum()

balance = income - expenses

# Financial Overview Summary Cards
if page == "Dashboard":
    st.subheader("Financial Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.metric(
                label="💰 Total Income",
                value=f"Rs. {income:,.2f}"
            )
            st.caption("Your total recorded earnings")

    with col2:
        with st.container(border=True):
            st.metric(
                label="💸 Total Expenses",
                value=f"Rs. {expenses:,.2f}"
            )
            st.caption("Your total recorded spending")

    with col3:
        with st.container(border=True):
            st.metric(
                label="🏦 Balance",
                value=f"Rs. {balance:,.2f}"
            )
            st.caption("Income minus expenses")


# Savings Goal Tracker
if page == "Dashboard":
    st.subheader("🎯 Savings Goal Tracker")

    with st.container(border=True):
        savings_goal = st.number_input(
            "Set your savings goal (Rs.)",
            min_value=100.0,
            value=50000.0,
            step=1000.0
        )

        savings = max(balance, 0)
        progress = min(savings / savings_goal, 1.0)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "💰 Savings Available",
            f"Rs. {savings:,.2f}"
        )

        col2.metric(
            "🎯 Savings Goal",
            f"Rs. {savings_goal:,.2f}"
        )

        col3.metric(
            "📌 Amount Remaining",
            f"Rs. {max(savings_goal - savings, 0):,.2f}"
        )

        st.progress(progress)

        st.caption(f"Goal Progress: {progress * 100:.1f}%")

        if savings >= savings_goal:
            st.success("Congratulations! You have reached your savings goal! 🎉")
        else:
            st.info("Keep saving to reach your goal!")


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

# Recent Transactions
if page == "Dashboard":
    st.subheader("🧾 Recent Transactions")

    with st.container(border=True):
        if not dashboard_df.empty:

            recent_transactions = dashboard_df.sort_values(
                by="date",
                ascending=False
            ).head(5)

            display_df = recent_transactions[
                ["date", "type", "category", "amount", "note"]
            ].copy()

            display_df.columns = [
                "Date",
                "Type",
                "Category",
                "Amount (Rs.)",
                "Description"
            ]

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No transactions available for the selected date range.")

# Monthly Financial Report
if page == "Financial Reports":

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

        # Report heading and download menu
        col_title, col_download = st.columns([5, 1])

        with col_title:
            st.subheader("📅 Monthly Financial Report")

        with col_download:
            with st.popover("⋮"):
                st.download_button(
                    "📥 Download Monthly Report",
                    data=monthly_data.drop(
                        columns=["month"]
                    ).to_csv(index=False).encode("utf-8"),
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
        st.subheader("📅 Monthly Financial Report")
        st.info("Add transactions to generate a monthly report.")

# Monthly Savings Trend
if page == "Dashboard":
    st.subheader("📈 Monthly Savings Trend")

    if not dashboard_df.empty:

        savings_df = dashboard_df.copy()

        savings_df["date"] = pd.to_datetime(savings_df["date"])
        savings_df["month"] = savings_df["date"].dt.to_period("M").astype(str)

        monthly_savings = (
            savings_df.groupby(["month", "type"])["amount"]
            .sum()
            .unstack(fill_value=0)
        )

        if "Income" not in monthly_savings.columns:
            monthly_savings["Income"] = 0

        if "Expense" not in monthly_savings.columns:
            monthly_savings["Expense"] = 0

        monthly_savings["Savings"] = (
            monthly_savings["Income"] - monthly_savings["Expense"]
        )

        savings_chart = px.line(
            monthly_savings.reset_index(),
            x="month",
            y="Savings",
            markers=True,
            title="Monthly Savings Trend",
            labels={
                "month": "Month",
                "Savings": "Savings (Rs.)"
            },
            template="plotly_white"
        )

        savings_chart.update_layout(
            xaxis_title="Month",
            yaxis_title="Savings (Rs.)",
            hovermode="x unified"
        )

        st.plotly_chart(savings_chart,
            use_container_width=True
        )

    else:
        st.info("Add transactions to see your savings trend.")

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

# Dashboard charts
if page == "Dashboard":
    chart1, chart2 = st.columns(2)

    # Expenses by Category
    with chart1:
        st.subheader("🥧 Expenses by Category")

        if not dashboard_df.empty:
            expense_df = dashboard_df[
            dashboard_df["type"] == "Expense"
            ].copy()

            if not expense_df.empty:
                category_summary = (
                    expense_df.groupby("category")["amount"]
                    .sum()
                    .reset_index()
                    .sort_values("amount", ascending=False)
                )

                category_chart = px.bar(
                    category_summary,
                    x="category",
                    y="amount",
                    title="Spending by Category",
                    labels={
                        "category": "Expense Category",
                        "amount": "Amount (Rs.)"
                    },
                    color="amount",
                    color_continuous_scale="Oranges",
                    template="plotly_white"
                )

                category_chart.update_layout(
                    xaxis_title="Expense Category",
                    yaxis_title="Amount (Rs.)",
                    coloraxis_showscale=False,
                    title_x=0.05,
                    title_font_size=18,
                    margin=dict(l=20, r=20, t=60, b=20),
                    plot_bgcolor="white",
                    paper_bgcolor="white"
                )

                category_chart.update_traces(
                    marker_line_width=0,
                    hovertemplate="%{x}: Rs. %{y:,.2f}<extra></extra>"
                )

                st.plotly_chart(
                    category_chart,
                    use_container_width=True
                )
            else:
                st.info("Add expense transactions to see category analysis.")
        else:
            st.info("Add transactions to see spending by category.")


# Monthly Income vs Expenses
    with chart2:
        st.subheader("📊 Monthly Income vs Expenses")

        if not dashboard_df.empty:
            monthly_df = dashboard_df.copy()
            monthly_df["date"] = pd.to_datetime(monthly_df["date"])
            monthly_df["month"] = (
                monthly_df["date"].dt.to_period("M").astype(str)
            )

            monthly_summary = (
                monthly_df.groupby(["month", "type"])["amount"]
                .sum()
                .reset_index()
            )

            # Create monthly chart
            monthly_chart = px.bar(
                monthly_summary,
                x="month",
                y="amount",
                color="type",
                barmode="group",
                title="Income vs Expenses by Month",
                labels={
                    "month": "Month",
                    "amount": "Amount (Rs.)",
                    "type": "Transaction Type"
                },
                color_discrete_map={
                    "Income": "#2E8B57",
                    "Expense": "#E76F51"
                },
                template="plotly_white"
            )

            # Improve chart appearance
            monthly_chart.update_layout(
                legend_title_text="Transaction Type",
                xaxis_title="Month",
                yaxis_title="Amount (Rs.)",
                hovermode="x unified",
                title_x=0.05,
                title_font_size=18,
                margin=dict(l=20, r=20, t=60, b=20),
                plot_bgcolor="white",
                paper_bgcolor="white",
                bargap=0.25
            )

            monthly_chart.update_traces(
                hovertemplate="%{y:,.2f} Rs.<extra></extra>",
                marker_line_width=0
            )

            st.plotly_chart(
                monthly_chart,
                use_container_width=True
            )

        else:
            st.info("Add transactions to see monthly analysis.")
            

# Data Backup & Restore Page
if page == "Data Backup & Restore":

    st.title("💾 Data Backup & Restore")
    st.write("Create a backup of your financial data.")

    # Show restore success message
    if st.session_state.get("restore_success", False):
        st.success("Database restored successfully!")
        st.session_state["restore_success"] = False

    # Download Database Backup
    st.subheader("Download Database Backup")

    if st.button("Prepare Backup"):

        conn.commit()

        with open("finance.db", "rb") as file:
            backup_data = file.read()

        st.download_button(
            label="Download Backup",
            data=backup_data,
            file_name="finance_backup.db",
            mime="application/octet-stream"
        )

    # Restore Database
    st.subheader("Restore Database")

    uploaded_file = st.file_uploader(
        "Upload your database backup",
        type=["db"]
    )

    if uploaded_file is not None:

        if st.button("Restore Backup"):

            temp_path = None

            try:
                # Save uploaded backup temporarily
                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".db",
                    dir=os.path.dirname(os.path.abspath("finance.db"))
                ) as temp_file:

                    temp_file.write(uploaded_file.getvalue())
                    temp_path = temp_file.name

                # Validate uploaded database
                test_conn = sqlite3.connect(temp_path)

                integrity = test_conn.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0]

                tables = [
                    row[0] for row in test_conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                ]

                test_conn.close()

                if integrity != "ok":
                    raise ValueError("The backup file is damaged.")

                if not all(
                    table in tables
                    for table in ["transactions", "budgets"]
                ):
                    raise ValueError(
                        "The backup does not contain the required tables."
                    )

                # Close current database connection
                conn.commit()
                conn.close()

                # Replace current database
                os.replace(temp_path, "finance.db")
                temp_path = None

                st.session_state["restore_success"] = True
                st.rerun()

            except Exception as e:
                st.error(f"Restore failed: {e}")

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

conn.close()
