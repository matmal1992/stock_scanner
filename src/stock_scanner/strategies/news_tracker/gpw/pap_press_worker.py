import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.gpw.pap_press_scraper import PAPPressScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class PAPPressWorker(BaseWorker):
    INTERVAL_SECONDS = 10

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session = PAPPressScraper()
        self.entry_repo = entry_repo
        super().__init__(self._session, "PAP Press")

    def run(self) -> None:
        logger.info("PAP Press worker started")

        try:
            self._session.start()
            self._scrape_and_save()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                try:
                    WorkerStatus.update("GPW", "PAP Press loop")
                    self._scrape_and_save()
                    self._session.refresh_page()
                except Exception as exc:
                    self._handle_error("PAP Press while loop exception", str(exc))
                    continue

        except Exception as exc:
            self._handle_error("PAP Press main exception", str(exc))

        finally:
            logger.info("Closing PAP Press session...")
            self._session.close()

    def _scrape_and_save(self) -> None:
        entries = self._session.scrape_entries()
        new_entries = 0

        for entry in entries:
            try:
                if self.entry_repo.save(entry):
                    TelegramBot.send_alert(entry)
                    new_entries += 1

            except Exception as exc:
                logger.error(f"PAP Press: Błąd zapisu: {exc}")

    def stop(self) -> None:
        self._session.close()
        self._stop_event.set()

    def _handle_error(self, message: str, full_log: str) -> None:
        try:
            screenshot = self._session.session.page.screenshot(full_page=True)
            WorkerStatus.update("GPW", "PAP Press - last error")
            WorkerStatus.update_error_status(message, full_log, screenshot)
            logger.error(message + "\n" + full_log)
            self._session.refresh_page()
        except Exception as exc:
            logger.exception("PAP Press list scraper error handling exception: %s", str(exc))
            self._session.refresh_page()
