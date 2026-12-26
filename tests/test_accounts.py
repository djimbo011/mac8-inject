import sqlite3

from service.accounts import get_balance, init_db, transfer


def test_transfer_moves_funds():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    conn.execute("INSERT INTO accounts (id, owner, balance_cents) VALUES (1, 'a', 500)")
    conn.execute("INSERT INTO accounts (id, owner, balance_cents) VALUES (2, 'b', 0)")
    conn.commit()
    transfer(conn, 1, 2, 200)
    assert get_balance(conn, 1) == 300
    assert get_balance(conn, 2) == 200
