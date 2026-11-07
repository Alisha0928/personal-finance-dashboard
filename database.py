import sqlite3

DB_NAME = "finance.db"


def create_connection():
    """Connect to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    return conn

def create_tables():
    """Create the required database tables."""

    conn = create_connection()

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

    conn.commit()
    conn.close()

def add_transaction(date, trans_type, category, amount, note):
    """Add a new transaction to the database."""

    conn = create_connection()

    conn.execute(
        """
        INSERT INTO transactions
        (date, type, category, amount, note)
        VALUES (?, ?, ?, ?, ?)
        """,
        (str(date), trans_type, category, amount, note)
    )

    conn.commit()
    conn.close()

def get_transactions():
    """Retrieve all transactions from the database."""

    conn = create_connection()

    transactions = conn.execute(
        "SELECT * FROM transactions ORDER BY date DESC"
    ).fetchall()

    conn.close()

    return transactions

def delete_transaction(transaction_id):
    """Delete a transaction from the database."""

    conn = create_connection()

    conn.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()
    
def update_transaction(transaction_id, date, trans_type, category, amount, note):
    """Update an existing transaction in the database."""

    conn = create_connection()

    conn.execute(
        """
        UPDATE transactions
        SET date = ?, type = ?, category = ?, amount = ?, note = ?
        WHERE id = ?
        """,
        (str(date), trans_type, category, amount, note, transaction_id)
    )

    conn.commit()
    conn.close()

def save_budget(month, category, amount):
    """Save a new budget or update an existing budget."""

    conn = create_connection()

    conn.execute("""
        INSERT INTO budgets (month, category, amount)
        VALUES (?, ?, ?)
        ON CONFLICT(month, category)
        DO UPDATE SET amount = excluded.amount
    """, (month, category, amount))

    conn.commit()
    conn.close()

def get_budgets(month):
    """Retrieve all budgets for a selected month."""

    conn = create_connection()

    budgets = conn.execute(
        "SELECT * FROM budgets WHERE month = ?",
        (month,)
    ).fetchall()

    conn.close()

    return budgets

def update_budget(budget_id, amount):
    """Update the amount of an existing budget."""

    conn = create_connection()

    conn.execute(
        """
        UPDATE budgets
        SET amount = ?
        WHERE id = ?
        """,
        (amount, budget_id)
    )

    conn.commit()
    conn.close()

def delete_budget(budget_id):
    """Delete an existing budget from the database."""

    conn = create_connection()

    conn.execute(
        "DELETE FROM budgets WHERE id = ?",
        (budget_id,)
    )

    conn.commit()
    conn.close()

def validate_backup(db_path):
    """Check whether a backup database is valid."""

    conn = sqlite3.connect(db_path)

    try:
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

    finally:
        conn.close()

def create_backup():
    """Create a copy of the database for backup."""

    conn = create_connection()
    conn.commit()
    conn.close()

    with open(DB_NAME, "rb") as file:
        backup_data = file.read()

    return backup_data












