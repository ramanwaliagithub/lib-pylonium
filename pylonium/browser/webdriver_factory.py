"""Factory for creating configured Selenium WebDriver instances.

Browser choice and headless mode are controlled via the
``PYLONIUM_BROWSER`` (``chromium`` (default) | ``chrome`` | ``firefox`` |
``ie``) and ``PYLONIUM_HEADLESS_MODE`` (``True``/``False``) environment
variables, so the same test code can run across browsers/CI without
changes.
"""

import logging
import os
from pathlib import Path
from typing import Union

from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.webdriver import WebDriver as ChromeDriver
from selenium.webdriver.firefox.options import Options as FireFoxOptions
from selenium.webdriver.firefox.service import Service as FireFoxService
from selenium.webdriver.firefox.webdriver import WebDriver as FireFoxDriver
from selenium.webdriver.ie.webdriver import WebDriver as IEDriver
from webdriver_manager.chrome import ChromeDriverManager  # type: ignore
from webdriver_manager.core.utils import ChromeType  # type: ignore
from webdriver_manager.firefox import GeckoDriverManager  # type: ignore

from pylonium.common.logger import setup_logging


def get_download_directory() -> str:
    """Return the default download directory (``<drive_root>/auto_download``)."""
    base_dir = str(Path.cwd()).split(os.path.sep, maxsplit=1)[0] + os.path.sep
    return str(base_dir) + "auto_download"


class WebDriverFactory:
    """Builds a Selenium WebDriver configured from environment variables.

    Reads ``PYLONIUM_BROWSER`` and ``PYLONIUM_HEADLESS_MODE`` to decide
    which browser to launch and whether to run headless, and manages
    driver binaries via ``webdriver-manager``.
    """

    WebDriverObject = Union[FireFoxDriver, ChromeDriver, IEDriver, None]

    def __init__(self) -> None:
        setup_logging()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.browser = str(os.getenv("PYLONIUM_BROWSER", "chromium"))
        self.logger.info("browser type is %s", self.browser)
        self.is_headless = os.getenv("PYLONIUM_HEADLESS_MODE", "False")
        self.logger.info("headless mode is %s", self.is_headless)
        download_directory = get_download_directory()
        self.logger.info("Value of file download folder path is %s", download_directory)
        self.chrome_download = os.getenv("TA_CHROME_USERPROFILE_STR_download.default_directory",
                                         download_directory)

    def get_web_driver(self) -> WebDriverObject:
        """Create and return a WebDriver instance for the configured browser.

        Returns:
            A ``FireFoxDriver``, ``ChromeDriver`` or ``IEDriver`` instance,
            depending on ``PYLONIUM_BROWSER``.

        Raises:
            ValueError: If ``PYLONIUM_BROWSER`` is not one of
                ``ie``, ``firefox``, ``chromium`` or ``chrome``.
        """
        if self.browser == "ie":
            return IEDriver()
        if self.browser == "firefox":
            ff_options = self.set_firefox_options()
            path = GeckoDriverManager().install()
            # driver = FireFoxDriver(service=FireFoxService(path), options=ff_options)
            return FireFoxDriver(service=FireFoxService(path), options=ff_options)
        if self.browser == "chromium":
            chrome_options = self.set_chrome_options()
            chrome_options.binary_location = os.getenv("TA_CHROME_OPTION_STR_BinaryLocation", "")
            chrome_driver = ChromeDriverManager(chrome_type=ChromeType.CHROMIUM).install()
            return ChromeDriver(service=ChromeService(chrome_driver), options=chrome_options)
        if self.browser == "chrome":
            chrome_options = self.set_chrome_options()
            chrome_driver = ChromeDriverManager().install()
            return ChromeDriver(service=ChromeService(chrome_driver), options=chrome_options)

        self.logger.error("Invalid browser type: %s", self.browser)
        raise ValueError(f"Invalid browser type: {self.browser}")

    @staticmethod
    def initialize_webdriver() -> WebDriverObject:
        """Convenience helper: build a factory and return a new driver."""
        wdf = WebDriverFactory()
        driver = wdf.get_web_driver()
        return driver

    def quit_webdriver(self, driver: WebDriverObject) -> None:
        """Quit the given driver, if any, swallowing a ``None`` driver.

        Args:
            driver: The WebDriver instance to quit.
        """
        try:
            if driver is not None:
                driver.quit()
                driver = None
        except Exception as exception:
            self.logger.error("When closing browser, received exception: %s", exception)
            raise exception

    def set_chrome_options(self) -> ChromeOptions:
        """Build Chrome/Chromium options (headless, download dir, sandboxing)."""
        chrome_options = ChromeOptions()
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument("--test-type")
        if self.is_headless == "True":
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('window-size=1920x1080')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_experimental_option("prefs", {
            "download.default_directory": self.chrome_download,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": False,
            "safebrowsing_for_trusted_sources_enabled": False
        })
        self.logger.debug("Chrome options are: %s", chrome_options)
        return chrome_options

    def set_firefox_options(self) -> FireFoxOptions:
        """Build Firefox options (headless, download dir, auto-download MIME types)."""
        options = FireFoxOptions()
        options.add_argument("--ignore-certificate-errors")
        options.set_preference("browser.download.folderList", 2)
        options.set_preference("browser.download.manager.showWhenStarting", False)
        download_dir = get_download_directory()
        options.set_preference("browser.download.dir", download_dir)
        file_list = "text/csv,application/x-msexcel,application/excel," \
                    "application/x-excel,application/vnd.ms-excel," \
                    "image/png,image/jpeg,text/html,text/plain,application/msword,application/xml"
        options.set_preference("browser.helperApps.neverAsk.saveToDisk", file_list)
        if self.is_headless == "True":
            options.add_argument("--headless")
        self.logger.debug("Firefox options are: %s", options)
        return options
