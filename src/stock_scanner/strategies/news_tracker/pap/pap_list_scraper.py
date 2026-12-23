import logging
from typing import Optional
from urllib.parse import urljoin

from playwright.sync_api import Locator
from PySide6.QtCore import QObject

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.pap.pap_config import skip_entry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class PapListScraper(QObject):
    BASE_URL = "https://biznes.pap.pl/kategoria/firmy"
    page_load_timeout: float = 15_000

    def __init__(self) -> None:
        super().__init__()
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji PAP scraper")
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

        published = item.locator("div.info div.date").first.inner_text().strip()
        abs_url = urljoin(self.BASE_URL, link)

        return {
            "id": 0,
            "source_type": "PAP",
            "ticker": "pap",
            "title": title,
            "link": abs_url,
            "published": published,
            "company_forecast": "pending",
            "sector_forecast": "pending",
            "justification": "-",
            "content": None,
            "summary": None,
            "title_pl": title,
            "content_pl": None,
        }
