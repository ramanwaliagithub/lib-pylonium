import logging

import pytest

from pylonium.common.logger import setup_logging

from pylonium.ext.driver import wait_until_element_present_in_dom, is_element_present_in_dom, \
    wait_until_element_at_index_exists, wait_until_element_is_not_present_in_dom
from test.web_page_object import WebPageObjects


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestWebDriverExtensionsExistence:
    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        self.page_objects = WebPageObjects(self.driver)

    def test_wait_until_element_present_in_dom_dynamic(self):
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_present_in_dom")
        text = wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_after_by).text
        assert "Clicked!" == text

    def test_wait_until_element_present_in_dom_dynamic_timesOut(self):
        self.logger.info("refresh")
        self.browser.refresh()
        self.logger.info("wait_until_element_present_in_dom")
        with pytest.raises(Exception):
            wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_after_by, 1)

    def test_wait_until_element_present_in_dom_hidden_element(self):
        self.logger.info("DynamicParagraph")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("HiddenInput")
        assert "Hidden input", wait_until_element_present_in_dom(self.driver, *self.page_objects.hidden_input_by,
                                                                 1).get_attribute("value")

    # wait_until_element_is_not_present_in_dom ---------->

    def test_wait_until_element_is_not_present_in_dom_removed(self):
        self.logger.info("Click")
        self.page_objects.dynamic_remove().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.dynamic_remove_by)
        assert not is_element_present_in_dom(self.driver, *self.page_objects.dynamic_remove_by)

    def test_wait_until_element_is_not_present_in_dom_dynamic(self):
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_before_by)
        assert "Clicked!" == self.page_objects.dynamic_paragraph_xpath_after().text

    def test_wait_until_element_is_not_present_in_dom_dynamic_timesOut(self):
        self.logger.info("Click")
        self.page_objects.dynamic_paragraph().click()
        self.logger.info("wait_until_element_is_not_present_in_dom")
        with pytest.raises(Exception):
            wait_until_element_present_in_dom(self.driver, *self.page_objects.dynamic_paragraph_xpath_before_by, 1)

    def test_wait_until_element_is_not_present_in_dom_Aalways_hidden_timesOut(self):
        with pytest.raises(Exception):
            wait_until_element_is_not_present_in_dom(self.driver, *self.page_objects.hidden_input_by, 1)

    # wait_until_element_at_index_exists ---------->

    def test_wait_until_element_at_index_exists_dynamic(self):
        assert 2 == len(self.page_objects.dynamic_adds())
        self.page_objects.dynamic_add_parent().click()
        text = wait_until_element_at_index_exists(self.driver, *self.page_objects.dynamic_add_by, 2).text
        assert "3" == text
        assert 3 == len(self.page_objects.dynamic_adds())

    def test_wait_until_element_at_index_exists_timesOut(self):
        self.browser.refresh()
        assert 2 == len(self.page_objects.dynamic_adds())
        with pytest.raises(Exception):
            wait_until_element_at_index_exists(self.driver, *self.page_objects.dynamic_add_by, 2, 1)
