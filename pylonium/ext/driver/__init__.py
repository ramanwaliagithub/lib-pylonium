"""Page-level element lookup and interaction helpers.

Operates against a full ``WebDriver`` page (as opposed to
:mod:`pylonium.ext.element`, which scopes to a parent element's
descendants). Also re-exports the mouse/keyboard actions
(:mod:`.action`), alert handling (:mod:`.alert`), JavaScript utilities
(:mod:`.js`) and misc helpers (:mod:`.misc`) so callers can simply
``from pylonium.ext.driver import ...``.
"""

from typing import List, Union, Any

from selenium.common import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from pylonium.common.retry import retry

from .action import *
from .alert import *
from .js import *
from .misc import *


def wait_and_click(
    driver: WebDriver, by: By, locator: str, timeout: int = 30
) -> None:
    """Poll until an element is present and click it.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy (e.g. ``By.ID``).
        locator: The locator value.
        timeout: Maximum time to wait, in seconds.
    """
    @retry(timeout=timeout)
    def _click_web_element() -> bool:
        driver.find_element(by, locator).click()
        return True

    _click_web_element()


def wait_and_enter_text(
    driver: WebDriver, by: str = By.ID, locator: str = "", value: str = "", timeout: int = 30
) -> None:
    """Poll until an element is present, then clear it and type text.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        value: The text to enter.
        timeout: Maximum time to wait, in seconds.
    """
    @retry(timeout=timeout)
    def _enter_text() -> bool:
        element = driver.find_element(by, locator)
        element.clear()
        element.send_keys(value)
        return True

    _enter_text()


def find_clickable_elements(driver: WebDriver,
                            by: By, locator: str) -> List[WebElement]:
    """Return all clickable (visible and enabled) elements matching the locator.

    Raises:
        NoSuchElementException: If no clickable matching element exists.
    """
    elements = list(filter(lambda x: (x.is_displayed() and x.is_enabled()),
                           driver.find_elements(by, locator)))
    if elements is None:
        raise NoSuchElementException("No clickable (visible and enabled) element found!")
    return elements


def find_clickable_element(driver: WebDriver, by: By, locator: str) -> WebElement:
    """Return the first clickable (visible and enabled) element matching the locator.

    Raises:
        NoSuchElementException: If no clickable matching element exists.
    """
    elements = driver.find_elements(by, locator)
    element = next((e for e in elements if e.is_displayed() and e.is_enabled()), None)
    if element is None:
        raise NoSuchElementException("No clickable (visible and enabled) element found!")
    return element


def find_visible_element(driver: WebDriver, by: By, locator: str) -> WebElement:
    """Return the first visible element matching the locator.

    Raises:
        NoSuchElementException: If no visible matching element exists.
    """
    elements = driver.find_elements(by, locator)
    visible_element = next((e for e in elements if e.is_displayed()), None)
    if visible_element is None:
        raise NoSuchElementException("No visible child-element found!")
    return visible_element


def find_visible_elements(driver: WebDriver, by: By, locator: str) -> List[WebElement]:
    """Return all visible elements matching the locator."""
    elements = driver.find_elements(by, locator)
    return list(filter(lambda x: x.is_displayed(), elements))


@retry()
def find_shadow_root_element(driver: WebDriver,
                             shadow_root_selectors: str) -> Any:
    """Traverse nested shadow roots and return the first non-style element found.

    Args:
        driver: The WebDriver instance.
        shadow_root_selectors: An ordered iterable of CSS selectors, one
            per shadow-root boundary to cross.

    Returns:
        The located element, or ``None`` if a shadow root along the path
        is missing.
    """
    root = None
    for selector in shadow_root_selectors:
        script = '''var element = (arguments[0] || document).querySelector(arguments[1])
                    var shadowRoot = element.shadowRoot
                    return shadowRoot.querySelector(':not(style)')'''
        root = driver.execute_script(script, root, selector)
        if root is None:
            return None
    return root


@retry()
def select_shadow_root_element(driver: WebDriver, selector: str) -> Any:
    """Return the shadow root of the element matching the given CSS selector.

    Args:
        driver: The WebDriver instance.
        selector: A CSS selector for the shadow host element.
    """
    running_script = 'return document.querySelector("%s").shadowRoot' % selector
    element = driver.execute_script(running_script)
    return element


def is_element_visible(driver: WebDriver, by: By, locator: str) -> Union[WebElement, bool]:
    """Return the first visible matching element, or ``False`` if none exists.

    Transparently retries on ``StaleElementReferenceException``.
    """
    try:
        return find_visible_element(driver, by, locator)
    except StaleElementReferenceException:
        return is_element_visible(driver, by, locator)
    except Exception:
        return False


