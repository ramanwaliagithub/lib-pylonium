"""JavaScript-driven interactions: clicking, scrolling and load-state checks."""

from typing import Any, Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from pylonium.common.retry import retry


@retry()
def click_web_element_with_javascript(driver: WebDriver, by: By, locator: str) -> bool:
    """Click the matching element via ``element.click()`` in JavaScript.

    Useful when a normal Selenium click is intercepted by an overlay.

    Returns:
        ``True`` once the click has been issued.
    """
    driver.execute_script("arguments[0].click()", driver.find_element(by, locator))
    return True


@retry()
def get_web_element_text_with_javascript(driver: WebDriver, by: By, locator: str) -> bool:
    """Read the matching element's ``.text`` property via JavaScript.

    Returns:
        ``True`` once the script has executed (the script's own return
        value is currently discarded by the caller).
    """
    driver.execute_script("return arguments[0].text", driver.find_element(by, locator))
    return True


@retry()
def wait_until_ajax_load(driver: WebDriver) -> Any:
    """Poll until ``document.readyState`` is complete and jQuery has no active requests."""
    return driver.execute_script("document.readyState == 'complete' && jQuery.active == 0")


def wait_for_angular_load(driver: WebDriver) -> Any:
    """Block until AngularJS reports stability and the document has finished loading.

    Returns:
        ``True`` if ``document.readyState`` is ``complete`` after Angular
        stabilizes.
    """
    js = """ var testability = window.getAllAngularTestabilities()[0]
           var callback = arguments[arguments.length - 1]
           testability.whenStable(callback)"""
    driver.execute_async_script(js)
    page_state = driver.execute_script('return document.readyState')
    return page_state == 'complete'


def scroll_to_top(driver: WebDriver) -> None:
    """Scroll the page to the very top."""
    driver.execute_script("window.scrollTo(0, 0);")


def scroll_to_bottom(driver: WebDriver) -> None:
    """Scroll the page to the very bottom."""
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")


def scroll_to_element(driver: WebDriver, by: By, locator: str,
                      to_top: Optional[bool] = True, timeout: int = 15) -> None:
    """Poll until the matching element exists, then scroll it into view.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        to_top: Passed through to ``Element.scrollIntoView`` (``True``
            aligns the element to the top of the viewport).
        timeout: Maximum time to wait, in seconds.
    """
    @retry(timeout=timeout)
    def _scroll_to_element() -> bool:
        element = driver.find_element(by, locator)
        driver.execute_script("arguments[0].scrollIntoView(arguments[1]);", element, to_top)
        return True

    _scroll_to_element()


@retry()
def open_tab(driver: WebDriver, url: str) -> bool:
    """Open a new browser tab via ``window.open``.

    Args:
        driver: The WebDriver instance.
        url: The URL to open in the new tab.

    Returns:
        ``True`` once the script has executed.
    """
    driver.execute_script("window.open(" + url + ");")
    return True
