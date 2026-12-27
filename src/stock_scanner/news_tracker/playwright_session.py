import logging

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, sync_playwright

from src.stock_scanner.core.paths import get_paths

logger = logging.getLogger(__name__)


class PlaywrightSession:
    paths = get_paths()

    user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )

    chrome_args = ["--disable-blink-features=AutomationControlled"]

    def __init__(self) -> None:
        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    @property
    def page(self) -> Page:
        if self._page is None:
            raise RuntimeError("Sesja Playwright nie została uruchomiona.")

        return self._page

    @property
    def is_running(self) -> bool:
        return self._playwright is not None

    def start(self, url: str, headless: bool = False, context: bool = False) -> Page:
        if self.is_running:
            raise RuntimeError("Sesja Playwright jest już uruchomiona.")

        try:
            self._playwright = sync_playwright().start()

            if context:
                self._context = self._playwright.chromium.launch_persistent_context(
                    user_data_dir=self.paths.root_dir / "browsers" / "browser_user_data",
                    headless=headless,
                    user_agent=self.user_agent,
                    args=self.chrome_args,
                    viewport={"width": 1280, "height": 800},
                )
            else:
                self._context = self._playwright.chromium.launch(headless=headless).new_context()

            self._page = self._context.new_page()

            self._page.goto(url, timeout=15_000, wait_until="domcontentloaded")

            self._page.wait_for_timeout(3_000)

            return self._page

        except BaseException:
            logger.exception("Pierwotny błąd podczas uruchamiania Playwright")
            try:
                self.close()
            except Exception:
                logger.exception("Dodatkowy błąd podczas zamykania Playwright")

            raise

    def new_page(self) -> Page:
        if self._context is None:
            raise RuntimeError("Sesja Playwright nie została uruchomiona.")

        return self._context.new_page()

    def close(self) -> None:
        if self._context is not None:
            self._context.close()
            self._context = None

        if self._browser is not None:
            self._browser.close()
            self._browser = None

        if self._playwright is not None:
            self._playwright.stop()
            self._playwright = None

        self._page = None

    def refresh_page(self) -> bool:
        if self._page is None:
            logger.warning("Refresh pominięty: strona Playwright nie istnieje.")
            return False

        try:
            self._page.reload(timeout=15_000, wait_until="domcontentloaded")
            return True

        except Exception as exc:
            logger.error("Refresh nie powiódł się: %s", exc)
            return False
