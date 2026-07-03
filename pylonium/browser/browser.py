"""Browser abstraction wrapping a Selenium WebDriver instance."""

import logging
from pathlib import Path
from traceback import print_stack
from typing import List, Any

from selenium.webdriver.remote.webdriver import WebDriver

from pylonium.browser.webdriver_factory import WebDriverFactory
from pylonium.common.logger import setup_logging
from pylonium.common.retry import retry


class Browser:
    """High-level browser control built on top of a Selenium WebDriver.

    Wraps window, navigation and page-capture operations that are common
    across test suites, with built-in logging and retry support. If no
    driver is supplied, one is created via :class:`WebDriverFactory`
    (configured through the ``PYLONIUM_BROWSER``/``PYLONIUM_HEADLESS_MODE``
    environment variables).
    """

    def __init__(self, driver: WebDriver = None, implicit_wait: int = 30, url: str = "") -> None:
        """Initialize the browser, optionally launching a driver and navigating.

        Args:
            driver: An existing WebDriver instance to wrap. If ``None``, a
                new driver is created via :class:`WebDriverFactory`.
            implicit_wait: Selenium implicit wait, in seconds.
            url: If non-empty, navigate to this URL immediately.
        """
        setup_logging()
        self.logger = logging.getLogger(self.__class__.__name__)
        self.driver = driver
        if driver is None:
            self.logger.info("Launching Driver in Browser")
            wdf = WebDriverFactory()
            self.driver = wdf.get_web_driver()
        self.set_implicit_wait(implicit_wait)
        if url != "":
            self.navigate_to_url(url)

    def set_implicit_wait(self, implicit_wait: int = 30) -> None:
        """Set the driver's implicit wait timeout.

        Args:
            implicit_wait: Timeout in seconds.
        """
        self.logger.info("implicitly wait is %s", implicit_wait)
        self.driver.implicitly_wait(implicit_wait)

    def maximize_window(self) -> None:
        """Maximize the current browser window."""
        self.logger.info("maximizing window")
        self.driver.maximize_window()

    @retry()
    def navigate_to_url(self, url: str) -> bool:
        """Navigate the browser to the given URL, retrying on failure.

        Args:
            url: The URL to open.

        Returns:
            ``True`` once navigation succeeds.
        """
        self.logger.info("navigate to url %s", url)
        self.driver.get(url)
        return True

    @retry()
    def verify_title_is(self, expected_title: str) -> bool:
        """Check whether the page title matches, retrying until it does.

        Args:
            expected_title: The title to compare against.

        Returns:
            ``True`` if the current title equals ``expected_title``.
        """
        self.logger.info("expected_title %s", expected_title)
        if self.driver.title == expected_title:
            return True

        return False

    @retry()
    def execute_java_script(self, script: str) -> bool:
        """Execute a JavaScript snippet in the current page context.

        Args:
            script: The JavaScript source to execute.

        Returns:
            ``True`` once the script has executed.
        """
        self.logger.info("script %s", script)
        self.driver.execute_script(script)
        return True

    def get_current_window(self) -> str:
        """Return the handle of the currently focused window."""
        self.logger.info("get current window")
        return self.driver.current_window_handle

    def get_window_count(self) -> int:
        """Return the number of open browser windows/tabs."""
        self.logger.info("get window count")
        return len(self.driver.window_handles)

    def quit_driver(self) -> None:
        """Quit the underlying WebDriver and release its resources."""
        self.logger.info("quitting driver")
        try:
            if self.driver is not None:
                self.driver.quit()
                self.driver = None
        except Exception as exception:
            self.logger.error("When closing browser, received exception: %s", exception)
            raise exception

    def close_window(self) -> None:
        """Close the current window and switch focus to the last remaining one.

        If it is the only open window, quits the driver entirely instead.
        """
        self.logger.info("closing current window")
        count = self.get_window_count()
        self.logger.info("total windows count %s", count)
        if count == 1:
            self.quit_driver()
        else:
            self.driver.close()
            window = self.get_all_windows()[-1]
            self.switch_to_window(window)

    def close_all_windows(self) -> None:
        """Close every open window, quitting the driver at the end."""
        self.logger.info("closing all windows")
        count = self.get_window_count()
        self.logger.info("total windows count %s", count)
        for i in self.get_all_windows():
            self.logger.info("for loop close browser")
            if count == 1:
                self.quit_driver()
            if self.driver is not None:
                self.switch_to_window(i)
                self.driver.close()
            count -= 1

    @retry()
    def verify_window_count(self, expected_count: int) -> bool:
        """Check the number of open windows, retrying until it matches.

        Args:
            expected_count: The expected number of open windows.

        Returns:
            ``True`` if the current window count equals ``expected_count``.
        """
        self.logger.info("expected_count %s", expected_count)
        if self.get_window_count() == expected_count:
            return True

        return False

    def get_all_windows(self) -> List[str]:
        """Return the handles of all currently open windows/tabs."""
        self.logger.info("Getting browser window %s", self.driver.window_handles)
        return self.driver.window_handles

    @retry()
    def switch_to_window(self, window_name: str) -> bool:
        """Switch focus to the window with the given handle.

        Args:
            window_name: The window handle to switch to.

        Returns:
            ``True`` once the switch succeeds.
        """
        self.logger.info("switch to window %s", window_name)
        self.driver.switch_to.window(window_name)
        return True

    @retry()
    def get_current_url(self) -> str:
        """Return the URL currently loaded in the focused window."""
        self.logger.info("get current url")
        return self.driver.current_url

    @retry()
    def verify_url_is(self, url: str) -> bool:
        """Check the current URL for an exact match, retrying until it matches.

        Args:
            url: The URL to compare against.

        Returns:
            ``True`` if the current URL equals ``url``.
        """
        self.logger.info("verify url is: %s", url)
        if self.driver.current_url == url:
            return True

        return False

    @retry()
    def verify_url_contains(self, url: str) -> bool:
        """Check whether the current URL contains a substring, retrying until it does.

        Args:
            url: The substring to look for in the current URL.

        Returns:
            ``True`` if ``url`` is a substring of the current URL.
        """
        self.logger.info("url: %s", url)
        return url in self.driver.current_url

    def refresh(self) -> None:
        """Reload the current page."""
        self.logger.info("")
        self.driver.refresh()

    def get_window_height(self) -> Any:
        """Return the current window's height in pixels."""
        self.logger.info("")
        window_size = self.driver.get_window_size()
        window_height = window_size["height"]
        return window_height

    def get_window_width(self) -> Any:
        """Return the current window's width in pixels."""
        self.logger.info("")
        window_size = self.driver.get_window_size()
        window_width = window_size["width"]
        return window_width

    def save_web_page(self, file: Path) -> None:
        """Save a screenshot of the current page to disk.

        Args:
            file: Destination path for the screenshot image.
        """
        try:
            self.driver.get_screenshot_as_file(file)
            self.logger.info("Screenshot save to directory: %s", file)
        except IOError as io_error:
            self.logger.error("Exception Occurred when taking screenshot %s", io_error)
            print_stack()

    def save_page_source(self, html_file: Path) -> None:
        """Save the current page's HTML source to disk.

        Args:
            html_file: Destination path for the HTML file.
        """
        try:
            html_content = self.driver.page_source

            with open(html_file, "w", encoding="utf-8") as file:
                file.write(str(html_content))
                self.logger.info("page source save to directory: %s", html_file)
        except Exception as exception:
            self.logger.error("Exception Occurred when getting page source %s", exception)
            print_stack()

    def get_web_page_as_png(self) -> bytes:
        """Return a screenshot of the current page as PNG bytes."""
        return self.driver.get_screenshot_as_png()
