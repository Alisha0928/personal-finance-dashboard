import sqlite3
from contextlib import closing

DB_NAME = "finance.db"


def create_connection():
    """Connect to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    return conn

def create_tables():
    """Create the required database tables."""

    with closing(create_connection()) as conn:
        with conn:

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

            conn.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    month TEXT,
                    category TEXT,
                    amount REAL,
                    UNIQUE(month, category)
                )
            """)

def add_transaction(date, trans_type, category, amount, note):
    """Add a new transaction to the database."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO transactions
                (date, type, category, amount, note)
                VALUES (?, ?, ?, ?, ?)
                """,
                (str(date), trans_type, category, amount, note)
            )

def get_transactions():
    """Get all transactions from the database."""

    with closing(create_connection()) as conn:
        transactions = conn.execute(
            "SELECT * FROM transactions ORDER BY date DESC"
        ).fetchall()

    return transactions

def delete_transaction(transaction_id):
    """Delete a transaction from the database."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                "DELETE FROM transactions WHERE id = ?",
                (transaction_id,)
            )
    
def update_transaction(transaction_id, date, trans_type, category, amount, note):
    """Update an existing transaction in the database."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                """
                UPDATE transactions
                SET date = ?, type = ?, category = ?, amount = ?, note = ?
                WHERE id = ?
                """,
                (str(date), trans_type, category, amount, note, transaction_id)
            )

def save_budget(month, category, amount):
    """Save or update a monthly budget."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO budgets (month, category, amount)
                VALUES (?, ?, ?)
                ON CONFLICT(month, category)
                DO UPDATE SET amount = excluded.amount
                """,
                (month, category, amount)
            )

def get_budgets(month):
    """Get all budgets for a selected month."""

    with closing(create_connection()) as conn:
        budgets = conn.execute(
            "SELECT * FROM budgets WHERE month = ?",
            (month,)
        ).fetchall()

    return budgets

def update_budget(budget_id, amount):
    """Update an existing budget."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                "UPDATE budgets SET amount = ? WHERE id = ?",
                (amount, budget_id)
            )

def delete_budget(budget_id):
    """Delete a budget from the database."""

    with closing(create_connection()) as conn:
        with conn:
            conn.execute(
                "DELETE FROM budgets WHERE id = ?",
                (budget_id,)
            )

def validate_backup(db_path):
    """Check whether a backup database is valid."""

    with closing(sqlite3.connect(db_path)) as conn:

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        tables = [
            row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        ]

        if integrity != "ok":
            raise ValueError("The backup file is damaged.")

        if not all(
            table in tables
            for table in ["transactions", "budgets"]
        ):
            raise ValueError(
                "The backup does not contain the required tables."
            )

def create_backup():
    """Create a copy of the database for backup."""

    with open(DB_NAME, "rb") as file:
        backup_data = file.read()

    return backup_data












