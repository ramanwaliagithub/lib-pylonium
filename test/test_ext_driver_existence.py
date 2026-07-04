"""Tests for DOM-presence helpers in ``pylonium.ext.driver`` (present/not-present, indexed existence)."""

import logging

import pytest

from pylonium.common.logger import setup_logging

from pylonium.ext.driver import wait_until_element_present_in_dom, is_element_present_in_dom, \
    wait_until_element_at_index_exists, wait_until_element_is_not_present_in_dom
from test.web_page_object import WebPageObjects


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestWebDriverExtensionsExistence:
    """Verifies ``wait_until_element_present_in_dom`` and related existence helpers."""

    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    def test_wait_until_element_present_in_dom_dynamic(self):
        """Clicking adds a dynamic element that ``wait_until_element_present_in_dom`` then finds."""
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_present_in_dom")
        text = wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_after_by).text
        assert "Clicked!" == text

    def test_wait_until_element_present_in_dom_dynamic_timesOut(self):
        """Without the triggering click, ``wait_until_element_present_in_dom`` times out and raises."""
        self.logger.info("refresh")
        self.browser.refresh()
        self.logger.info("wait_until_element_present_in_dom")
        with pytest.raises(Exception):
            wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_after_by, 1)

    def test_wait_until_element_present_in_dom_hidden_element(self):
        """A hidden-but-present element is still found (presence != visibility)."""
        self.logger.info("DynamicParagraph")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("HiddenInput")
        assert "Hidden input", wait_until_element_present_in_dom(self.driver, *self.page_objects.hidden_input_by,
                                                                 1).get_attribute("value")

    # wait_until_element_is_not_present_in_dom ---------->

    def test_wait_until_element_is_not_present_in_dom_removed(self):
        """After the element is removed from the DOM, presence checks confirm it's gone."""
        self.logger.info("Click")
        self.page_objects.dynamic_remove().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.dynamic_remove_by)
        assert not is_element_present_in_dom(self.driver, *self.page_objects.dynamic_remove_by)

    def test_wait_until_element_is_not_present_in_dom_dynamic(self):
        """The 'before click' element disappears once its 'after click' replacement is inserted."""
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_before_by)
        assert "Clicked!" == self.page_objects.dynamic_paragraph_xpath_after().text

    def test_wait_until_element_is_not_present_in_dom_dynamic_timesOut(self):
        """A still-present element causes ``wait_until_element_present_in_dom`` to time out."""
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        with pytest.raises(Exception):
            wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_before_by, 1)

    def test_wait_until_element_is_not_present_in_dom_Aalways_hidden_timesOut(self):
        """A permanently-present hidden element causes the 'not present' wait to time out."""
        with pytest.raises(Exception):
            wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.hidden_input_by, 1)

    # wait_until_element_at_index_exists ---------->

    def test_wait_until_element_at_index_exists_dynamic(self):
        """Clicking 'add' grows the list, and index 2 becomes reachable once the item exists."""
        assert 2 == len(self.page_objects.dynamic_adds())
        self.page_objects.dynamic_add_parent().click()
        text = wait_until_element_at_index_exists(self.driver, *self.page_objects.dynamic_add_by, 2).text
        assert "3" == text
        assert 3 == len(self.page_objects.dynamic_adds())

    def test_wait_until_element_at_index_exists_timesOut(self):
        """Without adding an item, waiting for index 2 to exist times out."""
        self.browser.refresh()
        assert 2 == len(self.page_objects.dynamic_adds())
        with pytest.raises(Exception):
            wait_until_element_at_index_exists(self.driver, *self.page_objects.dynamic_add_by, 2, 1)
