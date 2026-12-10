import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.espi.espi_list_scraper import EspiListScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class EspiListWorker(BaseWorker):
    INTERVAL_SECONDS = 5

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session = EspiListScraper()
        self.entry_repo = entry_repo
        super().__init__(self._session, "GPW")

    def run(self) -> None:
        logger.info("GPW worker started")

        try:
            self._session.start()
            self._scrape_and_save()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                try:
                    WorkerStatus.update("GPW", "List scraper loop")
                    self._session.click_refresh_btn()
                    self._scrape_and_save()
                except Exception as exc:
                    self._handle_error("GPW while loop exception", str(exc))
                    continue

        except Exception as exc:
            self._handle_error("GPW main exception", str(exc))

        finally:
            logger.info("Closing GPW session...")
            self._session.close()

    def _scrape_and_save(self) -> None:
        entries = self._session.scrape_entries()

        for entry in entries:
            try:
                self.entry_repo.save(entry)

            except Exception as exc:
                logger.error(f"GPW: Błąd zapisu: {exc}")

    def stop(self) -> None:
        self._session.close()
        self._stop_event.set()

    def _handle_error(self, message: str, full_log: str) -> None:
        try:
            screenshot = self._session.session.page.screenshot(full_page=True)
            WorkerStatus.update("GPW", "List scraper - last error")
            WorkerStatus.update_error_status(message, full_log, screenshot)
            logger.error(message + "\n" + full_log)
            self._session.refresh_page()
        except Exception as exc:
            logger.exception("GPW list scraper error handling exception: %s", str(exc))
            self._session.refresh_page()
