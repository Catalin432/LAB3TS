import os
import time
import unittest

import requests
from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://demoqa.com/books"
LOGIN_URL = "https://demoqa.com/login"
API_URL = "https://demoqa.com/BookStore/v1/Books"
DEFAULT_WAIT = int(os.getenv("WAIT", "20"))
ARTIFACTS_DIR = os.path.join(os.getcwd(), "artifacts")


def env_flag(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in ("0", "false", "no")


def create_driver():
    options = webdriver.ChromeOptions()
    if env_flag("HEADLESS", default=False):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--log-level=3")
    options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    options.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)
    return driver


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, DEFAULT_WAIT)

    def wait_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_present(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def wait_clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def wait_app_ready(self):
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        self.wait.until(lambda d: d.execute_script("return !!document.querySelector('#app')"))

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


class BooksPage(BasePage):
    PAGE_MARKER = (By.ID, "searchBox")
    SEARCH = (By.ID, "searchBox")
    LOGIN_BTN = (By.ID, "login")
    ROWS = (By.CSS_SELECTOR, ".rt-tbody .rt-tr-group")
    BOOK_LINKS = (By.CSS_SELECTOR, ".rt-tbody .rt-tr-group a")
    LEFT_PANEL = (By.CSS_SELECTOR, ".left-pannel")
    LOGO = (By.CSS_SELECTOR, "header img")

    def open(self):
        self.driver.get(BASE_URL)
        self.wait_app_ready()
        self.wait_present(self.PAGE_MARKER)

    def header_text(self):
        return self.driver.title.strip()

    def left_panel_visible(self):
        return self.wait_visible(self.LEFT_PANEL).is_displayed()

    def logo_visible(self):
        return self.wait_visible(self.LOGO).is_displayed()

    def book_rows_count(self):
        self.wait.until(EC.presence_of_all_elements_located(self.ROWS))
        return len(self.driver.find_elements(*self.ROWS))

    def search(self, query):
        self.type(self.SEARCH, query)

    def get_book_titles(self):
        self.wait.until(EC.presence_of_all_elements_located(self.BOOK_LINKS))
        return [el.text.strip() for el in self.driver.find_elements(*self.BOOK_LINKS)]

    def click_first_book(self):
        self.wait.until(EC.presence_of_all_elements_located(self.BOOK_LINKS))
        link = self.driver.find_elements(*self.BOOK_LINKS)[0]
        href = link.get_attribute("href")
        title = link.text.strip()
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", link
        )
        link.click()
        return title, href

    def go_to_login(self):
        self.click(self.LOGIN_BTN)


class BookDetailsPage(BasePage):
    DETAILS_WRAPPER = (By.CSS_SELECTOR, ".profile-wrapper")
    ISBN_ROW = (By.ID, "ISBN-wrapper")

    def wait_loaded(self):
        self.wait_visible(self.DETAILS_WRAPPER)
        self.wait_visible(self.ISBN_ROW)


class LoginPage(BasePage):
    HEADER = (By.CSS_SELECTOR, ".login-wrapper h1")
    USER = (By.ID, "userName")
    PASSWORD = (By.ID, "password")
    LOGIN_BTN = (By.ID, "login")
    ERROR = (By.CSS_SELECTOR, "#name")
    BOOK_STORE_MENU = (By.XPATH, "//span[text()='Book Store']")

    def open(self):
        self.driver.get(LOGIN_URL)
        self.wait_app_ready()
        self.wait_present(self.USER)

    def is_loaded(self):
        try:
            return self.wait_visible(self.HEADER).text.strip().lower() == "login"
        except TimeoutException:
            return self.wait_visible(self.USER).is_displayed()

    def login(self, username, password):
        self.type(self.USER, username)
        self.type(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)

    def error_text(self):
        elements = self.driver.find_elements(*self.ERROR)
        if elements:
            return elements[0].text.strip()
        output = self.driver.find_elements(By.ID, "output")
        if output:
            return output[0].text.strip()
        return ""

    def go_to_book_store(self):
        self.click(self.BOOK_STORE_MENU)


