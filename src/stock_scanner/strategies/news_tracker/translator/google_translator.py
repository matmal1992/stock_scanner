import logging
import time

from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


# zdefiniować locatory jako zmienne, oraz dodać do nich diagnostykę - screenshoty,
# aby w razie zmiany gemini, szybko zidentyfikować, który z nich jest nieaktualny
# Przejrzeć lokatory i dać precyzyjne odniesienia, a nie jeden z kilku
class GoogleTranslator:
    URL = "https://translate.google.pl/?hl=pl&tab=TT&sl=auto&tl=pl&op=translate"
    page_load_timeout: float = 15_000
    prompt_timeout: float = 30_000
    prompt_load_timeout: float = 30_000

    def __init__(self) -> None:
        self.session = PlaywrightSession()

    def restart(self) -> None:
        logger.info("Restartowanie sesji Google Translator...")
        self.session.close()
        self.session.start(self.URL, headless=False, context=False)
        # self._handle_cookie_banner()
        # self._wait_for_prompt_input()

    def start(self, headless: bool = True) -> None:
        logger.info("Start sesji gemini")
        self.session.start(self.URL, headless=False, context=False)
        # self._handle_cookie_banner()
        # self._wait_for_prompt_input()

    def send_text_to_translate(self, text: str) -> None:
        try:
            input_field = self.session.page.locator("#prompt-textarea, div[contenteditable='true']").first
            input_field.wait_for(state="visible", timeout=self.prompt_timeout)
            input_field.click()
            input_field.fill(text, timeout=self.prompt_load_timeout)
        except Exception as exc:
            self._handle_error("Translator: Nie udało się wkleić tekstu do tłumaczenia", str(exc))

    def refresh(self) -> None:
        self.session.page.goto(
            self.URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

    def close(self) -> None:
        self.session.close()

    # def _handle_cookie_banner(self) -> None:
    #     accept_button = self.session.page.locator('button[data-test-id="accept-button"]')

    #     try:
    #         accept_button.wait_for(state="visible", timeout=5000)
    #         accept_button.click(timeout=5000)
    #         accept_button.wait_for(state="hidden", timeout=5000)
    #         logger.info("Baner cookies obsłużony")

    #     except Exception as exc:
    #         self._handle_error("Gemini: Błąd cookie - przekroczono timeout", str(exc))

    def _wait_for_stable_response(self) -> bool:
        deadline = time.monotonic() + 60

        response = self.session.page.locator("message-content .markdown").last

        try:
            response.wait_for(state="visible", timeout=self.prompt_timeout)
        except Exception as exc:
            self._handle_error("Gemini nie utworzył elementu odpowiedzi w wyznaczonym czasie.", str(exc))
            return False

        last_text = ""

        while time.monotonic() < deadline:
            last_text = response.inner_text().strip()
            is_valid = self._validate_response(last_text)
            self.session.page.wait_for_timeout(500)

            if is_valid:
                self.session.page.wait_for_timeout(100)
                return True

        self._handle_error("Gemini nie dał odpowiedzi w czasie 60s.", f"wygenerowana odpowiedź: {last_text}")
        return False

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self.session.page.screenshot(full_page=True)
        WorkerStatus.update("TR", "Last error")
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self.refresh()

    # def _is_generating(self) -> bool:
    #     stop_button = self.session.page.locator(
    #         'button[aria-label*="Stop"], button[aria-label*="stop"], button[data-test-id*="stop"]'
    #     )

    #     try:
    #         return any(stop_button.nth(i).is_visible() for i in range(stop_button.count()))
    #     except Exception as exc:
    #         self._handle_error("Gemini: nie udało się ustalić stanu generowania.", str(exc))
    #         return False

    def translate(self, entry: NewsEntry) -> str:
        text_to_translate = entry["content"]

        if not text_to_translate:
            text_to_translate == "invalid"

        self.send_text_to_translate(text_to_translate)

        if not self._wait_for_stable_response():
            return None

        response = self.session.page.locator("message-content .markdown").last.inner_text().strip()
        parsed_response = self._parse_response(response)

        return parsed_response
