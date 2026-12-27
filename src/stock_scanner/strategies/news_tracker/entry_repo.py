import logging
from typing import Any

from PySide6.QtCore import QObject, Signal

from src.stock_scanner.core.database import Database
from src.stock_scanner.core.types import LLMResponse, NewsEntry

logger = logging.getLogger(__name__)

COLUMNS = (
    "source_type",
    "company",
    "sector",
    "title",
    "title_pl",
    "content",
    "link",
    "published",
    "company_forecast",
    "sector_forecast",
    "justification",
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
                        entry["company"],
                        entry["sector"],
                        entry["title"],
                        entry["title_pl"],
                        entry["content"],
                        entry["link"],
                        entry["published"],
                        entry["company_forecast"],
                        entry["sector_forecast"],
                        entry["justification"],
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

    def update_tech(self, entry_id: int, response: LLMResponse) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET 
                        company = ?,
                        sector = ?,
                        company_forecast = ?,
                        sector_forecast = ?,
                        justification = ?
                    WHERE id = ?
                    """,
                    (
                        response["company"],
                        response["sector"],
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
            "company": row[2],
            "sector": row[3],
            "title": row[4],
            "title_pl": row[5],
            "content": row[6],
            "link": row[7],
            "published": row[8],
            "company_forecast": row[9],
            "sector_forecast": row[10],
            "justification": row[11],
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

    def update_content(self, entry_id: int, content: str) -> bool:
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE entries
                    SET content = ?
                    WHERE id = ?
                    """,
                    (content, entry_id),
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
                AND source_type IS "Tech"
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
                AND title_pl IS NOT NULL
                ORDER BY id ASC
                LIMIT ?
                """,
                ("pending", "Tech", limit),
            ).fetchall()

        return [self._to_dict(row) for row in rows]