class TestFunctional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = create_driver()
        os.makedirs(ARTIFACTS_DIR, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def setUp(self):
        self.books = BooksPage(self.driver)
        self.login = LoginPage(self.driver)
        self.details = BookDetailsPage(self.driver)

    def tearDown(self):
        outcome = getattr(self, "_outcome", None)
        errors = []
        if outcome and getattr(outcome, "errors", None):
            errors = [err for _, err in outcome.errors if err]
        if errors:
            name = self.id().split(".")[-1]
            ts = int(time.time())
            png_path = os.path.join(ARTIFACTS_DIR, f"{name}_{ts}.png")
            html_path = os.path.join(ARTIFACTS_DIR, f"{name}_{ts}.html")
            try:
                self.driver.save_screenshot(png_path)
            except Exception:
                pass
            try:
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
            except Exception:
                pass
            try:
                print(f"[DEBUG] url={self.driver.current_url} title={self.driver.title}")
                print(f"[DEBUG] saved {png_path} {html_path}")
            except Exception:
                pass

    def test_01_books_page_loads(self):
        self.books.open()
        self.assertIn("/books", self.driver.current_url)
        self.assertTrue(self.driver.find_element(*BooksPage.SEARCH).is_displayed())

    def test_02_logo_and_menu_displayed(self):
        self.books.open()
        self.assertTrue(self.books.logo_visible())
        self.assertTrue(self.books.left_panel_visible())

    def test_03_book_list_visible(self):
        self.books.open()
        self.assertGreater(self.books.book_rows_count(), 0)

    def test_04_search_by_title(self):
        self.books.open()
        search_title = "Git Pocket Guide"
        self.books.search(search_title)
        self.books.wait.until(
            lambda d: any(
                search_title in title for title in self.books.get_book_titles()
            )
        )
        self.assertTrue(
            any(search_title in title for title in self.books.get_book_titles())
        )

    def test_05_select_book_opens_details(self):
        self.books.open()
        _, href = self.books.click_first_book()
        self.details.wait_loaded()
        self.assertIn("book=", self.driver.current_url)
        if href and "book=" in href:
            isbn = href.split("book=")[-1]
            self.assertIn(isbn, self.driver.current_url)

    def test_06_login_button_present_and_navigates(self):
        self.books.open()
        self.books.go_to_login()
        WebDriverWait(self.driver, DEFAULT_WAIT).until(EC.url_contains("/login"))
        self.assertIn("/login", self.driver.current_url)
        self.assertTrue(self.login.is_loaded())

    def test_07_navigation_back_to_books(self):
        self.books.open()
        self.books.go_to_login()
        WebDriverWait(self.driver, DEFAULT_WAIT).until(EC.url_contains("/login"))
        self.login.go_to_book_store()
        WebDriverWait(self.driver, DEFAULT_WAIT).until(EC.url_contains("/books"))
        self.assertIn("/books", self.driver.current_url)
        self.assertTrue(self.driver.find_element(*BooksPage.SEARCH).is_displayed())


class TestApi(unittest.TestCase):
    def test_08_api_status_ok(self):
        response = requests.get(API_URL, timeout=10)
        self.assertEqual(response.status_code, 200)

    def test_09_api_books_not_empty(self):
        response = requests.get(API_URL, timeout=10)
        data = response.json()
        self.assertIn("books", data)
        self.assertGreater(len(data["books"]), 0)

    def test_10_api_json_structure(self):
        response = requests.get(API_URL, timeout=10)
        data = response.json()
        book = data["books"][0]
        required_fields = [
            "isbn",
            "title",
            "subTitle",
            "author",
            "publisher",
            "pages",
            "description",
            "website",
        ]
        for field in required_fields:
            self.assertIn(field, book)


class TestSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = create_driver()
        os.makedirs(ARTIFACTS_DIR, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def setUp(self):
        self.books = BooksPage(self.driver)
        self.login = LoginPage(self.driver)

    def tearDown(self):
        outcome = getattr(self, "_outcome", None)
        errors = []
        if outcome and getattr(outcome, "errors", None):
            errors = [err for _, err in outcome.errors if err]
        if errors:
            name = self.id().split(".")[-1]
            ts = int(time.time())
            png_path = os.path.join(ARTIFACTS_DIR, f"{name}_{ts}.png")
            html_path = os.path.join(ARTIFACTS_DIR, f"{name}_{ts}.html")
            try:
                self.driver.save_screenshot(png_path)
            except Exception:
                pass
            try:
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(self.driver.page_source)
            except Exception:
                pass
            try:
                print(f"[DEBUG] url={self.driver.current_url} title={self.driver.title}")
                print(f"[DEBUG] saved {png_path} {html_path}")
            except Exception:
                pass
    def test_11_xss_in_search(self):
        self.books.open()
        payload = "<script>alert(1)</script>"
        self.books.search(payload)
        try:
            WebDriverWait(self.driver, 2).until(EC.alert_is_present())
            self.fail("XSS alert appeared")
        except TimeoutException:
            pass
        except NoAlertPresentException:
            pass
        value = self.driver.find_element(*BooksPage.SEARCH).get_attribute("value")
        self.assertEqual(value, payload)

    def test_12_sql_injection_in_login(self):
        self.login.open()
        payload = "' OR '1'='1"
        self.login.login(payload, payload)
        WebDriverWait(self.driver, DEFAULT_WAIT).until(EC.url_contains("/login"))
        error_text = self.login.error_text()
        self.assertIn("/login", self.driver.current_url)
        if error_text:
            self.assertIn("Invalid", error_text)
        else:
            self.assertTrue(self.driver.find_element(*LoginPage.USER).is_displayed())


if __name__ == "__main__":
    unittest.main(verbosity=2)
