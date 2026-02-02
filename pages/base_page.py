from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils import config


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.DEFAULT_WAIT)

    def wait_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_present(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def wait_clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator):
        element = self.wait_clickable(locator)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )
        element.click()

    def type(self, locator, value, clear_first=True):
        element = self.wait_visible(locator)
        if clear_first:
            element.clear()
        element.send_keys(value)
        return element

    def get_text(self, locator):
        return self.wait_visible(locator).text.strip()

    def is_visible(self, locator):
        elements = self.driver.find_elements(*locator)
        return bool(elements and elements[0].is_displayed())

    def wait_app_ready(self):
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        self.wait.until(lambda d: d.execute_script("return !!document.querySelector('#app')"))
