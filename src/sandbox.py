import logging

from src.stock_scanner.core.paths import configure_environment

logger = logging.getLogger(__name__)


def main() -> None:
    print("test")


if __name__ == "__main__":
    configure_environment()
    main()
