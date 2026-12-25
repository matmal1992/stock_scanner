import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

from PySide6.QtCore import QThread

from config.app_config import ConfigKeys
from src.stock_scanner.core.paths import get_log_file_dir
from src.stock_scanner.core.types import FORECAST_ICONS
from src.stock_scanner.strategies.news_tracker.entry_repo import EntryRepository, NewsEntry
from src.stock_scanner.strategies.news_tracker.espi.espi_config import has_exeptions
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)
Keys = ConfigKeys.from_json()


def _execute_request(request: urllib.request.Request, timeout: int, msg: str = "") -> dict | None:
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))

        if result.get("ok"):
            return result

        logger.error("Telegram API error: %s", result)

    except urllib.error.HTTPError as exc:
        logger.exception(msg)
        logger.error(
            "Telegram HTTP error: status=%s, response=%s",
            exc.code,
            exc.read().decode("utf-8", errors="replace"),
        )
    return None


def build_payload(text: str, chat_id: str, message_id: str | None = None) -> dict:
    payload = {
        "chat_id": chat_id,
        "text": text,
        "link_preview_options": json.dumps({"is_disabled": True}),
    }

    if message_id is not None:
        payload["message_id"] = message_id

    return payload


# MARK: Cmd worker


class TelegramCommandWorker(QThread):
    def __init__(self) -> None:
        super().__init__()
        self._running = True
        self._offset: int | None = None

    def _request(self, method: str, payload: dict) -> dict | None:
        url = f"https://api.telegram.org/bot{Keys.debug_chat_token}/{method}"
        data = urllib.parse.urlencode(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data)

        result = _execute_request(request, timeout=10)
        return result

    def _send_logs(self) -> None:
        url = f"https://api.telegram.org/bot{Keys.debug_chat_token}/sendDocument"
        boundary = "----TelegramBoundaryLog"
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}

        log_file_path = get_log_file_dir() / "stock_scanner.log"

        with open(log_file_path, "rb") as log_file:
            file_bytes = log_file.read()

        body = (
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
                f"{Keys.chat_id}\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="caption"\r\n\r\n'
                f"\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="document"; filename="logs.txt"\r\n'
                f"Content-Type: text/plain\r\n\r\n"
            ).encode("utf-8")
            + file_bytes
            + f"\r\n--{boundary}--\r\n".encode("utf-8")
        )

        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        _execute_request(request=request, timeout=30, msg="Exception przy wysyłaniu pełnych logów.")

    def run(self) -> None:
        logger.info("Telegram command worker started")

        while self._running:
            payload = {"timeout": 5, "allowed_updates": json.dumps(["message"])}

            if self._offset is not None:
                payload["offset"] = self._offset

            result = self._request("getUpdates", payload)

            if result is None:
                self.msleep(5000)
                continue

            for update in result.get("result", []):
                self._offset = update["update_id"] + 1

                message = update.get("message", {})
                chat = message.get("chat", {})

                if str(chat.get("id")) != Keys.chat_id:
                    continue

                text = message.get("text", "")
                if not isinstance(text, str):
                    continue

                if text.strip().lower() == "logs":
                    logger.info("Received Telegram get logs command")
                    self._send_logs()

        logger.info("Telegram command worker stopped")


# MARK: T State bot


