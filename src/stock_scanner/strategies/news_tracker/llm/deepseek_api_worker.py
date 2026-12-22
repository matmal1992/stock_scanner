import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.llm.deepseek_api import send_stock_prompt
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class DeepseekApiWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self.entry_repo = entry_repo
        super().__init__(None, "LLM API")

    def run(self) -> None:
        logger.info("LLM API worker started")

        try:
            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                number_of_pending = self.entry_repo.get_valid_pending_number()
                WorkerStatus.update("LLM Api", "Loop")
                WorkerStatus.update("LLM Api", "Pending", str(number_of_pending))

                try:
                    pending = self.entry_repo.get_valid_pending(limit=1)

                    if not pending:
                        continue

                    entry = pending[0]
                    if entry["content"] is None:
                        logger.error(f"LLM API got no content to process for entry id:{entry['id']}.")
                        continue

                    response = send_stock_prompt(entry["content"])
                    if response is None:
                        logger.error(f"LLM API returned NONE as response for entry id:{entry['id']}")
                        continue

                    self.entry_repo.update_llm(entry["id"], response)

                    entry["llm"] = response["forecast"]
                    entry["justification"] = response["justification"]

                    TelegramBot.send_alert(entry)
                    WorkerStatus.update("LLM API", "Last processed")

                except Exception as exc:
                    logger.exception("LLM API prompter exception: %s", exc)
                    continue

        except Exception as exc:
            logger.exception("LLM API worker exception: %s", exc)

        finally:
            logger.info("Closing LLM API worker...")