def is_element_enabled(driver: WebDriver, by: By, locator: str) -> bool:
    """Return ``True`` if the matching element is enabled.

    Transparently retries on ``StaleElementReferenceException``.
    """
    try:
        return driver.find_element(by, locator).is_enabled()
    except StaleElementReferenceException:
        return is_element_enabled(driver, by, locator)
    except Exception:
        return False


def is_element_present_in_dom(driver: WebDriver, by: By, locator: str) -> bool:
    """Return ``True`` if at least one element matches the locator, regardless of visibility."""
    return len(driver.find_elements(by, locator)) > 0


def is_element_clickable(driver: WebDriver, by: By, locator: str) -> bool:
    """Return ``True`` if a clickable (visible and enabled) element matches the locator.

    Transparently retries on ``StaleElementReferenceException``.
    """
    try:
        find_clickable_element(driver, by, locator)
        return True

    except NoSuchElementException:
        return False

    except StaleElementReferenceException:
        return is_element_clickable(driver, by, locator)


def wait_until_element_present_in_dom(driver: WebDriver, by: By,
                                      locator: str, timeout: int = 30) -> Any:
    """Poll until an element matching the locator exists in the DOM.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        timeout: Maximum time to wait, in seconds.

    Returns:
        The located element.
    """
    @retry(timeout=timeout)
    def _wait_for_element() -> Any:
        return driver.find_element(by, locator)

    return _wait_for_element()


@retry()
def wait_until_element_is_not_present_in_dom(driver: WebDriver, by: By, locator: str) -> bool:
    """Poll until no element matches the locator in the DOM."""
    return not is_element_present_in_dom(driver, by, locator)


def wait_until_element_is_visible(driver: WebDriver, by: By, locator: str,
                                  timeout: int = 60) -> Any:
    """Poll until an element matching the locator becomes visible.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        timeout: Maximum time to wait, in seconds.

    Returns:
        The visible element.
    """
    @retry(timeout=timeout)
    def _wait_for_element() -> Any:
        return find_visible_element(driver, by, locator)

    return _wait_for_element()


def wait_until_element_is_not_visible(driver: WebDriver, by: By, locator: str,
                                      timeout: int = 60) -> Any:
    """Poll until the matching element is hidden, removed or stale.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        timeout: Maximum time to wait, in seconds.

    Returns:
        ``True`` once the element is no longer visible.
    """
    @retry(timeout=timeout)
    def _wait_no_element() -> bool:
        try:
            element = driver.find_element(by, locator)
            return not element.is_displayed()
        except (NoSuchElementException, StaleElementReferenceException):
            return True

    return _wait_no_element()


def wait_until_element_is_clickable(driver: WebDriver, by: By, locator: str,
                                    timeout: int = 60) -> Any:
    """Poll until an element matching the locator becomes clickable.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        timeout: Maximum time to wait, in seconds.

    Returns:
        The clickable element.
    """
    @retry(timeout=timeout)
    def _wait_for_clickable_element() -> WebElement:
        return find_clickable_element(driver, by, locator)

    return _wait_for_clickable_element()


def wait_until_element_at_index_exists(driver: WebDriver, by: By, locator: str,
                                       index: int, timeout: int = 30) -> Any:
    """Poll until at least ``index + 1`` elements match the locator.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        index: The zero-based index the match list must reach.
        timeout: Maximum time to wait, in seconds.

    Returns:
        The element at ``index``.
    """
    @retry(timeout=timeout)
    def _wait_for_element() -> Any:
        elements = driver.find_elements(by, locator)
        if len(elements) > index:
            return elements[index]

        return None

    return _wait_for_element()


def wait_until_text_node_equals(driver: WebDriver, by: By, locator: str,
                                expected: str, timeout: int = 60) -> None:
    """Poll until the visible matching element's text equals ``expected``.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        expected: The text value to wait for.
        timeout: Maximum time to wait, in seconds.

    Raises:
        ValueError: If the timeout elapses without a match (raised by the
            retry decorator from the last comparison failure).
    """
    @retry(timeout=timeout)
    def _wait_for_equal_nodes() -> bool:
        print("wait until note equals")
        element_text_value = find_visible_element(driver, by, locator).text
        if element_text_value == expected:
            return True

        raise ValueError("The actual UI value (" + element_text_value +
                         ") and the expected value (" + expected + ") do no match!")

    _wait_for_equal_nodes()
