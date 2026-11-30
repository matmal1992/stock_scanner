import logging
import re
from typing import Optional

from playwright.sync_api import Locator
from PySide6.QtCore import QObject

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.gpw.gpw_config import skip_entry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class GPWListScraper(QObject):
    BASE_URL = "https://espiebi.pap.pl/"
    page_load_timeout: float = 15_000

    def __init__(self) -> None:
        super().__init__()
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji GPW ESPI scraper")
        self.session.start(self.BASE_URL, headless=True)

    def close(self) -> None:
        self.session.close()

    def click_refresh_btn(self) -> None:
        refresh_button = self.session.page.locator("#refreshHomeId a.refreshButton")
        try:
            refresh_button.wait_for(state="visible", timeout=self.page_load_timeout)
            refresh_button.click()
        except Exception:
            logger.exception("PAP: Nie udało się znaleźć lub kliknąć przycisku Refresh")
            self._log_page_diagnostics()
            raise

    def refresh_page(self) -> None:
        self.session.page.goto(
            self.BASE_URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

    def scrape_entries(self) -> list[NewsEntry]:
        day_blocks = self.session.page.locator(".view-report-listing div.day")

        results: list[NewsEntry] = []

        for d in range(day_blocks.count()):
            day_block = day_blocks.nth(d)

            date_str = day_block.locator("h3").first.inner_text().strip()

            items = day_block.locator("ul.newsList li.news")

            for i in range(items.count()):
                try:
                    entry = self._parse_item(items.nth(i), date_str)

                    if entry is not None:
                        results.append(entry)

                except Exception as exc:
                    logger.exception(f"PAP: błąd parsowania wpisu {i}: {exc}")

        return results

    def _parse_item(self, item: Locator, date_str: str) -> Optional[NewsEntry]:
        link_locator = item.locator("a.link")

        title = link_locator.inner_text().strip()
        is_skipped = skip_entry(title)
        if is_skipped:
            return None

        link = link_locator.get_attribute("href")
        if not link:
            return None

        hour_str = item.locator("div.hour").first.inner_text().strip()
        abs_url = self._absolute_url(link)

        return {
            "id": 0,
            "title": title,
            "link": abs_url,
            "published": f"{date_str} {hour_str}",
            "source_type": "GPW",
            "ticker": self._extract_ticker(title),
            "llm": "pending",
            "justification": "-",
            "content": None,
        }

    @staticmethod
    def _extract_ticker(title: str) -> Optional[str]:
        if " - " not in title:
            return None

        ticker = title.split(" - ", 1)[0].strip()

        return ticker or None

    @staticmethod
    def _absolute_url(link: str) -> str:
        if link.startswith(("http://", "https://")):
            return link

        if link.startswith("//"):
            return "https:" + link

        if link.startswith("/"):
            return "https://espiebi.pap.pl" + link

        return link

    @staticmethod
    def _extract_date(text: str) -> str:
        match = re.search(r"\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}", text)

        if match:
            return match.group(0)

        return ""

    def _log_page_diagnostics(self) -> None:
        page = self.session.page

        logger.error("========== PAGE DIAGNOSTICS ==========")
        logger.error("URL: %s", page.url)

        try:
            logger.error("TITLE: %s", page.title())
        except Exception:
            logger.exception("Nie udało się pobrać tytułu strony")

        try:
            html = page.content()
            logger.error("PAGE HTML:\n%s", html)
        except Exception:
            logger.exception("Nie udało się pobrać HTML")

        for index, frame in enumerate(page.frames):
            logger.error("FRAME [%s]: name=%s, url=%s", index, frame.name, frame.url)

            try:
                elements = frame.locator(
                    "input, button, a, select, textarea, " '[role="button"], [role="checkbox"]'
                ).evaluate_all("""
                    elements => elements.map(el => ({
                        tag: el.tagName,
                        type: el.getAttribute('type'),
                        role: el.getAttribute('role'),
                        id: el.id,
                        name: el.getAttribute('name'),
                        class: el.className,
                        ariaLabel: el.getAttribute('aria-label'),
                        text: (el.innerText || el.value || '').trim().slice(0, 300),
                        href: el.getAttribute('href'),
                        disabled: el.disabled,
                        visible: !!(el.offsetWidth || el.offsetHeight)
                    }))
                """)

                logger.error("FRAME [%s] INTERACTIVE ELEMENTS:\n%s", index, elements)

            except Exception:
                logger.exception("Nie udało się odczytać elementów frame [%s]", index)

        logger.error("========== END PAGE DIAGNOSTICS ==========")
