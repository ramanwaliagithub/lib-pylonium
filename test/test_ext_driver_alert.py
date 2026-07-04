"""Tests for the alert-handling helpers in ``pylonium.ext.driver.alert``."""

import logging

import pytest


from pylonium.common.logger import setup_logging
from pylonium.ext.driver import alert_should_be_present, input_text_into_alert, wait_until_text_node_equals

from test.web_page_object import WebPageObjects


@pytest.mark.usefixtures("one_time_setup_and_teardown")
class TestExtDriver:
    """Verifies alert presence checks and prompt text entry against testpage.html."""

    setup_logging()
    logger = logging.getLogger(__name__)

    @pytest.fixture(autouse=True)
    def test_setup(self, one_time_setup_and_teardown):
        """Build page objects for the shared browser before each test."""
        self.page_objects = WebPageObjects(self.driver)

    def test_alert_should_be_present(self):
        """Triggering the alert button shows an alert with the expected message."""
        self.logger.info("test alert should be present")
        self.page_objects.alert_button().click()
        alert_should_be_present(self.driver, "Please enter your name")

    def test_alert_should_not_be_present(self):
        """Asserting on an alert that never appears raises within the retry timeout."""
        self.logger.info("test alert should be present")
        with pytest.raises(ValueError):
            alert_should_be_present(self.driver)

    def test_input_text_into_alert(self):
        """Typing into a prompt alert and accepting it feeds the value back into the page."""
        self.logger.info("test input text into alert")
        self.page_objects.alert_button().click()
        input_text_into_alert(self.driver, "Arvind Bhakar")
        wait_until_text_node_equals(self.driver, *self.page_objects.alert_text_by,
                                    "Hello Arvind Bhakar! How are you today?")







