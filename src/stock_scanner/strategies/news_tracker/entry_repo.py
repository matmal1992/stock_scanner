import logging
from typing import Any, TypedDict

from PySide6.QtCore import QObject, Signal

from src.stock_scanner.core.database import Database

logger = logging.getLogger(__name__)


class NewsEntry(TypedDict):
    id: int
    title: str
    link: str
    published: str | None
    source_type: str
    ticker: str | None
    llm: str
    justification: str
    content: str | None
    summary: str | None
    title_pl: str | None
    content_pl: str | None


class LLMResponse(TypedDict):
    forecast: str
    justification: str


class EntryRepository(QObject):
    changed = Signal()

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def save(self, entry: NewsEntry) -> bool:
        try:
            with self.db.connect() as conn:
                cursor = conn.execute(
                    """
                    INSERT OR IGNORE INTO entries (
                        source_type, ticker, title, link, published, llm, 
                        justification, content, summary, title_pl, content_pl
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entry["source_type"],
                        entry["ticker"],
                        entry["title"],
                        entry["link"],
                        entry["published"],
                        entry["llm"],
                        entry["justification"],
                        entry["content"],
                        entry["summary"],
                        entry["title_pl"],
                        entry["content_pl"],
                    ),
                )
                if cursor.rowcount > 0:
                    self.changed.emit()
                    return True

                return False

        except Exception:
            logger.exception("Save failed")
            return False

    def get_all_entries(self) -> list[NewsEntry]:
        with self.db.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT id, title, link, published, source_type, ticker, llm, 
                    justification, content, summary, title_pl, content_pl
                FROM entries
                ORDER BY published DESC
                """
            )
            rows = cur.fetchall()

        return [self._to_dict(r) for r in rows]

    def update_llm(self, entry_id: int, response: LLMResponse) -> bool:
        forecast = response["forecast"]
        justification = response["justification"]

        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET 
                        llm = ?,
                        justification = ?
                    WHERE id = ?
                    """,
                    (
                        forecast,
                        justification,
                        entry_id,
                    ),
                )
                if cur.rowcount > 0:
                    self.changed.emit()
                    return True

                return False

        except Exception:
            logger.exception("DB ERROR podczas aktualizacji LLM dla entry %s", entry_id)
            return False

    def _to_dict(self, row: list[Any]) -> NewsEntry:
        return {
            "id": row[0],
            "title": row[1],
            "link": row[2],
            "published": row[3],
            "source_type": row[4],
            "ticker": row[5],
            "llm": row[6],
            "justification": row[7],
            "content": row[8],
            "summary": row[9],
            "title_pl": row[10],
            "content_pl": row[11],
        }

    def get_valid_pending_number(self) -> int:
        with self.db.connect() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM entries
                WHERE llm = ?
                AND content IS NOT NULL
                AND content != ?
                """,
                ("pending", "invalid"),
            )
            return cursor.fetchone()[0]

    def update_content(self, entry_id: int, content: str, summary: str | None) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET content = ?,
                        summary = ?
                    WHERE id = ?
                    """,
                    (content, summary, entry_id),
                )

            if cur.rowcount > 0:
                self.changed.emit()
                return True

            return False

        except Exception:
            logger.exception(
                "DB ERROR podczas aktualizacji content dla entry %s",
                entry_id,
            )
            return False

    def update_title_pl(self, entry_id: int, title_pl: str) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET title_pl = ?
                    WHERE id = ?
                    """,
                    (title_pl, entry_id),
                )

            if cur.rowcount > 0:
                self.changed.emit()
                return True

            return False

        except Exception:
            logger.exception(
                "DB ERROR podczas aktualizacji content dla entry %s",
                entry_id,
            )
            return False

    def update_content_pl(self, entry_id: int, content_pl: str) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET content_pl = ?
                    WHERE id = ?
                    """,
                    (content_pl, entry_id),
                )

            if cur.rowcount > 0:
                self.changed.emit()
                return True

            return False

        except Exception:
            logger.exception(
                "DB ERROR podczas aktualizacji content dla entry %s",
                entry_id,
            )
            return False

    def get_entries_without_content(self, source_type: str, limit: int = 10) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, link, published, source_type,
                    ticker, llm, justification, content, summary, title_pl, content_pl
                FROM entries
                WHERE content IS NULL AND source_type = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (
                    source_type,
                    limit,
                ),
            ).fetchall()

        return [self._to_dict(row) for row in rows]

    def get_titles_to_translate(self, limit: int) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, link, published, source_type,
                    ticker, llm, justification, content, summary, title_pl, content_pl
                FROM entries
                WHERE title_pl IS NULL
                ORDER BY id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [self._to_dict(row) for row in rows]

    def get_content_to_translate(self, limit: int) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, link, published, source_type,
                    ticker, llm, justification, content, summary, title_pl, content_pl
                FROM entries
                WHERE content_pl IS NULL AND source_type = "DAX" AND content IS NOT NULL
                ORDER BY id ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [self._to_dict(row) for row in rows]

    def get_entries_without_summary(self, source_type: str, limit: int = 10) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, title, link, published, source_type,
                    ticker, llm, justification, content, summary, title_pl, content_pl
                FROM entries
                WHERE summary IS NULL AND source_type = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                (
                    source_type,
                    limit,
                ),
            ).fetchall()

        return [self._to_dict(row) for row in rows]

    def get_valid_pending(self, limit: int = 10) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    id,
                    title,
                    link,
                    published,
                    source_type,
                    ticker,
                    llm,
                    justification,
                    content,
                    summary,
                    title_pl,
                    content_pl
                FROM entries
                WHERE llm = ?
                AND content IS NOT NULL
                AND content != ?
                AND source_type IS "ESPI"
                ORDER BY id ASC
                LIMIT ?
                """,
                ("pending", "invalid", limit),
            ).fetchall()

        return [self._to_dict(row) for row in rows]
