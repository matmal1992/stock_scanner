import logging
import re

from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class PAPEntryScraper:
    BASE_URL = "https://biznes.pap.pl/kategoria/firmy"
    page_load_timeout: float = 15_000

    def __init__(self) -> None:
        self.session = PlaywrightSession()

    def start(self) -> None:
        logger.info("Start sesji PAP entry content scraper")
        self.session.start(self.BASE_URL, headless=True)

    def close(self) -> None:
        self.session.close()

    def refresh(self) -> None:
        self.session.page.goto(
            self.BASE_URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

    def scrape_content(self, url: str) -> str:
        page = self.session.page
        page.goto(url, timeout=self.page_load_timeout, wait_until="domcontentloaded")

        try:
            content_locator = page.locator("article#article .articleInnerWrapper")
            content_locator.wait_for(state="attached", timeout=5_000)

            content = content_locator.evaluate("""
                wrapper => {
                    const clone = wrapper.cloneNode(true);

                    // Usuń reklamy i elementy techniczne.
                    clone.querySelectorAll(
                        '.advertisement-block, script, style, noscript'
                    ).forEach(element => element.remove());

                    return clone.innerText;
                }
            """)

            content = content.replace("\\xa0", " ").strip()
            content = re.sub(r"[ \\t]+", " ", content)
            content = re.sub(r"\\n{3,}", "\\n\\n", content)

            if not content:
                logger.warning("PAP: Nie znaleziono treści artykułu: %s", page.url)
                return "invalid"

            return content

        except Exception:
            logger.exception("PAP: Błąd ekstrakcji treści raportu: %s", page.url)
            return "invalid"
