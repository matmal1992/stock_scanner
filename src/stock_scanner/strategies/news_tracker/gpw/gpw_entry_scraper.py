import logging
import re

from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession

logger = logging.getLogger(__name__)


class GPWEntryScraper:
    BASE_URL = "https://espiebi.pap.pl/"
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
            page.get_by_text("Treść raportu:", exact=True).first.wait_for(state="attached", timeout=5_000)

            content = page.locator(".arkusz").evaluate_all("""
                sections => {
                    const normalize = text =>
                        text.replace(/\\s+/g, ' ').trim();

                    for (const section of sections) {
                        const rows = Array.from(
                            section.querySelectorAll('tr')
                        );

                        const labelIndex = rows.findIndex(row =>
                            Array.from(row.cells).some(cell =>
                                normalize(cell.innerText)
                                    .replace(/:$/, '') === 'Treść raportu'
                            )
                        );

                        if (labelIndex === -1) {
                            continue;
                        }

                        // Znajdź pierwszy niepusty wiersz
                        // bezpośrednio pod etykietą.
                        for (const row of rows.slice(labelIndex + 1)) {
                            const cells = Array.from(row.cells);

                            const texts = cells
                                .map(cell => cell.innerText.trim())
                                .filter(Boolean);

                            if (texts.length > 0) {
                                return texts.join('\\n');
                            }
                        }
                    }

                    return null;
                }
            """)

            if not content:
                logger.warning("PAP: Nie znaleziono właściwej treści raportu: %s", page.url)
                return "Nagłówek Treść raportu nie znaleziony"

            # Podział na akapity i usuń nadmiarowe odstępy.
            content = content.replace("\xa0", " ").strip()
            content = re.sub(r"[ \t]+", " ", content)
            content = re.sub(r"\n{3,}", "\n\n", content)

            return content

        except Exception:
            logger.exception("PAP: Błąd ekstrakcji treści raportu: %s", page.url)
            return "Report content scraper exception"
