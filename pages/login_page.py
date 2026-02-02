from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils import config


class LoginPage(BasePage):
    HEADER = (By.CSS_SELECTOR, ".login-wrapper h1")
    USER = (By.ID, "userName")
    PASSWORD = (By.ID, "password")
    LOGIN_BTN = (By.ID, "login")
    ERROR = (By.CSS_SELECTOR, "#name")
    OUTPUT = (By.ID, "output")

    def open(self):
        self.driver.get(config.LOGIN_URL)
        self.wait_app_ready()
        self.wait_present(self.USER)

    def is_loaded(self):
        if self.is_visible(self.HEADER):
            return self.get_text(self.HEADER).lower() == "login"
        return self.is_visible(self.USER)

    def login(self, username, password):
        self.type(self.USER, username)
        self.type(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)

    def error_text(self):
        if self.is_visible(self.ERROR):
            return self.get_text(self.ERROR)
        if self.is_visible(self.OUTPUT):
            return self.get_text(self.OUTPUT)
        return ""

    def user_field_visible(self):
        return self.is_visible(self.USER)
