import logging

from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.llm.llm_tech_api import send_tech_prompt
from src.stock_scanner.strategies.news_tracker.llm.prompts import tech_header_analysing_prompt
from src.stock_scanner.workers.base_worker import BaseWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import HeadlineFields, WorkerGroups, WorkerStatus

logger = logging.getLogger(__name__)


class LLMTechWorker(BaseWorker):
    INTERVAL_SECONDS = 1

    def __init__(self, entry_repo: EntryRepository) -> None:
        self.entry_repo = entry_repo
        super().__init__(None, "LLM Tech")

    def run(self) -> None:
        logger.info("LLM Tech worker started")

        try:
            while not self._stop_event.wait(self.INTERVAL_SECONDS):
                number_of_pending = self.entry_repo.get_tech_pending_number()
                WorkerStatus.update(WorkerGroups.headlines, HeadlineFields.llm_loop)
                WorkerStatus.update(WorkerGroups.headlines, HeadlineFields.pending, str(number_of_pending))

                try:
                    pending = self.entry_repo.get_tech_pending(limit=1)

                    if not pending:
                        continue

                    entry = pending[0]
                    if entry["title"] is None:
                        logger.error(f"LLM Tech got no headline to process for entry id:{entry['id']}.")
                        continue

                    response = send_tech_prompt(entry["title"], tech_header_analysing_prompt)
                    if response is None:
                        logger.error(f"LLM Tech returned NONE as response for entry id:{entry['id']}")
                        continue

                    self.entry_repo.update_tech(entry["id"], response)

                    entry["company"] = response["company"]
                    entry["sector"] = response["sector"]
                    entry["company_forecast"] = response["company_forecast"]
                    entry["sector_forecast"] = response["sector_forecast"]
                    entry["justification"] = response["justification"]

                    TelegramBot.send_alert(entry)
                    WorkerStatus.update(WorkerGroups.headlines, HeadlineFields.last_processed)

                except Exception as exc:
                    logger.exception("LLM Tech prompter exception: %s", exc)
                    continue

        except Exception as exc:
            logger.exception("LLM Tech worker exception: %s", exc)

        finally:
            logger.info("Closing LLM Tech worker...")
