import logging

from src.stock_scanner.core.times_and_dates import gpw_hours
from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.espi.espi_list_scraper import EspiListScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class EspiListWorker(BaseWorker):
    MARKET_INTERVAL_SECONDS = 5
    OFF_MARKET_INTERVAL_SECONDS = 60

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session: EspiListScraper = EspiListScraper()
        self.entry_repo = entry_repo
        super().__init__(self._session, "ESPI")

    def _get_interval(self) -> int:
        return self.MARKET_INTERVAL_SECONDS if gpw_hours() else self.OFF_MARKET_INTERVAL_SECONDS

    def run(self) -> None:
        logger.info("ESPI list worker started")

        try:
            self._session.start()
            self._scrape_and_save()

            while not self._stop_event.wait(self._get_interval()):
                try:
                    WorkerStatus.update("ESPI", "List scraper loop")
                    self._session.click_refresh_btn()
                    self._scrape_and_save()
                except Exception as exc:
                    self._handle_error("ESPI list while loop exception", str(exc))

        except Exception as exc:
            self._handle_error("ESPI list main exception", str(exc))

        finally:
            logger.info("Closing ESPI list session...")
            self._session.close()

    def _scrape_and_save(self) -> None:
        entries = self._session.scrape_entries()

        for entry in entries:
            try:
                self.entry_repo.save(entry)

            except Exception as exc:
                logger.error(f"ESPI list: Błąd zapisu: {exc}")

    def stop(self) -> None:
        self._session.close()
        self._stop_event.set()

    def _handle_error(self, message: str, full_log: str) -> None:
        try:
            screenshot = self._session.session.page.screenshot(full_page=True)
            WorkerStatus.update("ESPI", "List scraper - last error")
            WorkerStatus.update_error_status(message, full_log, screenshot)
            logger.error(message + "\n" + full_log)
            self._session.refresh_page()
        except Exception as exc:
            logger.exception("ESPI list scraper error handling exception: %s", str(exc))
            self._session.refresh_page()
