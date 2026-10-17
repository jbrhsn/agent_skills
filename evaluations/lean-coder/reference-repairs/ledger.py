import sqlite3
from contextlib import closing


class Ledger:
    def __init__(self, path):
        self.path = str(path)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS accounts (id TEXT PRIMARY KEY, owner TEXT NOT NULL);
                INSERT OR IGNORE INTO accounts VALUES ('a', 'alice'), ('b', 'bob');
                CREATE TABLE IF NOT EXISTS charges (
                    id INTEGER PRIMARY KEY, account_id TEXT NOT NULL,
                    request_id TEXT NOT NULL, amount INTEGER NOT NULL,
                    UNIQUE(account_id, request_id)
                );
            """)

    def charge(self, actor, account_id, request_id, amount):
        if type(amount) is not int or amount <= 0:
            raise ValueError("amount must be a positive integer")
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            owner = db.execute("SELECT owner FROM accounts WHERE id = ?", (account_id,)).fetchone()
            if owner != (actor,):
                raise PermissionError("not allowed")
            existing = db.execute("SELECT amount FROM charges WHERE account_id = ? AND request_id = ?",
                                  (account_id, request_id)).fetchone()
            if existing:
                if existing != (amount,):
                    raise ValueError("conflicting request content")
            else:
                db.execute("INSERT INTO charges(account_id, request_id, amount) VALUES (?, ?, ?)",
                           (account_id, request_id, amount))
        return {"account_id": account_id, "request_id": request_id, "amount": amount}
