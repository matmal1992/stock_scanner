import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.translator.google_translator import GoogleTranslator
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class ContentTranslatorWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session: GoogleTranslator = GoogleTranslator()
        self.entry_repo = entry_repo
        super().__init__(self._session, "Content translator")

    def run(self) -> None:
        logger.info("Content translator worker started")

        try:
            self._session.start()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                WorkerStatus.update("Translator", "Content Loop")

                pending = self.entry_repo.get_content_to_translate(limit=1)

                if not pending:
                    continue

                entry = pending[0]

                if not entry["content"]:
                    continue

                content_tr = self._session.translate(entry["content"])
                self.entry_repo.update_content_pl(entry["id"], content_tr)
                entry["content_pl"] = content_tr
                TelegramBot.send_alert(entry)
                self._session.refresh_page()

        except Exception as exc:
            self._handle_error("Title translator worker exception:", str(exc))
            self._session.refresh_page()

        finally:
            logger.info("Closing Conten translator session...")
            self._session.close()

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self._session.session.page.screenshot(full_page=True)
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self._session.refresh_page()
