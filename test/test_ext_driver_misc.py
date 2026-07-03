import logging

import pytest
from selenium.common import StaleElementReferenceException, NoSuchElementException

from pylonium.common.logger import setup_logging
# from pylonium.ext.driver import *
from pylonium.ext.driver import is_element_visible, is_element_clickable, wait_until_element_is_clickable, \
    wait_until_text_node_equals, is_element_present_in_dom, find_visible_element, find_visible_elements, \
    find_clickable_element, find_clickable_elements
from pylonium.ext.element import wait_until_child_element_is_stale

from test.web_page_object import WebPageObjects




@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestSeleniumExtensionsMisc:
    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        self.page_objects = WebPageObjects(self.driver)

    def test_find_visible_element(self):
        # Webdriver native methods find the first (or all) entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        element = self.driver.find_element(*self.page_objects.static_paragraph_by)
        assert "Static hidden paragraph text.", self.browser.execute_java_script(
            "return arguments[0].innerHTML", element)
        # FindVisibleelement method finds the second, visible entry:
        assert "Disabled button text.", find_visible_element(self.driver, *self.page_objects.static_paragraph_by).text

    def test_find_visible_element_no_such_element_exception(self):
        # No element exists:
        with pytest.raises(NoSuchElementException):
            find_visible_element(self.driver, *self.page_objects.not_existing_element_by)

        # Only invisible element exists:
        self.driver.find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_visible_element(self.driver, *self.page_objects.hidden_paragraph_by)

    def test_FindVisibleelements(self):
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # FindVisibleelements method finds two visible entries:
        assert 2 == len(find_visible_elements(self.driver, *self.page_objects.static_paragraph_by))

    def test_FindVisibleelements_NoHits(self):
        # No element exists:
        elements = find_visible_elements(self.driver, *self.page_objects.not_existing_element_by)
        elements_count = len(elements)
        assert 0 == elements_count
        # Only invisible element exists:
        assert 1 == len(self.driver.find_elements(*self.page_objects.hidden_paragraph_by))
        assert 0 == len(find_visible_elements(self.driver, *self.page_objects.hidden_paragraph_by))

    # find_clickableelement/s ---------->

    def test_find_clickable_element(self):
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # find_clickableelement method finds the third, visible & enabled entry:
        assert "Visible paragraph text.", find_clickable_element(self.driver,
                                                                 *self.page_objects.static_paragraph_by).text

    def test_find_clickable_element_NoSuchelementException(self):
        # No element exists:
        with pytest.raises(NoSuchElementException):
            find_clickable_element(self.driver, *self.page_objects.not_existing_element_by)

            # Only invisible element exists:
        self.driver.find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_clickable_element(self.driver, *self.page_objects.hidden_paragraph_by)

    def test_find_clickableelements(self):
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # FindVisibleelements method finds exactly one visible and enabled entry:
        assert 1 == len(find_clickable_elements(self.driver, *self.page_objects.static_paragraph_by))

    def test_find_clickableelements_NoHits(self):
        # No element exists:
        assert 0 == len(find_clickable_elements(self.driver, *self.page_objects.not_existing_element_by))
        # Only invisible element exists:
        assert 1 == len(self.driver.find_elements(*self.page_objects.hidden_paragraph_by))
        assert 0 == len(find_clickable_elements(self.driver, *self.page_objects.hidden_paragraph_by))

    # IselementPresentInDOM ---------->

    def test_is_element_present_in_dOM(self):
        # One element:
        assert is_element_present_in_dom(self.driver, *self.page_objects.static_paragraph_by)
        # Hidden element:
        assert is_element_present_in_dom(self.driver, *self.page_objects.hidden_input_by)
        # Several elements:
        assert is_element_present_in_dom(self.driver, *self.page_objects.all_divs_by)
        # No element:
        assert not is_element_present_in_dom(self.driver, *self.page_objects.not_existing_element_by)

    # IselementVisible ---------->

    def test_is_element_visible(self):
        # One element:
        assert is_element_visible(self.driver, *self.page_objects.dynamic_paragraph_by)
        # Hidden element:
        assert not is_element_visible(self.driver, *self.page_objects.hidden_input_by)
        # Several elements:
        assert is_element_visible(self.driver, *self.page_objects.all_divs_by)
        # No element:
        assert not is_element_visible(self.driver, *self.page_objects.not_existing_element_by)
        # Many elements: 1st hidden, 2nd visible -> 2nd one is found:
        assert is_element_visible(self.driver, *self.page_objects.static_paragraph_by)

    # IselementClickable ---------->

    def test_is_element_clickable(self):
        # One element:
        assert is_element_clickable(self.driver, *self.page_objects.dynamic_paragraph_by)
        # Hidden element:
        assert not is_element_clickable(self.driver, *self.page_objects.hidden_input_by)
        # Several elements:
        assert is_element_clickable(self.driver, *self.page_objects.all_divs_by)
        # No element:
        assert not is_element_clickable(self.driver, *self.page_objects.not_existing_element_by)
        # Many elements: 1st hidden, 2nd disabled, 3rd enabled -> 3rd one is found:
        assert is_element_clickable(self.driver, *self.page_objects.static_paragraph_by)

    # test_wait_until_element_is_clickable ---------->

    def test_wait_until_element_is_clickable(self):
        wait_until_element_is_clickable(self.driver, *self.page_objects.dynamic_paragraph_by, 1).click()

    def test_wait_until_element_is_clickable_stale_element(self):
        element = wait_until_element_is_clickable(self.driver, *self.page_objects.dynamic_paragraph_by, 1)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            element.click()

            # WaitUntilelementIsStale ---------->

    def test_wait_until_element_is_stale_normal_web_element(self):
        element_by = self.driver.find_element(*self.page_objects.dynamic_paragraph_by)
        with pytest.raises(Exception):
            wait_until_child_element_is_stale(element_by, 1)

        self.browser.refresh()  # refresh page to make all earlier searched elements stale
        element_by2 = wait_until_child_element_is_stale(element_by, 1)

        with pytest.raises(StaleElementReferenceException):
            element_by2.click()

    # wait_until_text_node_equals ---------->

    def test_wait_until_text_node_equals_finds_first_visible_element_text(self):
        wait_until_text_node_equals(self.driver, *self.page_objects.static_paragraph_by, "Disabled button text.", 1)

    def test_wait_until_text_node_equals_dynamic_text(self):
        #self.browser.refresh()
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_text_node_equals")
        wait_until_text_node_equals(self.driver, *self.page_objects.dynamic_visibility_by, "Showing this.")

    def test_wait_until_text_node_equals_dynamic_text_times_out(self):
        self.browser.refresh()
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_text_node_equals")
        with pytest.raises(Exception):
            wait_until_text_node_equals(self.driver, *self.page_objects.dynamic_visibility_by,
                                                               "Showing this.", 1)

