import logging
from typing import Any

from PySide6.QtCore import QObject, Signal

from src.stock_scanner.core.database import Database
from src.stock_scanner.core.types import LLMResponse, NewsEntry

logger = logging.getLogger(__name__)

COLUMNS = (
    "source_type",
    "ticker",
    "title",
    "link",
    "published",
    "company_forecast",
    "sector_forecast",
    "justification",
    "content",
    "summary",
    "title_pl",
    "content_pl",
)

column_list: str = ", ".join(COLUMNS)
question_marks = ", ".join("?" for _ in COLUMNS)


class EntryRepository(QObject):
    changed = Signal()

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def save(self, entry: NewsEntry) -> bool:
        try:
            with self.db.connect() as conn:
                cursor = conn.execute(
                    f"""
                    INSERT OR IGNORE INTO entries ({column_list})
                    VALUES ({question_marks})
                    """,
                    (
                        entry["source_type"],
                        entry["ticker"],
                        entry["title"],
                        entry["link"],
                        entry["published"],
                        entry["company_forecast"],
                        entry["sector_forecast"],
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
                f"""
                SELECT id, {column_list}
                FROM entries
                ORDER BY published DESC
                """
            )
            rows = cur.fetchall()

        return [self._to_dict(r) for r in rows]

    def update_company_forecast(self, entry_id: int, response: LLMResponse) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET 
                        company_forecast = ?,
                        justification = ?
                    WHERE id = ?
                    """,
                    (
                        response["company_forecast"],
                        response["justification"],
                        entry_id,
                    ),
                )
                if cur.rowcount > 0:
                    self.changed.emit()
                    return True

                return False

        except Exception:
            logger.exception("DB ERROR podczas aktualizacji company_forecast dla entry %s", entry_id)
            return False

    def update_tech_forecast(self, entry_id: int, response: LLMResponse) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET 
                        company_forecast = ?,
                        sector_forecast = ?,
                        justification = ?
                    WHERE id = ?
                    """,
                    (
                        response["company_forecast"],
                        response["sector_forecast"],
                        response["justification"],
                        entry_id,
                    ),
                )
                if cur.rowcount > 0:
                    self.changed.emit()
                    return True

                return False

        except Exception:
            logger.exception("DB ERROR podczas aktualizacji company_forecast dla entry %s", entry_id)
            return False

    def _to_dict(self, row: list[Any]) -> NewsEntry:
        return {
            "id": row[0],
            "source_type": row[1],
            "ticker": row[2],
            "title": row[3],
            "link": row[4],
            "published": row[5],
            "company_forecast": row[6],
            "sector_forecast": row[7],
            "justification": row[8],
            "content": row[9],
            "summary": row[10],
            "title_pl": row[11],
            "content_pl": row[12],
        }

    def get_stock_pending_number(self) -> int:
        with self.db.connect() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM entries
                WHERE company_forecast = ?
                AND content IS NOT NULL
                AND content != ?
                """,
                ("pending", "invalid"),
            )
            return cursor.fetchone()[0]

    def get_tech_pending_number(self) -> int:
        with self.db.connect() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*)
                FROM entries
                WHERE company_forecast = ?
                AND source_type = ?
                """,
                ("pending", "Tech"),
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
                f"""
                SELECT id, {column_list}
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
                f"""
                SELECT id, {column_list}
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
                f"""
                SELECT id, {column_list}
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
                f"""
                SELECT id, {column_list}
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

    def get_stock_entry_pending(self, limit: int = 10) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT id, {column_list}
                FROM entries
                WHERE company_forecast = ?
                AND content IS NOT NULL
                AND content != ?
                AND source_type IS "ESPI"
                ORDER BY id ASC
                LIMIT ?
                """,
                ("pending", "invalid", limit),
            ).fetchall()

        return [self._to_dict(row) for row in rows]

    def get_tech_pending(self, limit: int = 10) -> list[NewsEntry]:
        with self.db.connect() as conn:
            rows = conn.execute(
                f"""
                SELECT id, {column_list}
                FROM entries
                WHERE company_forecast = ?
                AND source_type = ?
                ORDER BY id ASC
                LIMIT ?
                """,
                ("pending", "Tech", limit),
            ).fetchall()

        return [self._to_dict(row) for row in rows]
