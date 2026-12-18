import logging

from src.stock_scanner.core.paths import configure_environment
from src.stock_scanner.strategies.news_tracker.llm.bielik_prompter import BielikPrompter
from src.stock_scanner.core.database import Database

logger = logging.getLogger(__name__)


def main() -> None:
    db = Database()
    db.init_db()
    
    prompter = BielikPrompter()
    prompter.start()
    prompter.send_prompt("Test prompt")
    prompter._wait_for_stable_response
    response = prompter.session.page.locator("message-content .markdown").last.inner_text().strip()
    print(response)
    


if __name__ == "__main__":
    configure_environment()
    main()
