import pytest
from playwright.sync_api import sync_playwright, expect
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from pages.login_page import LoginPage


@pytest.fixture
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        yield page
        browser.close()


def test_valid_login(page):
    page.goto("http://127.0.0.1:5000/login")
    login = LoginPage(page)
    login.login("customer1", "pass123")
    expect(page).to_have_url("http://127.0.0.1:5000/dashboard")

def test_invalid_login(page):
    page.goto("http://127.0.0.1:5000/login")
    login = LoginPage(page)
    login.login("customer1", "wrongpassword")
    expect(page).to_have_url("http://127.0.0.1:5000/login")


def test_empty_login(page):
    page.goto("http://127.0.0.1:5000/login")
    login = LoginPage(page)
    login.login("", "")
    expect(page).to_have_url("http://127.0.0.1:5000/login")

