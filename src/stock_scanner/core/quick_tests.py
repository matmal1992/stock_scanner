import logging
import time

from src.stock_scanner.core.paths import configure_environment
from src.stock_scanner.strategies.news_tracker.llm.deepseek_api import send_stock_prompt
from src.stock_scanner.strategies.news_tracker.llm.testing_news import report_7

logger = logging.getLogger(__name__)

def main() -> None:
    print("test")

if __name__ == "__main__":
    configure_environment()
    main()
