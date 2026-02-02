from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utils import config
from utils.helpers import wait_any


class BookDetailsPage(BasePage):
    ISBN_WRAPPER = (By.ID, "ISBN-wrapper")
    TITLE_WRAPPER = (By.ID, "title-wrapper")
    TITLE_VALUE = (By.CSS_SELECTOR, "#title-wrapper #userName-value, #title-wrapper .col-md-9")
    PROFILE_WRAPPER = (By.CSS_SELECTOR, ".profile-wrapper")

    def wait_loaded(self):
        WebDriverWait(self.driver, config.DEFAULT_WAIT).until(
            lambda d: "book=" in d.current_url
        )
        try:
            wait_any(
                self.driver,
                [self.ISBN_WRAPPER, self.TITLE_WRAPPER, self.PROFILE_WRAPPER],
            )
        except TimeoutException:
            # Fallback: page may render late; ensure app root exists.
            self.wait_app_ready()

    def get_title(self):
        elements = self.driver.find_elements(*self.TITLE_VALUE)
        if elements:
            return elements[0].text.strip()
        return ""
