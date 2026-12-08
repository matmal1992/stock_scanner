import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.gpw.gpw_list_scraper import GPWListScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class GPWListWorker(BaseWorker):
    INTERVAL_SECONDS = 5

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session = GPWListScraper()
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
        new_entries = 0

        for entry in entries:
            try:
                if self.entry_repo.save(entry):
                    TelegramBot.send_alert(entry)
                    new_entries += 1

            except Exception as exc:
                logger.error(f"GPW: Błąd zapisu: {exc}")

        if new_entries > 0:
            # logger.info(f"GPW: znaleziono {new_entries} komunikatów")
            print(f"GPW: znaleziono {new_entries} komunikatów")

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
