import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.llm.llm_entry_api import send_prompt
from src.stock_scanner.strategies.news_tracker.llm.prompts import stock_analysing_prompt
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import StockFields, WorkerGroups, WorkerStatus

logger = logging.getLogger(__name__)


class LLMEntryWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self.entry_repo = entry_repo
        super().__init__(None, "LLM Stock")

    def run(self) -> None:
        logger.info("LLM Stock worker started")

        try:
            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                number_of_pending = self.entry_repo.get_stock_pending_number()
                WorkerStatus.update(WorkerGroups.stock, StockFields.llm_loop)
                WorkerStatus.update(WorkerGroups.stock, StockFields.pending, str(number_of_pending))

                try:
                    pending = self.entry_repo.get_stock_entry_pending(limit=1)

                    if not pending:
                        continue

                    entry = pending[0]
                    if entry["content"] is None:
                        logger.error(f"LLM Stock got no content to process for entry id:{entry['id']}.")
                        continue

                    response = send_prompt(entry["content"], stock_analysing_prompt)
                    if response is None:
                        logger.error(f"LLM Stock returned NONE as response for entry id:{entry['id']}")
                        continue

                    self.entry_repo.update_company_forecast(entry["id"], response)

                    entry["company_forecast"] = response["company_forecast"]
                    entry["justification"] = response["justification"]

                    TelegramBot.send_alert(entry)
                    WorkerStatus.update(WorkerGroups.stock, StockFields.last_processed)

                except Exception as exc:
                    logger.exception("LLM Stock prompter exception: %s", exc)
                    continue

        except Exception as exc:
            logger.exception("LLM Stock worker exception: %s", exc)

        finally:
            logger.info("Closing LLM Stock worker...")
