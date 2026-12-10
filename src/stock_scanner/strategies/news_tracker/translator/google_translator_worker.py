import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.translator.google_translator import GoogleTranslator
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class GoogleTranslatorWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self._session = GoogleTranslator()
        self.entry_repo = entry_repo
        super().__init__(self._session, "TR")

    def run(self) -> None:
        logger.info("Translator worker started")

        try:
            self._session.start()

            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                WorkerStatus.update("TR", "Loop")

                try:
                    pending = self.entry_repo.get_valid_pending(limit=1)

                    if not pending:
                        continue

                    entry = pending[0]
                    response = self._session.process_entry(entry)
                    if response is None:
                        self._session.refresh()
                        continue

                    self.entry_repo.update_llm(entry["id"], response)

                    entry["llm"] = response["forecast"]
                    entry["justification"] = response["justification"]

                    TelegramBot.send_alert(entry)
                    WorkerStatus.update("LLM", "Last processed")
                    self._session.refresh()

                except Exception as exc:
                    logger.exception("LLM prompter exception: %s", exc)
                    try:
                        self._session.refresh()
                    except Exception:
                        logger.exception("Nie udało się odświeżyć LLM po błędzie")
                    continue

        except Exception as exc:
            logger.exception("LLM worker exception: %s", exc)
            self._session.refresh()

        finally:
            logger.info("Closing LLM session...")
            self._session.close()
