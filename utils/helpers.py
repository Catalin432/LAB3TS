from selenium.webdriver.support.ui import WebDriverWait

from utils import config


def wait_any(driver, locators, timeout=None):
    wait_time = timeout or config.DEFAULT_WAIT

    def _any_present(_driver):
        for locator in locators:
            elements = _driver.find_elements(*locator)
            if elements:
                return elements[0]
        return False

    return WebDriverWait(driver, wait_time).until(_any_present)
