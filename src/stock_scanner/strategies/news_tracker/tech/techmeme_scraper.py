import logging
from typing import Optional
from urllib.parse import urljoin

from playwright.sync_api import Locator
from PySide6.QtCore import QObject

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession
from src.stock_scanner.strategies.news_tracker.tech.tech_config import skip_entry

logger = logging.getLogger(__name__)


class TechMemeScraper(QObject):
    BASE_URL = "https://www.techmeme.com/river"
    page_load_timeout: float = 10_000
    MAX_ENTRIES = 20

    def __init__(self) -> None:
        super().__init__()
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji TechMeme scraper")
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
        items = self.session.page.locator("#river_timeline table tr.ritem")
        results: list[NewsEntry] = []
        count = min(items.count(), self.MAX_ENTRIES)

        total_count = items.count()
        count = min(total_count, self.MAX_ENTRIES)

        logger.info("TechMeme: znaleziono %s wpisów, przetwarzam maksymalnie %s", total_count, count)

        if total_count == 0:
            logger.warning("TechMeme: selektor nie znalazł żadnych wpisów!")

        for i in range(count):
            try:
                entry = self._parse_item(items.nth(i))

                if entry is not None:
                    results.append(entry)

            except Exception as exc:
                logger.exception("TechMeme: błąd parsowania wpisu %s: %s", i, exc)

        return results

    def _parse_item(self, item: Locator) -> Optional[NewsEntry]:
        link_locator = item.locator("td:nth-child(2) > a").last
        link = link_locator.get_attribute("href")
        if not link:
            return None

        title = link_locator.inner_text().strip()
        if not title or skip_entry(title):
            return None

        time_text = item.locator("td").first.inner_text().strip()
        abs_url = urljoin(self.BASE_URL, link)

        return {
            "id": 0,
            "title": title,
            "link": abs_url,
            "published": time_text,
            "source_type": "TechMeme",
            "ticker": "techmeme",
            "llm": "pending",
            "justification": "-",
            "content": title,
            "summary": None,
        }