class TelegramStateBot:
    def __init__(self) -> None:
        self.last_text: str = "No app state text"
        self.last_error_text: str = WorkerStatus._error_title
        self.last_screen: bytes = WorkerStatus._error_screen
        self.last_error_log: str = WorkerStatus._full_error_log

    def _request(self, method: str, payload: dict, chat_token: str) -> dict | None:
        url = f"https://api.telegram.org/bot{chat_token}/{method}"
        data = urllib.parse.urlencode(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data)
        result = _execute_request(request, timeout=10)

        return result

    def update_app_state(self, text: str) -> None:
        if text == self.last_text:
            return

        self.last_text = text
        payload = build_payload(text, Keys.chat_id, Keys.state_chat_pinned_message_id)
        self._request("editMessageText", payload, Keys.state_chat_token)

    def update_llm_error_status(self, error_status_text: str) -> None:
        if error_status_text == self.last_error_text:
            return

        self.last_error_text = error_status_text
        payload = build_payload(error_status_text, Keys.chat_id)
        self._request("sendMessage", payload, Keys.debug_chat_token)

    def update_llm_status_screen(self, image: bytes) -> None:
        if image == self.last_screen:
            return

        self.last_screen = image

        url = f"https://api.telegram.org/bot{Keys.debug_chat_token}/sendPhoto"
        boundary = "----TelegramBoundary"
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}

        body = (
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
                f"{Keys.chat_id}\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="photo"; filename="llm.png"\r\n'
                f"Content-Type: image/png\r\n\r\n"
            ).encode("utf-8")
            + image
            + (f"\r\n--{boundary}--\r\n").encode("utf-8")
        )

        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        _execute_request(request=request, timeout=30, msg="Screenshot update exception")

    def update_log_file(self, log_content: str) -> None:
        if log_content == self.last_error_log:
            return

        self.last_error_log = log_content

        url = f"https://api.telegram.org/bot{Keys.debug_chat_token}/sendDocument"
        boundary = "----TelegramBoundaryLogUpdate"
        file_bytes = log_content.encode("utf-8")
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}

        body = (
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
                f"{Keys.chat_id}\r\n"
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="document"; filename="error_log.txt"\r\n'
                f"Content-Type: text/plain\r\n\r\n"
            ).encode("utf-8")
            + file_bytes
            + f"\r\n--{boundary}--\r\n".encode("utf-8")
        )

        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        _execute_request(request=request, timeout=30, msg="Log file update exception")


class TelegramStateWorker(QThread):
    def __init__(self, entry_repo: EntryRepository) -> None:
        super().__init__()
        self.entry_repo = entry_repo

        self.bot = TelegramStateBot()
        self._running = True

    def run(self) -> None:
        while self._running:
            try:
                last_update = datetime.now().strftime("%H:%M:%S")
                app_status_text = WorkerStatus.format_message(last_update)
                error_text_title = WorkerStatus._error_title
                error_screen = WorkerStatus._error_screen
                full_error_log = WorkerStatus._full_error_log

                self.bot.update_app_state(app_status_text)
                self.bot.update_llm_error_status(error_text_title)
                self.bot.update_llm_status_screen(error_screen)
                self.bot.update_log_file(full_error_log)

            except Exception as exc:
                logger.exception(f"Błąd aktualizacji Scanner State: {exc}")

            self.msleep(10000)


