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














