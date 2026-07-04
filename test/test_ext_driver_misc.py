"""Tests for the visibility/clickability/staleness helpers in ``pylonium.ext.driver``.

Covers ``find_visible_element(s)``, ``find_clickable_element(s)``,
``is_element_*`` predicates, ``wait_until_element_is_clickable``,
``wait_until_child_element_is_stale`` and ``wait_until_text_node_equals``.
"""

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
    """Miscellaneous element-state checks against testpage.html."""

    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    def test_find_visible_element(self):
        """``find_visible_element`` skips a hidden match and returns the visible one."""
        # Webdriver native methods find the first (or all) entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        element = self.driver.find_element(*self.page_objects.static_paragraph_by)
        assert "Static hidden paragraph text.", self.browser.execute_java_script(
            "return arguments[0].innerHTML", element)
        # FindVisibleelement method finds the second, visible entry:
        assert "Disabled button text.", find_visible_element(self.driver, *self.page_objects.static_paragraph_by).text

    def test_find_visible_element_no_such_element_exception(self):
        """``find_visible_element`` raises when no element, or only a hidden one, matches."""
        # No element exists:
        with pytest.raises(NoSuchElementException):
            find_visible_element(self.driver, *self.page_objects.not_existing_element_by)

        # Only invisible element exists:
        self.driver.find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_visible_element(self.driver, *self.page_objects.hidden_paragraph_by)

    def test_FindVisibleelements(self):
        """``find_visible_elements`` returns only the visible subset of all matches."""
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # FindVisibleelements method finds two visible entries:
        assert 2 == len(find_visible_elements(self.driver, *self.page_objects.static_paragraph_by))

    def test_FindVisibleelements_NoHits(self):
        """``find_visible_elements`` returns an empty list when nothing matches or is visible."""
        # No element exists:
        elements = find_visible_elements(self.driver, *self.page_objects.not_existing_element_by)
        elements_count = len(elements)
        assert 0 == elements_count
        # Only invisible element exists:
        assert 1 == len(self.driver.find_elements(*self.page_objects.hidden_paragraph_by))
        assert 0 == len(find_visible_elements(self.driver, *self.page_objects.hidden_paragraph_by))

    # find_clickableelement/s ---------->

    def test_find_clickable_element(self):
        """``find_clickable_element`` returns the one match that is both visible and enabled."""
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # find_clickableelement method finds the third, visible & enabled entry:
        assert "Visible paragraph text.", find_clickable_element(self.driver,
                                                                 *self.page_objects.static_paragraph_by).text

    def test_find_clickable_element_NoSuchelementException(self):
        """``find_clickable_element`` raises when no element, or only a hidden one, matches."""
        # No element exists:
        with pytest.raises(NoSuchElementException):
            find_clickable_element(self.driver, *self.page_objects.not_existing_element_by)

            # Only invisible element exists:
        self.driver.find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_clickable_element(self.driver, *self.page_objects.hidden_paragraph_by)

    def test_find_clickableelements(self):
        """``find_clickable_elements`` returns only the visible-and-enabled subset of all matches."""
        # Webdriver native method finds all the entries:
        assert 3 == len(self.driver.find_elements(*self.page_objects.static_paragraph_by))
        # FindVisibleelements method finds exactly one visible and enabled entry:
        assert 1 == len(find_clickable_elements(self.driver, *self.page_objects.static_paragraph_by))

    def test_find_clickableelements_NoHits(self):
        """``find_clickable_elements`` returns an empty list when nothing matches or is clickable."""
        # No element exists:
        assert 0 == len(find_clickable_elements(self.driver, *self.page_objects.not_existing_element_by))
        # Only invisible element exists:
        assert 1 == len(self.driver.find_elements(*self.page_objects.hidden_paragraph_by))
        assert 0 == len(find_clickable_elements(self.driver, *self.page_objects.hidden_paragraph_by))

    # IselementPresentInDOM ---------->

    def test_is_element_present_in_dOM(self):
        """``is_element_present_in_dom`` is true for single/hidden/multiple matches, false for none."""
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
        """``is_element_visible`` ignores hidden matches and finds the visible one among many."""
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
        """``is_element_clickable`` requires both visible and enabled, skipping hidden/disabled matches."""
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
        """The returned element from ``wait_until_element_is_clickable`` can be clicked."""
        wait_until_element_is_clickable(self.driver, *self.page_objects.dynamic_paragraph_by, 1).click()

    def test_wait_until_element_is_clickable_stale_element(self):
        """A page refresh stales the previously located element, so a later click raises."""
        element = wait_until_element_is_clickable(self.driver, *self.page_objects.dynamic_paragraph_by, 1)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            element.click()

            # WaitUntilelementIsStale ---------->

    def test_wait_until_element_is_stale_normal_web_element(self):
        """``wait_until_child_element_is_stale`` times out while the element is fresh, then succeeds after refresh."""
        element_by = self.driver.find_element(*self.page_objects.dynamic_paragraph_by)
        with pytest.raises(Exception):
            wait_until_child_element_is_stale(element_by, 1)

        self.browser.refresh()  # refresh page to make all earlier searched elements stale
        element_by2 = wait_until_child_element_is_stale(element_by, 1)

        with pytest.raises(StaleElementReferenceException):
            element_by2.click()

    # wait_until_text_node_equals ---------->

    def test_wait_until_text_node_equals_finds_first_visible_element_text(self):
        """``wait_until_text_node_equals`` reads text from the visible match among duplicates."""
        wait_until_text_node_equals(self.driver, *self.page_objects.static_paragraph_by, "Disabled button text.", 1)

    def test_wait_until_text_node_equals_dynamic_text(self):
        """``wait_until_text_node_equals`` waits for text that only appears after an interaction."""
        #self.browser.refresh()
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_text_node_equals")
        wait_until_text_node_equals(self.driver, *self.page_objects.dynamic_visibility_by, "Showing this.")

    def test_wait_until_text_node_equals_dynamic_text_times_out(self):
        """Without the triggering click, ``wait_until_text_node_equals`` times out and raises."""
        self.browser.refresh()
        self.logger.info("Click")
        self.page_objects.dynamic_visibility().click()
        self.logger.info("wait_until_text_node_equals")
        with pytest.raises(Exception):
            wait_until_text_node_equals(self.driver, *self.page_objects.dynamic_visibility_by,
                                                               "Showing this.", 1)

