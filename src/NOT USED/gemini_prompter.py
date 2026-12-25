import json
import logging
import time

# from src.stock_scanner.strategies.news_tracker.dax.dax_config import DAXConfig
from src.stock_scanner.strategies.news_tracker.entry_repo import LLMResponse, NewsEntry
from src.stock_scanner.strategies.news_tracker.espi.espi_config import EspiConfig
from src.stock_scanner.strategies.news_tracker.llm.prompts import stock_analysing_prompt
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


# zdefiniować locatory jako zmienne, oraz dodać do nich diagnostykę - screenshoty,
# aby w razie zmiany gemini, szybko zidentyfikować, który z nich jest nieaktualny
# Przejrzeć lokatory i dać precyzyjne odniesienia, a nie jeden z kilku
class GeminiPrompter:
    URL = "https://gemini.google.com/"
    page_load_timeout: float = 15_000
    prompt_timeout: float = 30_000
    prompt_load_timeout: float = 30_000

    def __init__(self) -> None:
        self.session = PlaywrightSession()

    def restart(self) -> None:
        logger.info("Restartowanie sesji Gemini...")
        self.session.close()
        self.session.start(self.URL, headless=False, context=False)
        self._handle_cookie_banner()
        self._wait_for_prompt_input()

    def start(self, headless: bool = True) -> None:
        logger.info("Start sesji gemini")
        self.session.start(self.URL, headless=False, context=False)
        self._handle_cookie_banner()
        self._wait_for_prompt_input()

    def send_prompt(self, prompt: str) -> None:
        try:
            prompt_input = self.session.page.locator("#prompt-textarea, div[contenteditable='true']").first
            prompt_input.wait_for(state="visible", timeout=self.prompt_timeout)
            prompt_input.click()
            prompt_input.fill(prompt, timeout=self.prompt_load_timeout)
            prompt_input.press("Enter")
        except Exception as exc:
            self._handle_error("Gemini: Nie udało się wysłać prompta", str(exc))

    def _wait_for_prompt_input(self) -> None:
        try:
            prompt_input = self.session.page.locator("#prompt-textarea, div[contenteditable='true']").first
            prompt_input.wait_for(state="visible", timeout=self.page_load_timeout)
        except Exception as exc:
            self._handle_error("Gemini: Input niegotowy", str(exc))

    def refresh(self) -> None:
        self.session.page.goto(
            self.URL,
            timeout=self.page_load_timeout,
            wait_until="domcontentloaded",
        )

        self._wait_for_prompt_input()

    def close(self) -> None:
        self.session.close()

    def _handle_cookie_banner(self) -> None:
        accept_button = self.session.page.locator('button[data-test-id="accept-button"]')

        try:
            accept_button.wait_for(state="visible", timeout=5000)
            accept_button.click(timeout=5000)
            accept_button.wait_for(state="hidden", timeout=5000)
            logger.info("Baner cookies obsłużony")

        except Exception as exc:
            self._handle_error("Gemini: Błąd cookie - przekroczono timeout", str(exc))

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
        WorkerStatus.update("LLM", "Last error")
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self.refresh()

    def _is_generating(self) -> bool:
        stop_button = self.session.page.locator(
            'button[aria-label*="Stop"], button[aria-label*="stop"], button[data-test-id*="stop"]'
        )

        try:
            return any(stop_button.nth(i).is_visible() for i in range(stop_button.count()))
        except Exception as exc:
            self._handle_error("Gemini: nie udało się ustalić stanu generowania.", str(exc))
            return False

    def _validate_response(self, response: str) -> bool:
        try:
            parsed = json.loads(response)
        except json.JSONDecodeError:
            return False

        if not isinstance(parsed, dict):
            return False

        if set(parsed) != {"company_forecast", "justification"}:
            return False

        if parsed["company_forecast"] not in EspiConfig.valid_forecasts:
            return False

        if not isinstance(parsed["justification"], str):
            return False

        return True

    def _parse_response(self, response: str) -> LLMResponse:
        try:
            parsed = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Gemini zwrócił niepoprawny JSON\nException: {exc}\nResponse: {response}")

        company_forecast = parsed["company_forecast"]
        justification = parsed["justification"]

        return {
            "company": "unknown",
            "sector": "unknown",
            "company_forecast": company_forecast,
            "sector_forecast": "Neutralny",
            "justification": justification,
        }

    def process_entry(self, entry: NewsEntry) -> LLMResponse | None:
        entry_type = entry["source_type"]
        content = entry["content"]
        full_prompt: str = ""

        if entry_type == "ESPI":
            full_prompt = f"{stock_analysing_prompt} \nKomunikat do analizy: {content}"
        elif entry_type == "DAX":
            full_prompt = f"{stock_analysing_prompt} \nKomunikat do analizy: {content}"
        elif entry_type == "PAP":
            full_prompt = f"{stock_analysing_prompt} \nKomunikat do analizy: {content}"
        # elif entry_type == "TechMeme":
        #     full_prompt = f"{TechConfig.techmeme_prompt} \nHeadline do analizy: {content}"

        self.send_prompt(full_prompt)

        if not self._wait_for_stable_response():
            return None

        response = self.session.page.locator("message-content .markdown").last.inner_text().strip()
        parsed_response = self._parse_response(response)

        return parsed_response
