"""Tests for ``Browser`` window/driver teardown behavior (``close_window``, ``quit_driver``, etc.)."""

import logging
from pathlib import Path

import pytest

from pylonium.browser.browser import Browser
from pylonium.common.logger import setup_logging
from pylonium.common.retry import retry
from pylonium.ext.driver import is_element_clickable
from test.web_page_object import WebPageObjects


def open_and_switch_to_new_window(browser):
    """Open a new window/tab, wait for it to appear, and switch focus to it.

    Returns:
        The new window's handle, or ``None`` if it never appeared within
        the retry timeout.
    """
    start_count = browser.get_window_count()
    browser.driver.execute_script("window.open();")

    @retry(timeout=10)
    def _get_window_handle():
        if start_count < browser.get_window_count():
            handle = browser.get_all_windows()[-1]
            browser.switch_to_window(handle)
            return handle
        return None

    return _get_window_handle()


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestBrowserClosing:
    """Verifies window-closing and driver-quitting semantics of ``Browser``."""

    setup_logging()
    logger = logging.getLogger(__name__)
    dir_path = str(Path(__file__).parent.absolute())
    test_page_url = dir_path + "\\testpage.html"

    def test_Close_LastWindow(self):
        """Quitting the driver with a single open window clears ``browser.driver``."""
        assert self.browser.get_window_count() == 1
        self.browser.quit_driver()
        self.driver = self.browser.driver
        assert self.driver is None

    def test_close_Several_Windows(self):
        """``close_window`` steps back through windows in LIFO order, leaving the browser usable."""
        self.browser = Browser(url=self.test_page_url)
        self.driver = self.browser.driver
        page_objects = WebPageObjects(self.driver)
        win1_handle = self.browser.get_current_window()
        win2_handle = open_and_switch_to_new_window(self.browser)
        open_and_switch_to_new_window(self.browser)
        self.browser.close_window()
        assert self.browser.get_current_window() == win2_handle
        self.browser.close_window()
        assert self.browser.get_current_window() == win1_handle
        # Check that some webelement could be accessed:
        assert is_element_clickable(self.driver, *page_objects.dynamic_paragraph_by)
        self.browser.close_all_windows()
