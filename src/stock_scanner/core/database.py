import logging
import sqlite3

from src.stock_scanner.core.paths import get_paths

logger = logging.getLogger(__name__)


class Database:
    def __init__(self) -> None:
        paths = get_paths()
        self.db_path = paths.root_dir / "data" / "database.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, timeout=10)

    def init_db(self) -> None:
        with self.connect() as conn:
            cur = conn.cursor()

            cur.execute("""
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_type TEXT,
                company TEXT,
                sector TEXT,
                title TEXT,
                title_pl TEXT,
                content TEXT,
                link TEXT UNIQUE,
                published TEXT,
                company_forecast TEXT DEFAULT 'pending',
                sector_forecast TEXT DEFAULT 'pending',
                justification TEXT DEFAULT '-'
            )
            """)

            cur.execute("""
            CREATE TABLE IF NOT EXISTS tracked_tickers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker_symbol TEXT NOT NULL UNIQUE,
                ticker_name TEXT NOT NULL UNIQUE,
                sources TEXT NOT NULL,
                created_at TEXT
            )
            """)