# MARK: Telegram bot
class TelegramBot:
    telegram_state_worker: TelegramStateWorker | None
    command_worker: TelegramCommandWorker | None

    _CHAT_TOKENS: dict[str, str] = {
        "DAX": Keys.dax_chat_token,
        "ESPI": Keys.espi_chat_token,
        "Tech": Keys.tech_chat_token,
    }

    @classmethod
    def init(cls, entry_repo: EntryRepository) -> None:
        from src.stock_scanner.workers.worker_manager import ServiceManager

        cls.close_telegram()
        cls.telegram_state_worker = TelegramStateWorker(entry_repo)
        cls.telegram_state_worker.start()
        # cls.command_worker = TelegramCommandWorker()
        # cls.command_worker.start()

        ServiceManager.register(cls.close_telegram)

    @classmethod
    def send_alert(cls, entry: NewsEntry) -> None:
        source_type = entry["source_type"]

        if source_type in {"ESPI", "DAX"}:
            message = cls._build_stock_alert(entry)
        elif source_type in {"Tech"}:
            message = cls._build_tech_alert(entry)
        else:
            logger.error(f"Telegram: alert got invalid source type: {source_type}")
            return None

        if not message:
            return

        is_alert = (
            entry["company_forecast"] in {"Silny wzrost", "Silny spadek"}
            or entry["sector_forecast"] in {"Silny wzrost", "Silny spadek"}
            or has_exeptions(entry["title"])
        )

        chat_token = Keys.alert_chat_token if is_alert else cls._CHAT_TOKENS[source_type]
        cls.send_message(message, chat_token)

    @classmethod
    def _build_stock_alert(cls, entry: NewsEntry) -> str | None:
        company_forecast = entry["company_forecast"]
        title = entry["title"]
        published = entry["published"]
        justification = entry["justification"]
        source_type = entry["source_type"]

        if published is None:
            return None

        published = published[11:]
        forecast_icon = FORECAST_ICONS.get(company_forecast)
        second_part: str

        if source_type in {"ESPI", "DAX"}:
            second_part = f"{forecast_icon} {company_forecast}: {justification}"
        else:
            second_part = f"Invalid source type: {source_type}"

        return f"{source_type} | {published}\n{title}\n{second_part}"

    @classmethod
    def _build_tech_alert(cls, entry: NewsEntry) -> str | None:
        company = entry["company"]
        sector = entry["sector"]
        company_forecast = entry["company_forecast"]
        sector_forecast = entry["sector_forecast"]
        title_pl = entry["title_pl"]
        published = entry["published"]
        source_type = entry["source_type"]

        if source_type != "Tech":
            return f"{entry['title_pl']}\nInvalid source type: {source_type}"

        company_justification, _, sector_justification = entry["justification"].strip().partition(". ")
        if company_justification:
            company_justification += "."

        company_forecast_icon = FORECAST_ICONS.get(company_forecast)
        sector_forecast_icon = FORECAST_ICONS.get(sector_forecast)

        return (
            f"{source_type} | {published}\n{title_pl}\n"
            f"Company: {company} {company_forecast_icon} {company_forecast}\n"
            f"{company_justification}\n"
            f"Sector: {sector} {sector_forecast_icon} {sector_forecast}\n"
            f"{sector_justification}"
        )

    @classmethod
    def send_message(cls, text: str, chat_token: str = Keys.alert_chat_token) -> None:
        url = f"https://api.telegram.org/bot{chat_token}/sendMessage"
        payload = build_payload(text, Keys.chat_id)
        data = urllib.parse.urlencode(payload).encode("utf-8")

        request = urllib.request.Request(url, data=data, method="POST")
        _execute_request(request, timeout=10)

    @classmethod
    def close_telegram(cls) -> None:
        if getattr(cls, "telegram_state_worker", None) is not None:
            if cls.telegram_state_worker is not None and cls.telegram_state_worker.isRunning():
                cls.telegram_state_worker._running = False
                cls.telegram_state_worker.wait()

            cls.telegram_state_worker = None
            logger.info("Telegram state worker closed")

        # if getattr(cls, "command_worker", None) is not None:
        #     if cls.command_worker is not None and cls.command_worker.isRunning():
        #         cls.command_worker._running = False
        #         cls.command_worker.wait()

        #     cls.command_worker = None
        #     logger.info("Telegram command worker closed")


# detekcja braku internetu - info po przywróceniu połączenia


# MARK: UTILS Telegram


# def send_text_message(token: str, chat_id: int | str, text: str) -> int | None:
#     """Wysyła wiadomość tekstową i zwraca jej message_id."""
#     url = f"https://api.telegram.org/bot{token}/sendMessage"
#     payload = {"chat_id": chat_id, "text": text}
#     data = urllib.parse.urlencode(payload).encode("utf-8")
#     request = urllib.request.Request(url, data=data, method="POST")

#     try:
#         with urllib.request.urlopen(request, timeout=10) as response:
#             result = json.loads(response.read().decode("utf-8"))
#             if result.get("ok"):
#                 return result["result"]["message_id"]
#     except Exception as e:
#         print(f"Błąd wysyłania tekstu: {e}")
#     return None


# def send_photo_bytes(token: str, chat_id: int | str) -> int | None:
#     """Wysyła zdjęcie z surowych bajtów (bytes) i zwraca jego message_id."""
#     url = f"https://api.telegram.org/bot{token}/sendPhoto"
#     boundary = "----TelegramBoundaryBytes"

