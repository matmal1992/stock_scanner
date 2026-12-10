import logging

from src.stock_scanner.core.paths import configure_environment
from src.stock_scanner.strategies.news_tracker.translator.google_translator import GoogleTranslator

logger = logging.getLogger(__name__)


def main() -> None:
    session = GoogleTranslator()
    session.start(
        headless=False,
    )
    input("Naciśnij ENTER, aby zakończyć działanie programu...")
    session.session.close()


if __name__ == "__main__":
    configure_environment()
    main()
