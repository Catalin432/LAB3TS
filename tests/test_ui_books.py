import random
import string

import requests

from pages.book_details_page import BookDetailsPage
from pages.books_page import BooksPage
from pages.login_page import LoginPage
from utils import config
from utils.logger import log_step


def _random_text(length=12):
    return "".join(random.choice(string.ascii_letters) for _ in range(length))


def test_books_page_loads(driver):
    log_step("Deschid pagina /books si verific tabelul de carti")
    books = BooksPage(driver)
    books.open()
    assert "/books" in driver.current_url
    assert books.table_visible() is True


def test_logo_and_header_visible(driver):
    log_step("Verific logo si meniul stang sunt vizibile")
    books = BooksPage(driver)
    books.open()
    assert books.logo_visible() is True
    assert books.left_panel_visible() is True


def test_search_returns_results(driver):
    log_step("Caut un termen existent si verific ca apare cel putin un rezultat")
    books = BooksPage(driver)
    books.open()
    books.search("Git")
    assert books.results_count() >= 1


def test_search_no_results(driver):
    log_step("Caut text random si verific ca nu exista rezultate")
    books = BooksPage(driver)
    books.open()
    books.search(_random_text())
    assert books.results_count() == 0


def test_open_book_details(driver):
    log_step("Deschid detaliile unei carti si verific URL + titlul")
    books = BooksPage(driver)
    details = BookDetailsPage(driver)
    books.open()
    title, _ = books.open_first_book_details()
    details.wait_loaded()
    assert "book=" in driver.current_url
    ui_title = details.get_title()
    if title and ui_title:
        assert title.lower() in ui_title.lower()
    elif title:
        isbn = driver.current_url.split("book=")[-1].split("&")[0]
        response = requests.get(config.API_URL, timeout=10)
        data = response.json().get("books", [])
        match = [b for b in data if b.get("isbn") == isbn]
        assert match, "Book not found in API for ISBN from URL"
        assert title.lower() in match[0].get("title", "").lower()


def test_back_to_books_from_details(driver):
    log_step("Din detalii revin in lista si verific ca tabelul este vizibil")
    books = BooksPage(driver)
    details = BookDetailsPage(driver)
    books.open()
    books.open_first_book_details()
    details.wait_loaded()
    driver.back()
    assert "/books" in driver.current_url
    assert books.table_visible() is True


def test_login_page_accessible(driver):
    log_step("Accesez pagina de login din butonul Login")
    books = BooksPage(driver)
    login = LoginPage(driver)
    books.open()
    books.go_to_login()
    assert "/login" in driver.current_url
    assert login.is_loaded() is True
