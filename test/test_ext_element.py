"""Tests for the child-element helpers in ``pylonium.ext.element``.

Covers ``is_child_stale``, ``has_child_*``, ``find_visible_child_element(s)``,
``find_clickable_child_element(s)`` and ``enter_text_in_child``.
"""

import logging
import time

import pytest
from selenium.common import StaleElementReferenceException, NoSuchElementException
from selenium.webdriver.common.by import By

from pylonium.common.logger import setup_logging
from pylonium.ext.element import is_child_stale, has_child_present_in_dom, has_child_visible, has_child_clickable, \
    find_visible_child_element, find_visible_child_elements, find_clickable_child_element, \
    find_clickable_child_elements, enter_text_in_child
from test.web_page_object import WebPageObjects




@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestWebElementsExtensions:
    """Verifies descendant-scoped element lookups and interactions against testpage.html."""

    setup_logging()
    logger = logging.getLogger(__name__)
    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    # IsStale ---------->

    def test_is_stale_normal_webelement(self):
        """A page refresh turns a previously-fresh element stale."""
        element = self.driver.find_element(*self.page_objects.dynamic_paragraph_by)
        assert not is_child_stale(element)
        self.browser.refresh()  # refresh page to make all earlier searched elements stale
        assert is_child_stale(element)

    # has_childPresentInDOM ---------->

    def test_has_child_present_in_dom(self):
        """``has_child_present_in_dom`` is true for visible/hidden children, false for invalid selectors."""
        # Actual visible:
        parent_element = self.page_objects.dynamic_remove_parent()
        assert has_child_present_in_dom(parent_element, By.CSS_SELECTOR, "p[id='p_remove']")
        # Hidden Element:
        parent_element = self.page_objects.dynamic_visibility()
        assert has_child_present_in_dom(parent_element, By.ID, "p_show")
        # Invalid child:
        parent_element = self.page_objects.dynamic_remove_parent()
        assert not has_child_present_in_dom(parent_element, By.CSS_SELECTOR, "p[id='not_real_294']")
        # Invalid child, parent normal WebElement
        parent_element = self.driver.find_element(*self.page_objects.dynamic_remove_parent_by)
        assert not has_child_present_in_dom(parent_element, By.CSS_SELECTOR, "p[id='not_real_294']")

    # has_childVisible ---------->

    def test_has_child_visible(self):
        """``has_child_visible`` is true only for visible children, false for hidden/invalid ones."""
        # Actual visible:
        assert has_child_visible(self.page_objects.dynamic_remove_parent(),
                                 By.CSS_SELECTOR, "p[id='p_remove']")
        # Hidden Element:
        assert not has_child_visible(self.page_objects.dynamic_visibility(),
                                     By.CSS_SELECTOR, "p_show")
        # Disabled Element:
        assert has_child_visible(self.page_objects.static_div(),
                                 By.CSS_SELECTOR, "button[id='p_static']")
        # Invalid child:
        assert not has_child_visible(self.page_objects.dynamic_remove_parent(),
                                     By.CSS_SELECTOR, "p[id='not_real_294']")
        # Invalid child, parent normal WebElement
        assert not has_child_visible(self.driver.find_element(*self.page_objects.dynamic_remove_parent_by),
                                     By.CSS_SELECTOR, "p[id='not_real_294']")
        # Many children: 1st hidden, 2nd visible -> 2nd one is found:
        assert has_child_visible(self.page_objects.static_div(), By.ID, "p_static")

    def test_has_child_visible_parent_stale(self):
        """``has_child_visible`` propagates ``StaleElementReferenceException`` when the parent is stale."""
        element = self.driver.find_element(*self.page_objects.dynamic_remove_parent_by)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            assert has_child_visible(element, By.CSS_SELECTOR, "p[id='p_remove']")

    # has_child_clickable ---------->
    def test_has_child_clickable(self):
        """``has_child_clickable`` requires visible-and-enabled, skipping hidden/disabled children."""
        # Actual visible:
        assert has_child_clickable(self.page_objects.dynamic_remove_parent(), By.CSS_SELECTOR, "p[id='p_remove']")
        # Hidden Element:
        assert not has_child_clickable(self.page_objects.dynamic_visibility(), By.ID, "p_show")
        # Disabled Element:
        assert not has_child_clickable(self.page_objects.static_div(), By.CSS_SELECTOR, "button[id='p_static']")
        # Invalid child:
        assert not has_child_clickable(self.page_objects.dynamic_remove_parent(),
                                       By.CSS_SELECTOR, "p[id='not_real_294']")
        # Invalid child, parent normal WebElement
        assert not has_child_clickable(self.driver.find_element(*self.page_objects.dynamic_remove_parent_by)
                                       , By.CSS_SELECTOR, "p[id='not_real_294']")
        # Many Elements: 1st hidden, 2nd visible & disable, 3rd visible -> 3rd one is found:
        assert has_child_clickable(self.page_objects.static_div(), By.ID, "p_static")
        #

    # find_visible_element/s ---------->
    def test_find_visible_element(self):
        """``find_visible_child_element`` skips a hidden match and returns the visible one."""
        # Webdriver native methods find the first (or all) entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        element = self.page_objects.static_div().find_element(*self.page_objects.static_paragraph_by)
        assert "Static hidden paragraph text." == self.driver.execute_script("return arguments[0].innerHTML", element)
        # find_visible_element methods find the second, visible entry:
        assert "Disabled button text.", find_visible_child_element(self.page_objects.static_div(),
                                                             *self.page_objects.static_paragraph_by).text

    def test__no_such_element_exception(self):
        """``find_visible_child_element`` raises when no child, or only a hidden one, matches."""
        with pytest.raises(NoSuchElementException):
            find_visible_child_element(self.page_objects.hidden_div(), *self.page_objects.not_existing_element_by)
        # Only invisible element exists:
        self.page_objects.hidden_div().find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_visible_child_element(self.page_objects.hidden_div(), *self.page_objects.hidden_paragraph_by)

    def test_find_visible_elements(self):
        """``find_visible_child_elements`` returns only the visible subset of all matches."""
        # Webdriver native method finds all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        # find_visible_elements method finds two visible entries:
        visible_elements = find_visible_child_elements(self.page_objects.static_div(), *self.page_objects.static_paragraph_by)

        assert 2 == len(visible_elements)

    def test_find_visible_elements_no_hits(self):
        """``find_visible_child_elements`` returns an empty list when nothing matches or is visible."""
        # No element exists:
        assert 0 == len(find_visible_child_elements(self.page_objects.hidden_div(),
                                              *self.page_objects.not_existing_element_by))
        # Only invisible element exists:
        assert 1 == len(self.page_objects.hidden_div().find_elements(*self.page_objects.hidden_paragraph_by))

        assert 0 == len(find_visible_child_elements(self.page_objects.hidden_div(),
                                              *self.page_objects.hidden_paragraph_by))

    # find_clickable_element/s ---------->
    def test_find_clickable_element(self):
        """``find_clickable_child_element`` returns the one match that is both visible and enabled."""
        # Webdriver native methods find all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        # find_clickable_element methods find the third, visible and enabled entry:
        assert "Visible paragraph text." == find_clickable_child_element(self.page_objects.static_div(),
                                                                   *self.page_objects.static_paragraph_by).text

    def test_find_clickable_element_no_such_element_exception(self):
        """``find_clickable_child_element`` raises when no child, or only a hidden one, matches."""
        # No element exists:
        with pytest.raises(NoSuchElementException) as context:
            find_clickable_child_element(self.page_objects.hidden_div(), *self.page_objects.not_existing_element_by)
            assert context.value == "No clickable (visible and enabled) element found!"

        # Only invisible element exists:
        self.page_objects.hidden_div().find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_clickable_child_element(self.page_objects.hidden_div(), *self.page_objects.hidden_paragraph_by)

    def test_find_clickable_elements(self):
        """``find_clickable_child_elements`` returns only the visible-and-enabled subset of all matches."""
        # Webdriver native method finds all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(
            *self.page_objects.static_paragraph_by))
        # find_visible_elements method finds exactly one visible and enabled entry:
        assert 1 == len(find_clickable_child_elements(self.page_objects.static_div(),
                                                *self.page_objects.static_paragraph_by))

    def test_find_clickable_elements_no_hits(self):
        """``find_clickable_child_elements`` returns an empty list when nothing matches or is clickable."""
        # No element exists:
        assert 0 == len(find_clickable_child_elements(self.page_objects.hidden_div(),
                                                *self.page_objects.not_existing_element_by))
        # Only invisible element exists:
        assert 1 == len(self.page_objects.hidden_div()
                        .find_elements(*self.page_objects.hidden_paragraph_by))
        assert 0 == len(find_clickable_child_elements(self.page_objects.hidden_div(),
                                                *self.page_objects.hidden_paragraph_by))

    # Input_text ---------->

    def test_input_text(self):
        """``enter_text_in_child`` clears any prior value before typing the new text."""
        # Using proxy-element
        enter_text_in_child(self.page_objects.text_field(), "My text words...")
        self.page_objects.text_submit().click()
        assert "My text words..." == self.page_objects.text_result().text
        # Additionally verifying that "enter_text" clears the old data, by using it again below...
        # Using user-searched element:
        enter_text_in_child(find_clickable_child_element(self.driver, *self.page_objects.text_field_by), value="Another words...")
        self.page_objects.text_submit().click()
        assert "Another words..." == self.page_objects.text_result().text

    def test_Input_text_infinite_stale(self):
        """``enter_text_in_child`` propagates ``StaleElementReferenceException`` for a stale element."""
        element = find_clickable_child_element(self.driver, *self.page_objects.text_field_by)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            enter_text_in_child(element, value="My text words...")

