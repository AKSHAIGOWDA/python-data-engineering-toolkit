"""Context-managed database connector with batch upsert support."""

import sqlite3
from typing import Any, Dict, List


class DatabaseConnector:
    """Lightweight SQLite connector with batch upsert (SQLAlchemy-compatible interface)."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def __enter__(self) -> "DatabaseConnector":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def execute(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        if cur.description:
            return [dict(r) for r in cur.fetchall()]
        return []

    def upsert_batch(self, table: str, primary_key: str, records: List[Dict[str, Any]]) -> int:
        if not records:
            return 0
        cols = list(records[0].keys())
        col_defs = ", ".join(f"{c} TEXT PRIMARY KEY" if c == primary_key else f"{c} TEXT" for c in cols)
        self.conn.execute(f"CREATE TABLE IF NOT EXISTS {table} ({col_defs})")
        placeholders = ", ".join("?" for _ in cols)
        cols_sql = ", ".join(cols)
        values = [[str(r[c]) for c in cols] for r in records]
        self.conn.executemany(
            f"INSERT OR REPLACE INTO {table} ({cols_sql}) VALUES ({placeholders})",
            values,
        )
        self.conn.commit()
        return len(records)

    def close(self) -> None:
        self.conn.close()
