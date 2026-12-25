# import ctypes
import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def get_root_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent.parent.parent.parent.parent
    else:
        return Path(__file__).resolve().parent.parent.parent.parent


def get_assets_dir() -> Path:
    if getattr(sys, "frozen", False):
        return application_dir() / "_internal" / "assets"
    else:
        return get_root_dir() / "assets"


def application_dir() -> Path:
    if getattr(sys, "frozen", False):  # sciezka przy exe
        return Path(sys.executable).resolve().parent

    return get_root_dir()


def internal_dir() -> Path:
    """
    Katalog zasobów dołączonych przez PyInstaller.
    """
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS"))

    return application_dir()


def configure_environment() -> None:
    browsers_path = internal_dir() / "browsers"

    # Playwright
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers_path)

    if getattr(sys, "frozen", False):
        configure_logging()

        logging.info(f"Playwright configured. Path: {browsers_path}")
        logging.info(f"get_root_dir: {get_root_dir()}")
        logging.info(f"get_assets_dir: {get_assets_dir()}")
        logging.info(f"application_dir: {application_dir()}")
        logging.info(f"internal_dir: {internal_dir()}")


def configure_logging() -> None:
    log_file = application_dir() / "stock_scanner.log"
    llm_log_file = application_dir() / "llm_api_logs.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    formatter = logging.Formatter(log_format)

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

    llm_handler = logging.FileHandler(llm_log_file, encoding="utf-8")
    llm_handler.setLevel(logging.INFO)
    llm_handler.setFormatter(formatter)

    llm_logger = logging.getLogger("llm.api")
    llm_logger.handlers.clear()
    llm_logger.setLevel(logging.INFO)
    llm_logger.addHandler(llm_handler)
    llm_logger.propagate = False

    for http_logger_name in ("httpx2", "httpx", "httpcore"):
        http_logger = logging.getLogger(http_logger_name)
        http_logger.handlers.clear()
        http_logger.setLevel(logging.WARNING)
        http_logger.propagate = False

    logging.getLogger("httpcore").setLevel(logging.WARNING)

    logging.info(f"Logging initialized. Log file: {log_file}")
    logging.info(f"LLM API log file: {llm_log_file}")
