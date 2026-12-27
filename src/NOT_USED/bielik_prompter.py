import json
import logging

from src.stock_scanner.core.types import valid_forecasts_set

# from src.stock_scanner.strategies.news_tracker.dax.dax_config import DAXConfig
from src.stock_scanner.strategies.news_tracker.entry_repo import LLMResponse, NewsEntry
from src.stock_scanner.strategies.news_tracker.llm.prompts import stock_classify_prompt
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class BielikPrompter:
    URL = "https://bielikchat.pl/"
    page_load_timeout: float = 15_000
    prompt_timeout: float = 30_000
    prompt_load_timeout: float = 30_000

    def __init__(self) -> None:
        self.session = PlaywrightSession()

    def restart(self) -> None:
        logger.info("Restartowanie sesji Bielik...")
        self.session.close()
        self.session.start(self.URL, headless=False, context=False)

    def start(self, headless: bool = True) -> None:
        logger.info("Start sesji Bielik")
        self.session.start(self.URL, headless=False, context=False)
        self.refresh()

    def send_prompt(self, prompt: str) -> None:
        try:
            self.session.page.keyboard.insert_text(prompt)
            self.session.page.wait_for_timeout(100)
            self.session.page.keyboard.press("NumpadEnter")
        except Exception as exc:
            self._handle_error("Bielik: Nie udało się wysłać prompta", str(exc))

    def refresh(self) -> None:
        self.session.page.goto(self.URL, timeout=15_000, wait_until="domcontentloaded")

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
        response = self.session.page.locator('div[data-step-type="assistant_message"] div[role="article"]').last
        stop_button = self.session.page.locator("#stop-button")

        try:
            stop_button.wait_for(state="visible", timeout=self.prompt_timeout)
            stop_button.wait_for(state="hidden", timeout=60_000)
            response.wait_for(state="visible", timeout=self.prompt_timeout)
            return self._validate_response(response.inner_text().strip())
        except Exception as exc:
            self._handle_error("Bielik nie utworzył elementu odpowiedzi w wyznaczonym czasie.", str(exc))
            return False

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self.session.page.screenshot(full_page=True)
        WorkerStatus.update("LLM", "Last error")
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self.refresh()

    def _validate_response(self, response: str) -> bool:
        try:
            parsed = json.loads(response)
        except json.JSONDecodeError:
            return False

        if not isinstance(parsed, dict):
            return False

        if set(parsed) != {"company_forecast", "justification"}:
            return False

        if parsed["company_forecast"] not in valid_forecasts_set:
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
            full_prompt = f"{stock_classify_prompt} \nKomunikat do analizy: {content}"
        # elif entry_type == "DAX":
        #     full_prompt = f"{EspiConfig.espi_prompt_2} \nKomunikat do analizy: {content}"
        # elif entry_type == "PAP":
        #     full_prompt = f"{EspiConfig.espi_prompt_2} \nKomunikat do analizy: {content}"
        # elif entry_type == "TechMeme":
        #     full_prompt = f"{TechConfig.techmeme_prompt} \nHeadline do analizy: {content}"

        self.send_prompt(full_prompt)

        if not self._wait_for_stable_response():
            return None

        response = self.session.page.locator("message-content .markdown").last.inner_text().strip()
        parsed_response = self._parse_response(response)

        return parsed_response
