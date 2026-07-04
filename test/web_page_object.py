"""Page object for the local testpage.html fixture used by the test suite."""

from pylonium.ext.driver import *
from selenium.webdriver.common.by import By


class WebPageObjects:
    """Locators and element getters for testpage.html.

    Exposes each locator as a ``(By, value)`` tuple attribute (suffixed
    ``_by``) alongside a lambda that resolves it to a live ``WebElement``
    via ``self.driver``, so tests can use whichever form fits the pylonium
    helper they're calling.
    """

    def __init__(self, driver):
        self.driver = driver

        self.static_paragraph_by = (By.ID, "p_static")
        self.hidden_input_by = (By.ID, "i_hidden_static")
        self.hidden_paragraph_by = (By.ID, "p_hidden_static")
        self.dynamic_paragraph_by = (By.ID, "p_dynamic")
        self.dynamic_paragraph_xpath_before_by = (By.XPATH, "//p[@id='p_dynamic'][text()='Click on this.']")
        self.dynamic_paragraph_xpath_after_by = (By.XPATH, "//p[@id='p_dynamic']/p")
        self.dynamic_visibility_by = (By.ID, "div_hideshow")
        self.dynamic_visibilities_by = (By.NAME, "HideShow")
        self.dynamic_hide_by = (By.ID, "p_hide")
        self.dynamic_show_by = (By.ID, "p_show")
        self.dynamic_remove_parent_by = (By.ID, "div_remove_content")
        self.dynamic_remove_by = (By.ID, "p_remove")
        self.dynamic_add_parent_by = (By.ID, "div_add_content")
        self.dynamic_add_by = (By.CSS_SELECTOR, "#div_add_content span")
        self.text_field_by = (By.ID, "i_textfield")
        self.not_existing_element_by = (By.ID, "p_not_existing")
        self.all_divs_by = (By.CSS_SELECTOR, "div")
        self.alert_button_by = (By.ID, "btn_alert")
        self.alert_text_by = (By.ID, "id_alerttext")
        self.download_button_by = (By.ID, "btn_download")

        self.static_div = lambda: self.driver.find_element(By.ID, "div_static")
        self.hidden_div = lambda: self.driver.find_element(By.ID, "div_hidden")
        self.dynamic_paragraph = lambda: self.driver.find_element(*self.dynamic_paragraph_by)
        self.dynamic_paragraph_xpath_after = lambda: self.driver.find_element(*self.dynamic_paragraph_xpath_after_by)
        self.dynamic_visibility = lambda: self.driver.find_element(*self.dynamic_visibility_by)
        self.dynamic_show = lambda: self.driver.find_element(*self.dynamic_show_by)
        self.dynamic_remove_parent = lambda: self.driver.find_element(*self.dynamic_remove_parent_by)
        self.dynamic_remove = lambda: self.driver.find_element(*self.dynamic_remove_by)
        self.dynamic_add_parent = lambda: self.driver.find_element(*self.dynamic_add_parent_by)
        self.dynamic_adds = lambda: self.driver.find_elements(*self.dynamic_add_by)
        self.text_field = lambda: self.driver.find_element(By.NAME, "name_realtextfield")
        self.text_submit = lambda: self.driver.find_element(By.ID, "i_textsubmit")
        self.text_result = lambda: self.driver.find_element(By.ID, "p_textresult")
        self.download_button = lambda: self.driver.find_element(By.ID, "btn_download")
        self.alert_button = lambda: self.driver.find_element(By.ID, "btn_alert")
        self.alert_text = lambda: self.driver.find_element(By.ID, "id_alerttext")


