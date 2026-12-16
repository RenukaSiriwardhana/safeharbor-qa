import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "http://127.0.0.1:5000"


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(2)
    yield driver
    driver.quit()


def test_selenium_valid_login(driver):
    driver.get(f"{BASE_URL}/login")
    driver.find_element(By.NAME, "username").send_keys("customer1")
    driver.find_element(By.NAME, "password").send_keys("pass123")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, 3).until(EC.url_contains("/dashboard"))
    assert "/dashboard" in driver.current_url


def test_selenium_invalid_login(driver):
    driver.get(f"{BASE_URL}/login")
    driver.find_element(By.NAME, "username").send_keys("customer1")
    driver.find_element(By.NAME, "password").send_keys("wrongpass")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    error = WebDriverWait(driver, 3).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".alert-error"))
    )
    assert "Invalid credentials" in error.text


def test_selenium_age_31_bug(driver):
    """BUG-005: Age 31 should be $130, but shows $100"""
    driver.get(f"{BASE_URL}/quote")
    driver.find_element(By.NAME, "age").send_keys("31")
    Select(driver.find_element(By.NAME, "coverage")).select_by_value("10000")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    premium = WebDriverWait(driver, 3).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".premium-box .amount"))
    ).text
    assert "130" in premium, f"Expected $130, got {premium} (BUG-005)"