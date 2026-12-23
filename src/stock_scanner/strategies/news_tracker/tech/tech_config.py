import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TechConfig:
    EXCLUDE_KEYWORDS: tuple[str, ...] = (
        "dzień na gpw",
    )

def has_keywords(title: str, keywords: tuple[str, ...]) -> bool:
    title_lower = title.casefold()

    for substring in keywords:
        if substring.casefold() in title_lower:
            return True

    return False


def skip_entry(title: str) -> bool:
    return has_keywords(title, TechConfig.EXCLUDE_KEYWORDS)