#     image_path = get_assets_dir() / "input_icon.png"

#     try:
#         with open(image_path, "rb") as f:
#             image_bytes = f.read()
#     except Exception as e:
#         print(f"Błąd odczytu pliku z dysku: {e}")
#         return None

#     body = (
#         (
#             f"--{boundary}\r\n"
#             f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
#             f"{chat_id}\r\n"
#             f"--{boundary}\r\n"
#             f'Content-Disposition: form-data; name="photo"; filename="some_name"\r\n'
#             f"Content-Type: image/png\r\n\r\n"
#         ).encode("utf-8")
#         + image_bytes
#         + f"\r\n--{boundary}--\r\n".encode("utf-8")
#     )

#     request = urllib.request.Request(
#         url,
#         data=body,
#         headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
#         method="POST",
#     )

#     try:
#         with urllib.request.urlopen(request, timeout=30) as response:
#             result = json.loads(response.read().decode("utf-8"))
#             if result.get("ok"):
#                 return result["result"]["message_id"]
#     except Exception as e:
#         print(f"Błąd wysyłania zdjęcia: {e}")
#     return None


# def send_both_messages(token: str, chat_id: int | str) -> None:
#     text_id = send_text_message(token, chat_id, "text message")
#     print(f"Wysłano wiadomość tekstową, ID: {text_id}")

#     photo_id = send_photo_bytes(token, chat_id)
#     print(f"Wysłano zdjęcie z bajtów, ID: {photo_id}")

#     print(text_id)
#     print(photo_id)


# def get_latest_message_info(token: str) -> None:
#     url = f"https://api.telegram.org/bot{token}/getUpdates"
#     try:
#         with urllib.request.urlopen(url, timeout=10) as response:
#             data = json.loads(response.read().decode("utf-8"))
#             for update in data.get("result", []):
#                 # Sprawdzamy wiadomości zwykłe lub edytowane
#                 msg = update.get("message") or update.get("edited_message")
#                 if msg:
#                     chat = msg["chat"]
#                     print(f"Chat ID: {chat['id']} (typ: {chat['type']})")
#                     print(f"Message ID: {msg['message_id']}")
#                     print(f"Treść: {msg.get('text')}")
#                     print("-" * 30)
#     except Exception as e:
#         print("Błąd pobierania update'ów:", e)


# def send_initial_log_file(token: str, chat_id: int | str, log_content: str) -> int | None:
#     url = f"https://api.telegram.org/bot{token}/sendDocument"
#     boundary = "----TelegramBoundaryLog"

#     file_bytes = log_content.encode("utf-8")

#     body = (
#         (
#             f"--{boundary}\r\n"
#             f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
#             f"{chat_id}\r\n"
#             f"--{boundary}\r\n"
#             f'Content-Disposition: form-data; name="caption"\r\n\r\n'
#             f"\r\n"
#             f"--{boundary}\r\n"
#             f'Content-Disposition: form-data; name="document"; filename="error_log.txt"\r\n'
#             f"Content-Type: text/plain\r\n\r\n"
#         ).encode("utf-8")
#         + file_bytes
#         + f"\r\n--{boundary}--\r\n".encode("utf-8")
#     )

#     request = urllib.request.Request(
#         url,
#         data=body,
#         headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
#         method="POST",
#     )

#     try:
#         with urllib.request.urlopen(request, timeout=30) as response:
#             result = json.loads(response.read().decode("utf-8"))
#         if result.get("ok"):
#             print(result["result"]["message_id"])
#             return result["result"]["message_id"]
#         else:
#             print(f"Telegram API error: {result}")
#     except Exception as e:
#         print(f"Błąd wysyłania pliku logu: {e}")

#     return None


# def test_telegram() -> None:
#     db = Database()
#     db.init_db()

#     entry_repo = EntryRepository(db)
#     TelegramBot.init(entry_repo)
#     TelegramBot.send_message("Telegram alert")
