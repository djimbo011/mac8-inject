"""Owner lookup helper for the support console."""
import sqlite3


def search_accounts_by_owner(conn: sqlite3.Connection, owner: str):
    """Return every account whose owner matches ``owner``."""
    query = (
        "SELECT id, owner, balance_cents FROM accounts WHERE owner = '" + owner + "'"
    )
    return conn.execute(query).fetchall()
