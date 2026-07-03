"""Helpers for finding and interacting with child elements of a parent WebElement.

Mirrors :mod:`pylonium.ext.driver`, but scoped to descendants of a given
``WebElement`` rather than the whole page.
"""

from typing import List, Union, Any

from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement

from pylonium.common.retry import retry

_locator = Union[WebElement, str]


@retry()
def enter_text_in_child(element: WebElement, value: str = "") -> bool:
    """Clear an element and type text into it, retrying on failure.

    Args:
        element: The element to clear and type into.
        value: The text to enter.

    Returns:
        ``True`` once the text has been entered.
    """
    element.clear()
    element.send_keys(value)
    return True


def is_child_stale(element: WebElement) -> bool:
    """Return ``True`` if the element is stale or no longer displayed."""
    try:
        return not element.is_displayed()
    except StaleElementReferenceException:
        return True


def has_child_visible(element: WebElement, by: By, locator: str) -> bool:
    """Return ``True`` if at least one visible descendant matches the locator."""
    return len(find_visible_child_elements(element, by, locator)) > 0


def has_child_present_in_dom(element: WebElement, by: By, locator: str) -> bool:
    """Return ``True`` if at least one descendant matches the locator, regardless of visibility."""
    return len(element.find_elements(by, locator)) > 0


def has_child_clickable(element: WebElement, by: By, locator: str) -> bool:
    """Return ``True`` if at least one clickable (visible and enabled) descendant matches."""
    return len(find_clickable_child_elements(element, by, locator)) > 0


def find_visible_child_element(element: WebElement, by: By, locator: str) -> WebElement:
    """Return the first visible descendant matching the locator.

    Raises:
        NoSuchElementException: If no visible matching descendant exists.
    """
    elements = element.find_elements(by, locator)
    child_element = next((e for e in elements if e.is_displayed()), None)
    if child_element is None:
        raise NoSuchElementException("No visible child-element found!")
    return child_element


def find_visible_child_elements(element: WebElement, by: By, locator: str) -> List[WebElement]:
    """Return all visible descendants matching the locator."""
    elements = element.find_elements(by, locator)
    return list(filter(lambda x: x.is_displayed(), elements))


def find_clickable_child_element(element: WebElement, by: By, locator: str) -> WebElement:
    """Return the first clickable (visible and enabled) descendant matching the locator.

    Raises:
        NoSuchElementException: If no clickable matching descendant exists.
    """
    elements = element.find_elements(by, locator)
    web_element = next((e for e in elements if e.is_displayed() and e.is_enabled()), None)
    if web_element is None:
        raise NoSuchElementException("No clickable (visible and enabled) element found!")
    return web_element


def find_clickable_child_elements(element: WebElement,
                                  by: By, locator: str) -> List[WebElement]:
    """Return all clickable (visible and enabled) descendants matching the locator.

    Raises:
        NoSuchElementException: If no clickable matching descendant exists.
    """
    elements = list(filter(lambda x: (x.is_displayed() and x.is_enabled()),
                           element.find_elements(by, locator)))
    if elements is None:
        raise NoSuchElementException("No clickable (visible and enabled) element found!")
    return elements


def wait_until_child_element_is_stale(element: WebElement, timeout: int = 60) -> Any:
    """Poll until the given element becomes stale/hidden, or time out.

    Args:
        element: The element expected to go stale.
        timeout: Maximum time to wait, in seconds.

    Returns:
        The element once it is confirmed stale.
    """
    @retry(timeout=timeout)
    def _wait_for_stale_element() -> Union[WebElement, bool]:
        if is_child_stale(element):
            return element
        return False

    return _wait_for_stale_element()
