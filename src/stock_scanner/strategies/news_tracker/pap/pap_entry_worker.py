import logging

from src.stock_scanner.core.summary_maker import create_summary
from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.pap.pap_entry_scraper import PAPEntryScraper
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class PAPEntryWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session = PAPEntryScraper()
        self.entry_repo = entry_repo
        super().__init__(self._session, "PAP entry scraper")

    def run(self) -> None:
        logger.info("PAP entry scraper worker started")

        try:
            self._session.start()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                try:
                    WorkerStatus.update("GPW", "PAP entry scraper loop")
                    entries = self.entry_repo.get_entries_without_content("PAP Press", limit=1)

                    if not entries:
                        continue

                    entry = entries[0]
                    content = self._session.scrape_content(entry["link"])
                    summary = create_summary(content, 2)
                    entry["summary"] = summary

                    self.entry_repo.update_content(entry["id"], content, summary)
                    WorkerStatus.update("GPW", "PAP entry scraper - last scrape")
                    TelegramBot.send_alert(entry)
                except Exception as exc:
                    self._handle_error("PAP entry scraper loop exception", str(exc))

        except Exception as exc:
            self._handle_error("PAP entry scraper exception", str(exc))

        finally:
            logger.info("Closing PAP entry scraper session...")
            self._session.close()

    def _handle_error(self, message: str, full_log: str) -> None:
        try:
            screenshot = self._session.session.page.screenshot(full_page=True)
            WorkerStatus.update("GPW", "PAP entry scraper - last error")
            WorkerStatus.update_error_status(message, full_log, screenshot)
            logger.error(message + "\n" + full_log)
            self._session.refresh()
        except Exception as exc:
            logger.exception("PAP entry scraper error handling exception: %s", str(exc))
            self._session.refresh()
