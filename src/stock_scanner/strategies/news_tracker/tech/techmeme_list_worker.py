import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.tech.techmeme_scraper import TechMemeScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class TechmemeListWorker(BaseWorker):
    INTERVAL_SECONDS = 5

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session: TechMemeScraper = TechMemeScraper()
        self.entry_repo = entry_repo
        super().__init__(self._session, "Techmeme")

    def run(self) -> None:
        logger.info("Techmeme worker started")

        try:
            self._session.start()
            self._scrape_and_save()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                try:
                    WorkerStatus.update("Techmeme", "List scraper loop")
                    self._scrape_and_save()
                    self._session.refresh_page()
                except Exception as exc:
                    self._handle_error("Techmeme scrape_and_save exception", str(exc))

        except Exception as exc:
            self._handle_error("Techmeme main exception", str(exc))

        finally:
            logger.info("Closing Techmeme session...")
            self._session.close()

    def _scrape_and_save(self) -> None:
        entries = self._session.scrape_entries()

        for entry in entries:
            if self.entry_repo.save(entry):
                TelegramBot.send_alert(entry)

    def stop(self) -> None:
        logger.debug("Stop has been called for Tech list worker")
        self._session.close()
        self._stop_event.set()

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self._session.session.page.screenshot(full_page=True)
        WorkerStatus.update("Techmeme", "List scraper - last error")
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self._session.refresh_page()
