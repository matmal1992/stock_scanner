from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from threading import Lock

from src.stock_scanner.core.paths import get_paths


class StockFields(StrEnum):
    llm_loop = "LLM loop"
    pending = "Pending"
    last_processed = "Last processed"


class EspiFields(StrEnum):
    list_scraper = "List scraper"
    entry_scraper = "Entry scraper"
    entry_last_scrape = "Last content scrape"


class DaxFields(StrEnum):
    list_scraper = "List scraper"
    entry_scraper = "Entry scraper"
    last_entry_scrape = "Last content scrape"


class HeadlineFields(StrEnum):
    tech_list_scraper = "Tech list scraper"
    translator = "Translator"
    llm_loop = "LLM"
    pending = "Pending"
    last_processed = "Last processed"


@dataclass(frozen=True)
class WorkerGroups:
    stock: str = "Stock"
    espi: str = "ESPI"
    dax: str = "DAX"
    headlines: str = "Headlines"


class WorkerStatus:
    paths = get_paths()

    FIELD_ORDER: dict[str, list[str]] = {
        WorkerGroups.stock: list(StockFields),
        WorkerGroups.espi: list(EspiFields),
        WorkerGroups.dax: list(DaxFields),
        WorkerGroups.headlines: list(HeadlineFields),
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
    def format_message(cls) -> str:
        statuses = cls.snapshot()
        sections = []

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
        image_path = cls.paths.assets_dir / "input_icon.png"

        try:
            with open(image_path, "rb") as f:
                image_bytes = f.read()
        except Exception:
            return b""

        return image_bytes
