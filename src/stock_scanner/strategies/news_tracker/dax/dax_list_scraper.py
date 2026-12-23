import logging
from typing import Optional
from urllib.parse import urljoin

from playwright.sync_api import Locator
from PySide6.QtCore import QObject

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class DaxScraper(QObject):
    BASE_URL = "https://www.eqs-news.com/"
    page_load_timeout: float = 15_000

    ALLOWED_CATEGORIES = {"Ad-hoc", "Corporate", "Media"}

    def __init__(self) -> None:
        super().__init__()
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji DAX scraper")
        self.session.start(self.BASE_URL, headless=True)
        self.handle_cookies()

    def close(self) -> None:
        self.session.close()

    def refresh_page(self) -> None:
        self.session.page.goto(
            self.BASE_URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

    def scrape_entries(self) -> list[NewsEntry]:
        items = self.session.page.locator('a[data-wio="news-feed-list-item"]')

        results: list[NewsEntry] = []

        for i in range(10):
            try:
                entry = self._parse_item(items.nth(i))

                if entry is not None:
                    results.append(entry)

            except Exception as exc:
                logger.exception(f"DAX: błąd parsowania wpisu {i}: {exc}")

        return results

    def _parse_item(self, item: Locator) -> Optional[NewsEntry]:
        if self.should_skip(item):
            return None

        title_locator = item.locator("p.news__heading")
        title = title_locator.inner_text().strip()

        if not title:
            return None

        link = item.get_attribute("href")

        if not link:
            return None

        company_locator = item.locator(".news__company")
        ticker = company_locator.inner_text().strip() if company_locator.count() > 0 else None

        date_locator = item.locator("xpath=preceding-sibling::p[contains(@class, 'news__date')][1]")

        date_str = date_locator.inner_text().strip() if date_locator.count() > 0 else ""

        hour_locator = item.locator(".news__time")

        hour_str = hour_locator.inner_text().strip() if hour_locator.count() > 0 else ""

        published = f"{date_str} {hour_str}".strip()

        abs_url = urljoin(self.BASE_URL, link)

        return {
            "id": 0,
            "source_type": "DAX",
            "ticker": ticker,
            "title": title,
            "link": abs_url,
            "published": published,
            "company_forecast": "pending",
            "sector_forecast": "pending",
            "justification": "-",
            "content": None,
            "summary": None,
            "title_pl": None,
            "content_pl": None,
        }

    def should_skip(self, item: Locator) -> bool:
        category = item.get_attribute("data-news-category") or ""
        return category not in self.ALLOWED_CATEGORIES

    def handle_cookies(self) -> None:
        page = self.session.page
        disagree_button = page.locator("#didomi-notice-disagree-button")

        try:
            disagree_button.wait_for(state="visible", timeout=5_000)
            disagree_button.click()
            logger.info("DAX: Cookies obsłużony na stronie dax list")
            disagree_button.wait_for(state="hidden", timeout=5_000)

        except Exception:
            logger.info("DAX: Cookies banner not displayed")
