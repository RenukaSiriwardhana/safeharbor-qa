import pytest
from playwright.sync_api import sync_playwright, expect


@pytest.fixture
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        yield page
        browser.close()


def test_age_31_premium(page):
    page.goto("http://127.0.0.1:5000/quote")
    page.fill("input[name='age']", "31")
    page.select_option("select[name='coverage']", "10000")
    page.click("button[type='submit']")
    premium = page.locator(".premium-box .amount").inner_text()
    assert "130" in premium, f"Expected $130, got {premium} (BUG-005)"


def test_age_30_valid(page):
    page.goto("http://127.0.0.1:5000/quote")
    page.fill("input[name='age']", "30")
    page.select_option("select[name='coverage']", "10000")
    page.click("button[type='submit']")
    expect(page.locator(".premium-box .amount")).to_contain_text("$100")


def test_quote_age_boundary_valid(page):
    """Age 30 should be valid (boundary)"""
    page.goto("http://127.0.0.1:5000/quote")
    page.fill("input[name='age']", "30")
    page.select_option("select[name='coverage']", "10000")
    page.click("button[type='submit']")
    expect(page.locator(".premium-box .amount")).to_contain_text("$100")