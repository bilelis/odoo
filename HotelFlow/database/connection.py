"""SQLite database connection, transaction, and initialization helpers for HotelFlow."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

DATABASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = DATABASE_DIR / "hotelflow.db"
SCHEMA_PATH = DATABASE_DIR / "database.sql"


def _resolve_db_target(db_path: Path | str | None) -> str:
    """Resolve the SQLite database path and create parent folders if needed."""
    if db_path is None:
        target_path = DEFAULT_DB_PATH
        target_path.parent.mkdir(parents=True, exist_ok=True)
        return str(target_path)

    if isinstance(db_path, str) and db_path == ":memory:":
        return db_path

    target_path = Path(db_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    return str(target_path)


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys enabled and row factory set."""
    target = _resolve_db_target(db_path)
    conn = sqlite3.connect(target, timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


@contextmanager
def transaction(
    db_path: Path | str | None = None,
    *,
    immediate: bool = True,
) -> Iterator[sqlite3.Connection]:
    """Provide a transactional SQLite connection that commits or rolls back safely.

    Args:
        db_path: Optional path to a SQLite database file (defaults to hotelflow.db).
        immediate: When True, opens a BEGIN IMMEDIATE write transaction to prevent
            concurrent conflicting reads before writes.
    """
    conn = get_connection(db_path)
    try:
        if immediate:
            conn.execute("BEGIN IMMEDIATE;")
        else:
            conn.execute("BEGIN;")
        yield conn
        conn.commit()
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database(
    db_path: Path | str | None = None,
    schema_path: Path | str | None = None,
) -> Path | str:
    """Create database tables and indexes from the SQL schema file."""
    schema_file = Path(schema_path) if schema_path is not None else SCHEMA_PATH
    if not schema_file.is_file():
        raise FileNotFoundError(f"Schema file not found: {schema_file}")

    sql_script = schema_file.read_text(encoding="utf-8")
    target = _resolve_db_target(db_path)

    conn = get_connection(target)
    try:
        conn.executescript(sql_script)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.commit()
    finally:
        conn.close()

    return target if target == ":memory:" else Path(target)


def verify_database(db_path: Path | str | None = None) -> dict[str, object]:
    """Inspect initialized tables, indexes, and foreign key enforcement status."""
    conn = get_connection(db_path)
    try:
        fk_row = conn.execute("PRAGMA foreign_keys;").fetchone()
        tables = [
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name;"
            ).fetchall()
        ]
        indexes = [
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'index' AND name NOT LIKE 'sqlite_autoindex_%' "
                "ORDER BY name;"
            ).fetchall()
        ]
        return {
            "foreign_keys_enabled": bool(fk_row[0]) if fk_row else False,
            "tables": tables,
            "indexes": indexes,
        }
    finally:
        conn.close()


if __name__ == "__main__":
    initialized_target = initialize_database()
    report = verify_database(initialized_target)
    print(f"Database initialized: {initialized_target}")
    print(f"Foreign keys enabled: {report['foreign_keys_enabled']}")
    print(f"Tables: {', '.join(report['tables'])}")
    print(f"Indexes: {', '.join(report['indexes'])}")
