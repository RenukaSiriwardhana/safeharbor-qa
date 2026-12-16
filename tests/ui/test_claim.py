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
def test_negative_claim_amount(page):
    page.goto("http://127.0.0.1:5000/login")
    login = LoginPage(page)
    login.login("customer1", "pass123")
    page.goto("http://127.0.0.1:5000/claim")
    page.select_option("select[name='policy_id']", index=0)
    page.fill("input[name='incident_date']", "2026-12-01")
    page.fill("input[name='amount']", "-100")
    page.fill("textarea[name='description']", "negative amount test")
    page.set_input_files("input[name='file']", "test.pdf")
    page.click("button[type='submit']")
    # BUG-006: -100 should be rejected, but it is accepted
    expect(page.locator(".alert-error")).to_contain_text("Amount must be positive")