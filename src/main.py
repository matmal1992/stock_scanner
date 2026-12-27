import sys
import traceback
from types import TracebackType
from typing import Type

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMenu, QStyle, QSystemTrayIcon

from src.stock_scanner.core.database import Database
from src.stock_scanner.core.paths import configure_environment
from src.stock_scanner.news_tracker.entry_repo import EntryRepository
from src.stock_scanner.news_tracker.telegram import TelegramBot
from src.stock_scanner.workers.worker_manager import ServiceManager

NORMAL_EXIT_CODE = 42


def handle_exception(
    exc_type: Type[BaseException], exc_value: BaseException, exc_traceback: TracebackType | None
) -> None:
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    traceback.print_exception(exc_type, exc_value, exc_traceback)

    try:
        TelegramBot().send_message(f"""💥 **Stock Scanner Crash (Python Exception)**:\n```{exc_value}```""")
        TelegramBot.close_telegram()
        ServiceManager.close_all()
    except Exception:
        traceback.print_exc()


def main() -> None:
    configure_environment()

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    db = Database()
    db.init_db()

    entry_repo = EntryRepository(db)

    sys.excepthook = handle_exception

    tray_icon = QSystemTrayIcon()
    icon = app.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
    tray_icon.setIcon(icon)
    tray_icon.setToolTip("Stock Scanner")

    tray_menu = QMenu()
    quit_action = QAction("Zamknij", tray_menu)
    tray_menu.addAction(quit_action)
    tray_icon.setContextMenu(tray_menu)

    def quit_application() -> None:
        tray_icon.hide()
        TelegramBot.close_telegram()
        ServiceManager.close_all()
        app.exit(NORMAL_EXIT_CODE)

    quit_action.triggered.connect(quit_application)
    tray_icon.show()

    ServiceManager.init_all(entry_repo)
    TelegramBot.send_message("Stock Scanner started")

    try:
        exit_code = app.exec()
    except Exception as e:
        handle_exception(type(e), e, e.__traceback__)
        exit_code = 1

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
