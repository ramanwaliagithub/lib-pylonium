"""Tests for ``wait_until_element_is_(not_)visible`` in ``pylonium.ext.driver``."""

import logging

import pytest

from pylonium.common.logger import setup_logging
from pylonium.ext.driver import *
from test.web_page_object import WebPageObjects


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestSeleniumExtensionsVisibilityOfElements:
    """Verifies visibility-waiting behavior against static, dynamic and always-hidden elements."""

    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    # wait_until_element_is_visible ---------->

    def test_wait_until_element_is_visible_1stmatch_hidden_2ndmatch_visible(self):
        """``wait_until_element_is_visible`` skips a hidden match and returns the visible one."""
        # wait_until_element_is_visible methods find the second, visible entry:
        assert "Disabled button text.", wait_until_element_is_visible(self.driver,
                                                                      *self.page_objects.static_paragraph_by, 1).text

    def test_wait_until_element_is_visible_always_hidden_times_out(self):
        """A permanently-hidden element causes ``wait_until_element_is_visible`` to time out."""
        with pytest.raises(NoSuchElementException):
            wait_until_element_is_visible(self.driver, *self.page_objects.hidden_input_by, 1)

    def test_wait_until_element_is_visible_dynamic_new_element(self):
        """A newly inserted element becomes visible to ``wait_until_element_is_visible`` after a click."""
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_visible")
        text = wait_until_element_is_visible(self.driver,
                                             *self.page_objects.dynamic_paragraph_xpath_after_by).text
        assert "Clicked!", text

    def test_wait_until_element_is_visible_dynamic_times_out(self):
        """Without the triggering click, the dynamic element never becomes visible and the wait times out."""
        self.logger.info("refresh")
        self.browser.refresh()
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait until element is visible")
        with pytest.raises(NoSuchElementException):
            wait_until_element_is_visible(self.driver,
                                          *self.page_objects.dynamic_paragraph_xpath_after_by, 1)

    def test_wait_until_element_is_visible_dynamic_showing(self):
        """Toggling visibility on shows a previously-hidden element that the wait then finds."""
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_element_is_visible")
        text = wait_until_element_is_visible(self.driver,
                                             *self.page_objects.dynamic_show_by).text
        assert "Showing this.", text

    def test_wait_until_element_is_visible_dynamic_showing_times_out(self):
        """Without toggling visibility, the element stays hidden and the wait times out."""
        self.logger.info("refresh")
        self.browser.refresh()
        self.logger.info("Click");
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_visible")
        with pytest.raises(NoSuchElementException):
            wait_until_element_is_visible(self.driver,
                                          *self.page_objects.dynamic_show_by, 1)

    # wait_until_element_is_not_visible ---------->

    def test_wait_until_element_is_not_visible_always_hidden(self):
        """An always-hidden element immediately satisfies ``wait_until_element_is_not_visible``."""
        wait_until_element_is_not_visible(self.driver, *self.page_objects.hidden_input_by, 1)

    def test_wait_until_element_is_not_visible_always_visible_times_out(self):
        """A permanently-visible element times out the wait, but a hidden duplicate still passes."""
        with pytest.raises(ValueError):
            wait_until_element_is_not_visible(self.driver,
                                              *self.page_objects.dynamic_paragraph_by, 1)

        # Many Elements: 1st hidden, 2nd visible -> 2nd one is always found:
        wait_until_element_is_not_visible(self.driver, *self.page_objects.static_paragraph_by, 1)

    def test_wait_until_element_is_not_visible_not_existing(self):
        """A locator with no matches also satisfies ``wait_until_element_is_not_visible``."""
        wait_until_element_is_not_visible(self.driver,
                                          *self.page_objects.not_existing_element_by, 1)

    def test_wait_until_element_is_not_visible_dynamic_hiding(self):
        """Toggling visibility off hides a previously-visible element."""
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_element_is_not_visible")
        wait_until_element_is_not_visible(self.driver, *self.page_objects.dynamic_hide_by)
