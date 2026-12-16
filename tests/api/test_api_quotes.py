import requests

BASE_URL = "http://127.0.0.1:5000"


def test_api_quote_valid():
    response = requests.post(f"{BASE_URL}/api/quote", json={"age": 30, "coverage": 10000})
    assert response.status_code == 200
    assert response.json()["premium"] == 100.0


def test_api_quote_age_31_bug():
    """BUG-005: Age 31 should be 130, but returns 100"""
    response = requests.post(f"{BASE_URL}/api/quote", json={"age": 31, "coverage": 10000})
    assert response.status_code == 200
    assert response.json()["premium"] == 130.0  # Will FAIL - bug!


def test_api_quote_age_17_invalid():
    """Age 17 should be rejected (R1: 18-70)"""
    response = requests.post(f"{BASE_URL}/api/quote", json={"age": 17, "coverage": 10000})
    assert response.status_code == 400


def test_api_quote_age_71_invalid():
    """Age 71 should be rejected (R1: 18-70)"""
    response = requests.post(f"{BASE_URL}/api/quote", json={"age": 71, "coverage": 10000})
    assert response.status_code == 400


def test_api_quote_invalid_coverage():
    """Coverage 25000 not allowed (R3)"""
    response = requests.post(f"{BASE_URL}/api/quote", json={"age": 25, "coverage": 25000})
    assert response.status_code == 400