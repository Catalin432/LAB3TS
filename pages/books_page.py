from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage
from utils import config


class BooksPage(BasePage):
    SEARCH = (By.ID, "searchBox")
    TABLE = (By.CSS_SELECTOR, ".ReactTable")
    BOOK_LINKS = (By.CSS_SELECTOR, ".rt-tbody .rt-tr-group a")
    NO_DATA = (By.CSS_SELECTOR, ".rt-noData")
    LEFT_PANEL = (By.CSS_SELECTOR, ".left-pannel")
    LOGO = (By.CSS_SELECTOR, "header img")
    LOGIN_BTN = (By.ID, "login")

    def open(self):
        self.driver.get(config.BASE_URL)
        self.wait_app_ready()
        self.wait_present(self.SEARCH)

    def table_visible(self):
        return self.is_visible(self.TABLE)

    def logo_visible(self):
        return self.is_visible(self.LOGO)

    def left_panel_visible(self):
        return self.is_visible(self.LEFT_PANEL)

    def search(self, query):
        self.type(self.SEARCH, query)

    def wait_results(self):
        def _ready(_driver):
            links = _driver.find_elements(*self.BOOK_LINKS)
            if any(link.text.strip() for link in links):
                return True
            no_data = _driver.find_elements(*self.NO_DATA)
            if no_data and no_data[0].is_displayed():
                return True
            return False

        self.wait.until(_ready)

    def get_book_links(self):
        links = self.driver.find_elements(*self.BOOK_LINKS)
        return [el for el in links if el.text.strip()]

    def results_count(self):
        self.wait_results()
        return len(self.get_book_links())

    def click_first_book(self):
        links = self.get_book_links()
        if not links:
            return "", ""
        link = links[0]
        title = link.text.strip()
        href = link.get_attribute("href")
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", link
        )
        link.click()
        return title, href

    def open_first_book_details(self):
        title, href = self.click_first_book()
        if not href:
            return title, href
        try:
            self.wait.until(lambda d: "book=" in d.current_url)
        except TimeoutException:
            self.driver.get(href)
            self.wait.until(lambda d: "book=" in d.current_url)
        return title, href

    def go_to_login(self):
        self.click(self.LOGIN_BTN)
