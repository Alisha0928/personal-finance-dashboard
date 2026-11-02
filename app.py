
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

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

# Load transactions from database
df = pd.read_sql_query(
    "SELECT * FROM transactions",
    conn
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
    st.caption("View and manage your income and expenses.")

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
            "Search Description",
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

    st.divider()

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

        st.divider()

        # Display each transaction
        for _, transaction in filtered_df.iterrows():

            transaction_id = int(transaction["id"])

            col1, col2, col3, col4, col5, col6 = st.columns(
                [1.2, 0.9, 1, 1.2, 1.5, 0.6]
            )

            col1.write(str(transaction["date"]))
            col2.write(transaction["type"])
            col3.write(transaction["category"])
            col4.write(f"Rs. {transaction['amount']:,.2f}")
            col5.write(str(transaction["note"] or ""))

            with col6:
                with st.popover("⋮"):

                    if st.button(
                        "✏️ Edit",
                        key=f"edit_{transaction_id}",
                        use_container_width=True
                    ):
                        st.session_state["edit_transaction_id"] = transaction_id
                        st.rerun()

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{transaction_id}",
                        use_container_width=True
                    ):
                        st.session_state["confirm_delete_id"] = transaction_id
                        st.rerun()

                    transaction_csv = pd.DataFrame(
                        [transaction]
                    ).to_csv(index=False).encode("utf-8")

                    st.download_button(
                        "📥 Export",
                        data=transaction_csv,
                        file_name=f"transaction_{transaction_id}.csv",
                        mime="text/csv",
                        key=f"export_{transaction_id}",
                        use_container_width=True
                    )

            st.divider()

    else:
        st.info("No transactions found. Try changing your filters.")

    # Delete confirmation
    if "confirm_delete_id" in st.session_state:

        st.warning("Are you sure you want to delete this transaction?")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Delete", type="primary"):
                conn.execute(
                    "DELETE FROM transactions WHERE id = ?",
                    (st.session_state["confirm_delete_id"],)
                )
                conn.commit()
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

            st.divider()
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
                    del st.session_state["edit_transaction_id"]
                    st.success("Transaction updated successfully!")
                    st.rerun()

            if cancel_button:
                del st.session_state["edit_transaction_id"]
                st.rerun()

        else:
            del st.session_state["edit_transaction_id"]

# Load saved transactions
df = pd.read_sql_query(
    "SELECT * FROM transactions ORDER BY date DESC",
    conn
)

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

        st.plotly_chart(
            savings_chart,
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

conn.close()
