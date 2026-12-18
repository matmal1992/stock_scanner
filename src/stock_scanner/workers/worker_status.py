from datetime import datetime
from threading import Lock

from src.stock_scanner.core.paths import get_assets_dir


class WorkerStatus:
    FIELD_ORDER = {
        "LLM": [
            "Pending",
            "Loop",
            "Last processed",
            "Last error",
        ],
        "ESPI": [
            "List scraper loop",
            "Entry scraper loop",
            "List scraper - last error",
            "Entry scraper - last error",
            "Entry scraper - last scrape",
        ],
        "PAP": [
            "List scraper loop",
            "Entry scraper loop",
            "List scraper - last error",
            "Entry scraper - last error",
            "Entry scraper - last scrape",
        ],
        "DAX": [
            "List scraper loop",
            "Entry scraper loop",
            "List scraper - last error",
            "Entry scraper - last error",
            "Entry scraper - last scrape",
        ],
        "Techmeme": [
            "List scraper loop",
            "Entry scraper loop",
            "List scraper - last error",
            "Entry scraper - last error",
            "Entry scraper - last scrape",
        ],
        "Translator": [
            "Title loop",
            "Content Loop",
        ],
    }

    _statuses: dict[str, dict[str, str]] = {}
    _lock = Lock()
    _error_title: str
    _error_screen: bytes
    _full_error_log: str

    @classmethod
    def init(cls) -> None:
        cls._statuses = {group: {field: "-" for field in fields} for group, fields in cls.FIELD_ORDER.items()}
        cls._error_title = "Initial error title"
        cls._error_screen = cls.load_init_icon()
        cls._full_error_log = "Initial full log content"

    @staticmethod
    def _now() -> str:
        return datetime.now().strftime("%H:%M:%S")

    @classmethod
    def update(cls, group: str, field: str, status: str | None = None) -> None:
        if status is None:
            status = cls._now()

        with cls._lock:
            cls._statuses.setdefault(group, {})[field] = status

    @classmethod
    def update_error_status(cls, error_msg: str, full_log: str, screenshot: bytes) -> None:
        cls._error_title = cls._now() + " | " + error_msg
        cls._error_screen = screenshot
        cls._full_error_log = full_log

    @classmethod
    def snapshot(cls) -> dict[str, dict[str, str]]:
        with cls._lock:
            return {group: fields.copy() for group, fields in cls._statuses.items()}

    @classmethod
    def format_message(cls, last_update: str) -> str:
        statuses = cls.snapshot()
        sections = [f"Stock Scanner\nLast update: {last_update}"]

        for group, field_order in cls.FIELD_ORDER.items():
            fields = statuses.get(group, {})

            if not fields:
                continue

            lines = [group]

            for field in field_order:
                if field in fields:
                    lines.append(f"{field}: {fields[field]}")

            for field, value in fields.items():
                if field not in field_order:
                    lines.append(f"{field}: {value}")

            sections.append("\n".join(lines))

        return "\n\n".join(sections)

    @classmethod
    def load_init_icon(cls) -> bytes:
        image_path = get_assets_dir() / "input_icon.png"

        try:
            with open(image_path, "rb") as f:
                image_bytes = f.read()
        except Exception:
            return b""

        return image_bytes
