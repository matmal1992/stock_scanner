import ctypes
import subprocess
import sys
import time
from pathlib import Path

NORMAL_EXIT_CODE = 42


def minimize_console() -> None:
    hwnd = ctypes.windll.kernel32.GetConsoleWindow()
    if hwnd:
        ctypes.windll.user32.ShowWindow(hwnd, 6)


def main() -> None:
    watchdog_dir = Path(sys.executable).resolve().parent
    app_path = watchdog_dir.parent / "stock_scanner" / "stock_scanner.exe"

    if not app_path.exists():
        app_path = Path("main.py")

    while True:
        cmd = [str(app_path)] if app_path.suffix == ".exe" else [sys.executable, str(app_path)]
        process = subprocess.Popen(cmd)

        exit_code = process.wait()

        print(f"Stock Scanner zakończył się z kodem: {exit_code}")

        if exit_code == NORMAL_EXIT_CODE:
            print("Normalne zamknięcie aplikacji.")
            break

        time.sleep(5)


if __name__ == "__main__":
    minimize_console()
    main()
