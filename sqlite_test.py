import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "test.db"

USERS_DATA = [
    ("John", "Data Science", "A", 90),
    ("Vinicius", "Data Science", "B", 100),
    ("Rafael", "Data Science", "C", 80),
    ("Jimmy", "DevOps", "A", 90),
    ("Jacob", "DevOps", "B", 60),
]


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Create (and if necessary, initialise) an SQLite connection."""
    # Ensure the data directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Connect to the (possibly new) database file
    conn = sqlite3.connect(db_path)

    # Return each row as a dictionary-like object for easier printing
    conn.row_factory = sqlite3.Row
    return conn


def create_table(conn: sqlite3.Connection) -> None:
    """(Re)create the users table, dropping any existing one to avoid schema mismatch during iteration/refactoring."""
    conn.execute("DROP TABLE IF EXISTS users")

    conn.execute(
        """
        CREATE TABLE users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            class    TEXT,
            section  TEXT,
            marks    INTEGER
        )
        """
    )


def insert_users(conn: sqlite3.Connection, users: list[tuple[str, str, str, int]]) -> None:
    """Insert multiple users into the database in one batch."""
    conn.executemany(
        "INSERT INTO users (name, class, section, marks) VALUES (?, ?, ?, ?)",
        users,
    )


def list_users(conn: sqlite3.Connection) -> None:
    """Print all rows from the users table."""
    for row in conn.execute("SELECT * FROM users"):
        # row is a sqlite3.Row thanks to row_factory – convert to dict for pretty printing
        print(dict(row))


def main() -> None:
    with get_connection() as conn:
        create_table(conn)
        insert_users(conn, USERS_DATA)
        print("Inserted data successfully\n")
        list_users(conn)


if __name__ == "__main__":
    main()
