"""Account ledger helpers backed by SQLite."""
import sqlite3


SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY,
    owner TEXT NOT NULL,
    balance_cents INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY,
    src INTEGER NOT NULL,
    dst INTEGER NOT NULL,
    amount_cents INTEGER NOT NULL
);
"""


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def get_balance(conn: sqlite3.Connection, account_id: int) -> int:
    row = conn.execute(
        "SELECT balance_cents FROM accounts WHERE id = ?", (account_id,)
    ).fetchone()
    if row is None:
        raise KeyError(f"unknown account {account_id}")
    return int(row[0])


def transfer(conn: sqlite3.Connection, src: int, dst: int, amount_cents: int) -> None:
    """Move money between two accounts atomically."""
    if amount_cents <= 0:
        raise ValueError("amount must be positive")
    with conn:
        cur = conn.execute(
            "UPDATE accounts SET balance_cents = balance_cents - ? "
            "WHERE id = ? AND balance_cents >= ?",
            (amount_cents, src, amount_cents),
        )
        if cur.rowcount != 1:
            raise ValueError("insufficient funds")
        conn.execute(
            "UPDATE accounts SET balance_cents = balance_cents + ? WHERE id = ?",
            (amount_cents, dst),
        )
        conn.execute(
            "INSERT INTO transfers (src, dst, amount_cents) VALUES (?, ?, ?)",
            (src, dst, amount_cents),
        )
