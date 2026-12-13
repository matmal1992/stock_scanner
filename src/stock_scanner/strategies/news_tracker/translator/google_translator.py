import logging

# from src.stock_scanner.strategies.news_tracker.entry_repo import NewsEntry
from src.stock_scanner.strategies.news_tracker.playwright_session import PlaywrightSession
from src.stock_scanner.workers.worker_status import WorkerStatus

logger = logging.getLogger(__name__)


class GoogleTranslator:
    URL = "https://translate.google.pl/?hl=pl&tab=TT&sl=auto&tl=pl&op=translate"

    def __init__(self) -> None:
        self.session = PlaywrightSession()

    def start(self, headless: bool = True) -> None:
        logger.info("Start sesji gemini")
        self.session.start(self.URL, headless=False, context=False)
        self._handle_cookie_banner()

    def send_text_to_translate(self, text: str) -> None:
        try:
            input_field = self.session.page.get_by_role("combobox", name="Tekst źródłowy", exact=True)
            input_field.wait_for(state="visible", timeout=15_000)
            input_field.fill(text, timeout=15_000)
        except Exception as exc:
            self._handle_error("Translator: Nie udało się wkleić tekstu do tłumaczenia", str(exc))

    def refresh_page(self) -> None:
        self.session.page.goto(self.URL, timeout=15_000, wait_until="domcontentloaded")

    def close(self) -> None:
        self.session.close()

    def translate(self, text: str) -> str:
        self.send_text_to_translate(text)
        translated_text = self.get_translation()
        self.refresh_page()
        return translated_text

    def get_translation(self) -> str:
        page = self.session.page
        copy_button = page.get_by_role("button", name="Kopiuj tłumaczenie", exact=True)
        translation = page.locator(".VO9ucd .aJIq1d[data-language-code]")

        try:
            copy_button.wait_for(state="visible", timeout=15_000)
            translation.wait_for(state="visible", timeout=5_000)

            tr_text = translation.get_attribute("data-text") or ""

            if not tr_text.strip():
                self._handle_error("Translator: Tłumaczenie jest puste.", "")
                return "invalid"

            logger.info("Translator: Pobrano tłumaczenie (%d znaków).", len(tr_text))

            return tr_text

        except Exception as exc:
            self._handle_error("Translator: Nie udało się pobrać tłumaczenia w wyznaczonym czasie.", str(exc))
            return "invalid"

    def _handle_error(self, message: str, full_log: str) -> None:
        screenshot = self.session.page.screenshot(full_page=True)
        WorkerStatus.update("TR", "Last error")
        WorkerStatus.update_error_status(message, full_log, screenshot)
        logger.error(message + "\n" + full_log)
        self.refresh_page()

    def _handle_cookie_banner(self) -> None:
        page = self.session.page

        try:
            reject_button = page.get_by_role("button", name="Odrzuć wszystko", exact=True).first

            reject_button.wait_for(state="visible", timeout=10000)
            reject_button.click(timeout=10000)

            logger.info("Kliknięto Odrzuć wszystko w banerze cookies")

        except Exception as exc:
            self._handle_error("Google Translator: Błąd obsługi cookie", str(exc))
