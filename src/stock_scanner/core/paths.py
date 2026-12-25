import logging
import os
import sys
from pathlib import Path

from src.stock_scanner.core.types import Paths

logger = logging.getLogger(__name__)
_paths: Paths | None = None


def configure_environment() -> None:
    configure_paths()
    configure_logging()
    print_paths()


def configure_paths() -> Paths:
    global _paths

    is_frozen = bool(getattr(sys, "frozen", False))

    if is_frozen:
        root_dir = Path(sys.executable).resolve().parents[4]
        application_dir = Path(sys.executable).resolve().parent
        assets_dir = application_dir / "_internal" / "assets"
        internal_dir = Path(getattr(sys, "_MEIPASS"))
        log_dir = application_dir
    else:
        root_dir = Path(__file__).resolve().parents[3]
        application_dir = root_dir
        assets_dir = root_dir / "assets"
        internal_dir = application_dir
        log_dir = Path()

    browsers_dir = internal_dir / "browsers"

    paths = Paths(
        root_dir=root_dir,
        app_dir=application_dir,
        internal_dir=internal_dir,
        assets_dir=assets_dir,
        browsers_dir=browsers_dir,
        log_dir=log_dir,
        app_log=log_dir / "app_log.log",
        llm_api_log=log_dir / "llm_api.log",
    )

    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(paths.browsers_dir)
    _paths = paths

    return paths


def get_paths() -> Paths:
    if _paths is None:
        return configure_paths()
    return _paths


def print_paths() -> None:
    paths = get_paths()
    items = list(paths.__dict__.items())
    width = max(len(name) for name, _ in items)

    lines = ["Configured paths:"]
    for field_name, value in items:
        lines.append(f"  {field_name:<{width}} : {value}")

    logger.info("\n".join(lines))


def configure_logging() -> None:
    paths = get_paths()
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    formatter = logging.Formatter(log_format)

    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(paths.app_log, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )

    llm_handler = logging.FileHandler(paths.llm_api_log, encoding="utf-8")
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
