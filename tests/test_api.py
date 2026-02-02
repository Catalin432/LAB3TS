import requests

from utils import config
from utils.logger import log_step


def test_api_status_ok():
    log_step("API Books returneaza status 200")
    response = requests.get(config.API_URL, timeout=10)
    assert response.status_code == 200


def test_api_books_not_empty():
    log_step("API Books contine cheia 'books' si lista nevida")
    response = requests.get(config.API_URL, timeout=10)
    data = response.json()
    assert "books" in data
    assert isinstance(data["books"], list)
    assert len(data["books"]) > 0


def test_api_books_fields_valid():
    log_step("Verific campurile esentiale: isbn, title, author")
    response = requests.get(config.API_URL, timeout=10)
    data = response.json()
    for item in data.get("books", []):
        assert item.get("isbn")
        assert item.get("title")
        assert item.get("author")
