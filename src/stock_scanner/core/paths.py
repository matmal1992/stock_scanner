# import ctypes
import logging
import os
import sys
from pathlib import Path

import nltk

logger = logging.getLogger(__name__)


def get_root_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent.parent.parent.parent.parent
    else:
        return Path(__file__).resolve().parent.parent.parent.parent


def get_data_dir() -> Path:
    return get_root_dir() / "data"


def get_browser_dir() -> Path:
    return get_root_dir() / "browsers"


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
    nltk_data_dir = internal_dir() / "resources" / "nltk_data"

    # Playwright
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers_path)

    # NLTK
    os.environ["NLTK_DATA"] = str(nltk_data_dir)

    if str(nltk_data_dir) not in nltk.data.path:
        nltk.data.path.insert(0, str(nltk_data_dir))

    try:
        nltk.data.find("tokenizers/punkt_tab/polish/")
    except LookupError as exc:
        raise RuntimeError(f"Missing NLTK resource: punkt_tab. Expected in: {nltk_data_dir}") from exc

    logging.info(f"Playwright configured. Path: {browsers_path}")
    logger.info("NLTK configured. Path: %s", nltk_data_dir)

    print_paths()


def get_log_file_dir() -> Path:
    if getattr(sys, "frozen", False):
        base_dir = Path(sys.executable).parent
    else:
        base_dir = Path(sys.argv[0]).resolve().parent
    return base_dir


def configure_logging() -> None:
    log_file = get_log_file_dir() / "stock_scanner.log"
    llm_log_file = get_log_file_dir() / "llm_api_logs.log"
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


def print_paths() -> None:
    print(f"get_root_dir: {get_root_dir()}")
    print(f"get_assets_dir: {get_assets_dir()}")
    print(f"application_dir: {application_dir()}")
    print(f"get_log_file_path: {get_log_file_dir()}")
    print(f"internal_dir: {internal_dir()}")
    print(f"get_data_dir: {get_data_dir()}")
    print(f"get_browser_dir: {get_browser_dir()}")
    # print(f"watchdog_dir: {internal_dir()}")

    logger.info(f"get_root_dir: {get_root_dir()}")
    logger.info(f"get_assets_dir: {get_assets_dir()}")
    logger.info(f"application_dir: {application_dir()}")
    logger.info(f"get_log_file_path: {get_log_file_dir()}")
    logger.info(f"internal_dir: {internal_dir()}")
    logger.info(f"get_data_dir: {get_data_dir()}")
    logger.info(f"get_browser_dir: {get_browser_dir()}")
    # logger.info(f"watchdog_dir: {internal_dir()}")
