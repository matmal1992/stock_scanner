import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.translator.google_translator import GoogleTranslator
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import HeadlineFields, WorkerGroups, WorkerStatus

logger = logging.getLogger(__name__)


class TitleTranslatorWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session: GoogleTranslator = GoogleTranslator()
        self.entry_repo = entry_repo
        super().__init__(self._session, "Title tr")

    def run(self) -> None:
        logger.info("Title tr worker started")

        try:
            self._session.start()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                WorkerStatus.update(WorkerGroups.headlines, HeadlineFields.translator)

                pending = self.entry_repo.get_titles_to_translate(limit=1)

                if not pending:
                    continue

                entry = pending[0]
                title_tr = self._session.translate(entry["title"])

                self.entry_repo.update_title_pl(entry["id"], title_tr)
                entry["title_pl"] = title_tr

                if entry["source_type"] == "TechMeme":
                    TelegramBot.send_alert(entry)

                self._session.refresh_page()

        except Exception as exc:
            self._handle_error("Title tr worker exception:", str(exc))
            self._session.refresh_page()

        finally:
            logger.info("Closing TR session...")
            self._session.close()

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self._session.session.page.screenshot(full_page=True)
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self._session.refresh_page()
