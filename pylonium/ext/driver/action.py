"""Mouse and keyboard actions built on Selenium's ``ActionChains``."""

from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from pylonium.common.retry import retry


def press_tab_key(driver: WebDriver) -> None:
    """Send a TAB keypress to the currently focused element."""
    actions = ActionChains(driver)
    actions.send_keys(Keys.TAB)
    actions.perform()


@retry()
def mouse_click(driver: WebDriver, by: By, locator: str) -> WebElement:
    """Move the mouse to the matching element and click it.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.

    Returns:
        The clicked element.
    """
    action = ActionChains(driver)
    element = driver.find_element(by, locator)
    action.move_to_element(element).click().perform()
    return element


@retry()
def perform_double_click(driver: WebDriver, by: By, locator: str) -> WebElement:
    """Double-click the matching element.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.

    Returns:
        The double-clicked element.
    """
    action = ActionChains(driver)
    element = driver.find_element(by, locator)
    action.double_click(element).perform()
    return element
