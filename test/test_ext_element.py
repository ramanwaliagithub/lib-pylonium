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
    setup_logging()
    logger = logging.getLogger(__name__)
    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        self.page_objects = WebPageObjects(self.driver)

    # IsStale ---------->

    def test_is_stale_normal_webelement(self):
        element = self.driver.find_element(*self.page_objects.dynamic_paragraph_by)
        assert not is_child_stale(element)
        self.browser.refresh()  # refresh page to make all earlier searched elements stale
        assert is_child_stale(element)

    # has_childPresentInDOM ---------->

    def test_has_child_present_in_dom(self):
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
        element = self.driver.find_element(*self.page_objects.dynamic_remove_parent_by)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            assert has_child_visible(element, By.CSS_SELECTOR, "p[id='p_remove']")

    # has_child_clickable ---------->
    def test_has_child_clickable(self):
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
        # Webdriver native methods find the first (or all) entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        element = self.page_objects.static_div().find_element(*self.page_objects.static_paragraph_by)
        assert "Static hidden paragraph text." == self.driver.execute_script("return arguments[0].innerHTML", element)
        # find_visible_element methods find the second, visible entry:
        assert "Disabled button text.", find_visible_child_element(self.page_objects.static_div(),
                                                             *self.page_objects.static_paragraph_by).text

    def test__no_such_element_exception(self):
        with pytest.raises(NoSuchElementException):
            find_visible_child_element(self.page_objects.hidden_div(), *self.page_objects.not_existing_element_by)
        # Only invisible element exists:
        self.page_objects.hidden_div().find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_visible_child_element(self.page_objects.hidden_div(), *self.page_objects.hidden_paragraph_by)

    def test_find_visible_elements(self):
        # Webdriver native method finds all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        # find_visible_elements method finds two visible entries:
        visible_elements = find_visible_child_elements(self.page_objects.static_div(), *self.page_objects.static_paragraph_by)

        assert 2 == len(visible_elements)

    def test_find_visible_elements_no_hits(self):
        # No element exists:
        assert 0 == len(find_visible_child_elements(self.page_objects.hidden_div(),
                                              *self.page_objects.not_existing_element_by))
        # Only invisible element exists:
        assert 1 == len(self.page_objects.hidden_div().find_elements(*self.page_objects.hidden_paragraph_by))

        assert 0 == len(find_visible_child_elements(self.page_objects.hidden_div(),
                                              *self.page_objects.hidden_paragraph_by))

    # find_clickable_element/s ---------->
    def test_find_clickable_element(self):
        # Webdriver native methods find all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(*self.page_objects.static_paragraph_by))
        # find_clickable_element methods find the third, visible and enabled entry:
        assert "Visible paragraph text." == find_clickable_child_element(self.page_objects.static_div(),
                                                                   *self.page_objects.static_paragraph_by).text

    def test_find_clickable_element_no_such_element_exception(self):
        # No element exists:
        with pytest.raises(NoSuchElementException) as context:
            find_clickable_child_element(self.page_objects.hidden_div(), *self.page_objects.not_existing_element_by)
            assert context.value == "No clickable (visible and enabled) element found!"

        # Only invisible element exists:
        self.page_objects.hidden_div().find_element(*self.page_objects.hidden_paragraph_by)  # Sanity check - no errors!
        with pytest.raises(NoSuchElementException):
            find_clickable_child_element(self.page_objects.hidden_div(), *self.page_objects.hidden_paragraph_by)

    def test_find_clickable_elements(self):
        # Webdriver native method finds all the entries:
        assert 3 == len(self.page_objects.static_div().find_elements(
            *self.page_objects.static_paragraph_by))
        # find_visible_elements method finds exactly one visible and enabled entry:
        assert 1 == len(find_clickable_child_elements(self.page_objects.static_div(),
                                                *self.page_objects.static_paragraph_by))

    def test_find_clickable_elements_no_hits(self):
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
        element = find_clickable_child_element(self.driver, *self.page_objects.text_field_by)
        self.browser.refresh()  # refresh page to make the 'element' stale
        with pytest.raises(StaleElementReferenceException):
            enter_text_in_child(element, value="My text words...")

