from selenium.common.exceptions import NoAlertPresentException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.books_page import BooksPage
from pages.login_page import LoginPage
from utils import config
from utils.logger import log_step


def test_xss_in_search_box(driver):
    log_step("Test XSS in search box: nu trebuie sa apara alert")
    books = BooksPage(driver)
    books.open()
    payload = "<script>alert(1)</script>"
    books.search(payload)

    try:
        WebDriverWait(driver, 2).until(EC.alert_is_present())
        raise AssertionError("XSS alert appeared")
    except TimeoutException:
        pass
    except NoAlertPresentException:
        pass

    value = driver.find_element(*BooksPage.SEARCH).get_attribute("value")
    assert value == payload


def test_sql_injection_login(driver):
    log_step("Test SQL injection in login: login nu trebuie sa reusesca")
    login = LoginPage(driver)
    login.open()
    login.login("' OR '1'='1", "anything")

    WebDriverWait(driver, config.DEFAULT_WAIT).until(EC.url_contains("/login"))
    assert "/login" in driver.current_url

    message = login.error_text()
    if message:
        assert "invalid" in message.lower()
    else:
        assert "/login" in driver.current_url
