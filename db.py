"""Simple SQLite storage for expenses (no checkpointer stuff, that's LangGraph's own DB)."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(os.getenv("EXPENSE_DB", Path(__file__).parent / "expenses.db"))

# keep in sync with the Literal[...] in tools.py
EXPENSE_TYPES = ("food", "health", "education", "travel", "others")

_types_sql = ", ".join(f"'{t}'" for t in EXPENSE_TYPES)

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS expenses (
    id            INTEGER PRIMARY KEY,
    user_id       TEXT    NOT NULL DEFAULT 'default_user',
    amount        REAL    NOT NULL CHECK (amount > 0),
    currency      TEXT    NOT NULL,
    expense_type  TEXT    NOT NULL CHECK (expense_type IN ({_types_sql})),
    note          TEXT    NOT NULL DEFAULT '',
    created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


@contextmanager
def get_conn():
    """Short-lived connection: commit on success, rollback on error, always close."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows act like dicts: row["amount"]
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise  # here raise is used so that the original exception is propagated after rollback
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)


def add_expense(
    user_id: str, amount: float, currency: str, expense_type: str, note: str = ""
) -> int:
    """Insert one expense and return its new id. Raises ValueError on bad input."""
    if amount <= 0:
        raise ValueError(f"amount must be positive, got {amount}")
    if len(currency) != 3 or not currency.isalpha():
        raise ValueError(
            f"currency must be a 3-letter code like USD or INR, got {currency!r}"
        )
    if expense_type not in EXPENSE_TYPES:
        raise ValueError(
            f"expense_type must be one of {EXPENSE_TYPES}, got {expense_type!r}"
        )

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO expenses (user_id, amount, currency, expense_type, note) VALUES (?, ?, ?, ?,?)",
            (user_id, amount, currency.upper(), expense_type, note),
        )
        return cur.lastrowid


def list_expenses(user_id:str,limit: int = 10, expense_type: str | None = None) -> list[dict]:
    query = "SELECT id, amount, currency, expense_type, note, created_at FROM expenses where user_id = ?",(user_id)
    params: list = []
    if expense_type:
        query += " WHERE expense_type = ?"
        params.append(expense_type)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    with get_conn() as conn:
        return [dict(r) for r in conn.execute(query, params).fetchall()]


def totals() -> list[dict]:
    """Total spent per (expense_type, currency)."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT expense_type, currency, ROUND(SUM(amount), 2) AS total "
            "FROM expenses GROUP BY expense_type, currency ORDER BY expense_type"
        ).fetchall()
        return [dict(r) for r in rows]


def delete_expense(expense_id: int) -> bool:
    with get_conn() as conn:
        return (
            conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,)).rowcount
            == 1
        )


init_db()  # CREATE TABLE IF NOT EXISTS -> safe to run on every import
