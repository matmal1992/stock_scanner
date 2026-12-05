import logging
import re
from typing import Optional
from urllib.parse import urljoin

from playwright.sync_api import Locator
from PySide6.QtCore import QObject

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.gpw.gpw_config import skip_entry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class PAPPressScraper(QObject):
    BASE_URL = "https://biznes.pap.pl/kategoria/firmy"
    page_load_timeout: float = 15_000

    def __init__(self) -> None:
        super().__init__()
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji PAP press scraper")
        self.session.start(self.BASE_URL, headless=True)

    def close(self) -> None:
        self.session.close()

    def refresh_page(self) -> None:
        self.session.page.goto(
            self.BASE_URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

    def scrape_entries(self) -> list[NewsEntry]:
        items = self.session.page.locator("ul.newsList li.news")
        results: list[NewsEntry] = []

        for i in range(items.count()):
            try:
                entry = self._parse_item(items.nth(i))

                if entry is not None:
                    results.append(entry)

            except Exception as exc:
                logger.exception("PAP: błąd parsowania wpisu %s: %s", i, exc)

        return results

    def _parse_item(self, item: Locator) -> Optional[NewsEntry]:
        link_locator = item.locator("a:has(h3.title)").first
        link = link_locator.get_attribute("href")
        if not link:
            return None

        title_locator = link_locator.locator("h3.title")
        title = title_locator.inner_text().strip()
        if not title or skip_entry(title):
            return None

        date_text = item.locator("div.info div.date").first.inner_text().strip()
        published = self._extract_date(date_text)
        if not published:
            logger.warning("PAP: nie udało się odczytać daty publikacji: %s", date_text)
            return None

        abs_url = urljoin(self.BASE_URL, link)

        return {
            "id": 0,
            "title": title,
            "link": abs_url,
            "published": published,
            "source_type": "PAP Press",
            "ticker": "pap press",
            "llm": "pending",
            "justification": "-",
            "content": None,
        }

    @staticmethod
    def _extract_date(text: str) -> str:
        match = re.search(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}", text)
        return match.group(0) if match else ""
