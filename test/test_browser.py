"""Tests for the ``Browser`` class: navigation, windows, downloads and page capture."""

import logging
import os
import time
from pathlib import Path

import pytest

from pylonium.browser.webdriver_factory import get_download_directory
from pylonium.common.logger import setup_logging
from pylonium.common.retry import retry
from pylonium.ext.driver import wait_and_click
from test.web_page_object import WebPageObjects


@retry(timeout=30)
def file_check(file_path):
    """Raise until ``file_path`` exists on disk, then return ``True``."""
    if os.path.isfile(file_path):
        return True
    else:
        raise ValueError("%s isn't a file!" % file_path)


@retry(timeout=120)
def wait_until_file_exists(file):
    """Poll (up to 120s) until ``file`` exists on disk."""
    return file_check(file)


download_dir = get_download_directory()


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestBrowser:
    """End-to-end checks for ``pylonium.browser.browser.Browser`` against testpage.html."""

    setup_logging()
    logger = logging.getLogger(__name__)
    dir_path = str(Path(__file__).parent.absolute())
    test_page_url = dir_path + "\\testpage.html"
    new_url = test_page_url.replace(os.sep, '/')

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    def test_verify_url_contains(self):
        """``verify_url_contains`` matches a substring of the current URL."""
        self.logger.info("test verify url contains")
        assert self.browser.verify_url_contains('testpage'), "Url does not contain string : {}".format("testPage")

    def test_verify_title_is(self):
        """``verify_title_is`` matches the page's exact title."""
        self.logger.info("test verify title is")
        expected_title = 'My Test Title'
        assert self.browser.verify_title_is(expected_title), "Title: {}, is not found".format(expected_title)

    def test_verify_window_count(self):
        """Opening a new tab increments the count seen by ``verify_window_count``."""
        self.logger.info("test verify window count")
        start_count = self.browser.get_window_count()
        self.browser.get_current_window()
        self.browser.execute_java_script("window.open(\"" + self.new_url + "\");")
        new_count = start_count + 1
        assert self.browser.verify_window_count(
            new_count), "Expected count: {}, is not equal to actual count: {}".format(
            new_count, self.browser.get_window_count())

    def test_switch_to_window(self):
        """Switching to a newly opened window changes the active window handle."""
        self.logger.info("test switch to window")
        win1 = self.browser.get_current_window()
        self.browser.execute_java_script("window.open(\"" + self.new_url + "\");")
        all_windows = self.browser.get_all_windows()
        self.browser.switch_to_window(all_windows[1])
        win2 = self.browser.get_current_window()
        assert win1 is not win2

    def test_get_window_height(self):
        """``get_window_height`` returns a value without raising."""
        self.logger.info("test get window height")
        height = self.browser.get_window_height()
        self.logger.info("Value of Height is %s", height)

    def test_download(self):
        """Clicking the download link produces the expected file on disk."""
        wait_and_click(self.driver, *self.page_objects.download_button_by)
        wait_until_file_exists(f"{download_dir}{os.sep}download.txt")

    def test_save_web_page(self):
        """``save_web_page`` writes a screenshot file to the given path."""
        self.logger.info("test save web page")
        new_dir = self.create_directory()
        file_sufix = "_" + str(round(time.time() * 1000))
        image = type(self).__name__ + file_sufix + ".png"
        saved_image = new_dir.joinpath(image)
        self.browser.save_web_page(str(saved_image))
        wait_until_file_exists(saved_image)

    def test_save_page_source(self):
        """``save_page_source`` writes the page's HTML to the given path."""
        self.logger.info("test save page source")
        new_dir = self.create_directory()
        file_suffix = "_" + str(round(time.time() * 1000))
        html_file = type(self).__name__ + file_suffix + ".html"
        saved_file = new_dir.joinpath(html_file)
        self.browser.save_page_source(str(saved_file))
        wait_until_file_exists(saved_file)

    def create_directory(self):
        """Return the ``./screenshots`` directory, creating it if missing."""
        path = Path.cwd().joinpath('screenshots')
        try:
            path.mkdir(parents=True, exist_ok=False)
        except FileExistsError:
            self.logger.info("Folder is already there")
        return path
