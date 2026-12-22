import logging
from typing import Callable

from src.stock_scanner.strategies.news_tracker.dax.dax_entry_worker import DaxEntryWorker
from src.stock_scanner.strategies.news_tracker.dax.dax_list_worker import DAXListWorker
from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.strategies.news_tracker.espi.espi_entry_worker import EspiEntryWorker
from src.stock_scanner.strategies.news_tracker.espi.espi_list_worker import EspiListWorker
from src.stock_scanner.strategies.news_tracker.llm.deepseek_api_worker import DeepseekApiWorker
from src.stock_scanner.strategies.news_tracker.tech.techmeme_list_worker import TechmemeListWorker
from src.stock_scanner.strategies.news_tracker.translator.content_translator_worker import ContentTranslatorWorker
from src.stock_scanner.strategies.news_tracker.translator.title_translator_worker import TitleTranslatorWorker
from src.stock_scanner.workers.telegram import TelegramBot
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class ServiceManager:
    _services: list[Callable[[], None]] = []
    _espi_list_worker: EspiListWorker
    _espi_entry_worker: EspiEntryWorker
    _dax_list_worker: DAXListWorker
    _dax_entry_worker: DaxEntryWorker
    _deepseek_api_worker: DeepseekApiWorker

    _techmeme_worker: TechmemeListWorker
    _content_translator: ContentTranslatorWorker
    _title_translator: TitleTranslatorWorker

    @classmethod
    def init_all(cls, entry_repo: EntryRepository) -> None:
        WorkerStatus.init()
        TelegramBot.init(entry_repo)
        cls._espi_list_worker = EspiListWorker(entry_repo)
        cls._espi_list_worker.start()
        cls._espi_entry_worker = EspiEntryWorker(entry_repo)
        cls._espi_entry_worker.start()
        cls._deepseek_api_worker = DeepseekApiWorker(entry_repo)
        cls._deepseek_api_worker.start()

        # cls._content_translator = ContentTranslatorWorker(entry_repo)
        # cls._content_translator.start()
        # cls._title_translator = TitleTranslatorWorker(entry_repo)
        # cls._title_translator.start()

        # W dax wpisy na początku mają słowa kluczowe - sprawdzić czy te keywordy są już na liście głównej
        # cls._dax_list_worker = DAXListWorker(entry_repo)
        # cls._dax_list_worker.start()
        # cls._dax_entry_worker = DaxEntryWorker(entry_repo)
        # cls._dax_entry_worker.start()
        # cls._techmeme_worker = TechmemeListWorker(entry_repo)
        # cls._techmeme_worker.start()

    @classmethod
    def register(cls, service_stop_callback: Callable[[], None]) -> None:
        cls._services.append(service_stop_callback)

    @classmethod
    def close_all(cls) -> None:
        for stop_func in cls._services:
            stop_func()

        cls._services.clear()
        logger.info("Wszystkie zarejestrowane workery zostały zamknięte.")
