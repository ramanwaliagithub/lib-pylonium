"""Helpers for waiting on and responding to native browser alerts/prompts."""

from typing import Union

from selenium.common import NoAlertPresentException
from selenium.webdriver.common.alert import Alert
from selenium.webdriver.remote.webdriver import WebDriver

from pylonium.common.retry import retry

ACCEPT = "ACCEPT"
DISMISS = "DISMISS"
LEAVE = "LEAVE"


def input_text_into_alert(
    driver: WebDriver, text: str, action: str = ACCEPT
) -> None:
    """Wait for a prompt alert, type text into it, then accept/dismiss/leave it.

    Args:
        driver: The WebDriver instance.
        text: The text to type into the alert.
        action: One of ``ACCEPT``, ``DISMISS`` or ``LEAVE``.
    """
    alert = wait_for_alert(driver)
    alert.send_keys(text)
    _handle_alert(alert, action)


def alert_should_be_present(
    driver: WebDriver, text: str = "", action: str = ACCEPT
) -> None:
    """Assert that an alert is present, optionally checking its message.

    Args:
        driver: The WebDriver instance.
        text: If non-empty, the expected alert message.
        action: One of ``ACCEPT``, ``DISMISS`` or ``LEAVE``.

    Raises:
        AssertionError: If ``text`` is given and does not match the alert message.
    """
    message = handle_alert(driver, action)
    if text and text != message:
        raise AssertionError(
            f"Alert message should have been '{text}' but it " f"was '{message}'."
        )


def handle_alert(
    driver: WebDriver, action: str = ACCEPT
) -> str:
    """Wait for an alert and accept/dismiss/leave it.

    Args:
        driver: The WebDriver instance.
        action: One of ``ACCEPT``, ``DISMISS`` or ``LEAVE``.

    Returns:
        The alert's message text.
    """
    alert = wait_for_alert(driver)
    return _handle_alert(alert, action)


def _handle_alert(
    alert: Alert, action: str
) -> str:
    """Apply ``action`` to an already-located alert and return its text.

    Raises:
        ValueError: If ``action`` is not one of ``ACCEPT``, ``DISMISS`` or ``LEAVE``.
    """
    action = action.upper()
    text = " ".join(alert.text.splitlines())
    if action == ACCEPT:
        alert.accept()
    elif action == DISMISS:
        alert.dismiss()
    elif action != LEAVE:
        raise ValueError(f"Invalid alert action '{action}'.")
    return text


@retry()
def wait_for_alert(driver: WebDriver) -> Union[Alert, bool]:
    """Poll until a native alert is present and return it.

    Returns:
        The ``Alert`` instance once present, or ``False`` if none appears.
    """
    try:
        return driver.switch_to.alert
    except NoAlertPresentException:
        return False
