"""Miscellaneous driver helpers: frame switching and attribute reads."""

from typing import Optional

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pylonium.common.retry import retry


@retry()
def switch_to_new_frame(driver: WebDriver, by: By, locator: str) -> bool:
    """Locate an iframe/frame element and switch the driver's context into it.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value for the frame element.

    Returns:
        ``True`` once the switch succeeds.
    """
    frame = driver.find_element(by, locator)
    driver.switch_to.frame(frame)
    return True


@retry()
def get_attribute_value(driver: WebDriver, by: By, locator: str,
                        attribute: Optional[str] = "value") -> str:
    """Return the value of a named attribute on the matching element.

    Args:
        driver: The WebDriver instance.
        by: The Selenium locator strategy.
        locator: The locator value.
        attribute: The attribute name to read (default: ``"value"``).
    """
    return driver.find_element(by, locator).get_attribute(attribute)
