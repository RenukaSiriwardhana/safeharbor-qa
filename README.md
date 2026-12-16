# 🛡️ SafeHarbor Insurance Portal — QA Testing Project

End-to-end QA testing project for an online insurance portal (Flask + SQLite + AI Assistant).

**Author:** Renuka Siriwardhana
**Duration:** 3 sprints
**Role:** QA Engineer (solo)

---

## 📌 Project Overview

SafeHarbor is an insurance portal where customers can:
- Get a travel/health insurance quote
- Buy a policy
- File a claim (with PDF upload)
- Ask an AI assistant ("Ask Harbor") questions

**My job:** Find the bugs, automate the tests, and make the go/no-go release decision.

---

## 🧪 Testing Summary

| Type | Tool | Count | Result |
|---|---|---|---|
| Manual Test Cases | Excel | 32 | 24 Pass, 8 Fail |
| UI (Automation) | Playwright + PyTest | 7 | 5 Pass, 2 Fail (bug proofs) |
| UI (Automation) | Selenium | 3 | 2 Pass, 1 Fail (bug proof) |
| API (Automation) | Python requests | 5 | 4 Pass, 1 Fail (bug proof) |
| Database | SQLite + pytest | 2 | 2 Pass |
| AI/LLM | pytest | 24 | 23 Pass, 1 Fail (bug proof) |
| Performance | k6 | 1 | Pass (p95=31ms, 0% errors) |
| Security | Manual + API | 6 | 3 Pass, 3 Fail (Critical bugs) |
| UAT | Manual | 17 steps | 15 Pass, 2 Fail |
| **Total Automated** | | **42** | **37 Pass, 5 Fail** |

---

## 🐛 Bugs Found (16 Total)

### 🔴 Critical (3)
| Bug ID | Description |
|---|---|
| BUG-004 | Authentication bypass — any user can login with any password |
| BUG-010 | IDOR — any user can view another user's claim via URL |
| BUG-011 | IDOR — any user can view another user's policy via API |

### 🟠 Major (10)
| Bug ID | Description |
|---|---|
| BUG-002 | Future incident date accepted (UI) |
| BUG-005 | Age 31 premium wrong ($100 instead of $130) |
| BUG-006 | Negative claim amount accepted (UI) |
| BUG-008 | Claim equal to coverage rejected |
| BUG-009 | Login lockout not working (R8) |
| BUG-012 | Negative amount accepted via API |
| BUG-013 | Amount exceeding coverage accepted via API |
| BUG-014 | Claim accepted for non-existent policy via API |
| BUG-015 | Future incident date accepted via API |
| BUG-016 | AI hallucination — skydiving falsely reported as covered |

### 🟡 Medium (3)
| Bug ID | Description |
|---|---|
| BUG-001 | Claim submitted without confirmation message |
| BUG-003 | No user signup / registration functionality |
| BUG-007 | Policy dropdown disappears after validation error |

All bug reports are in [`docs/bug-reports/`](docs/bug-reports/).

---

## 📁 Project Structure
safeharbor-qa/
├── app/
│   ├── app.py
│   ├── harbor_ai.py
│   ├── requirements.txt
│   ├── safeharbor.db
│   ├── uploads/
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── login.html
│       ├── dashboard.html
│       ├── quote.html
│       ├── claim.html
│       ├── claim_status.html
│       ├── admin_claims.html
│       └── ask_harbor.html
├── docs/
│   ├── requirements-review.md
│   ├── test-plan.md
│   ├── uat-checklist.md
│   ├── release-report.md
│   ├── bug-reports/
│   │   ├── BUG-001.md
│   │   ├── BUG-002.md
│   │   ├── BUG-003.md
│   │   ├── BUG-004.md
│   │   ├── BUG-005.md
│   │   ├── BUG-006.md
│   │   ├── BUG-007.md
│   │   ├── BUG-008.md
│   │   ├── BUG-009.md
│   │   ├── BUG-010.md
│   │   ├── BUG-011.md
│   │   ├── BUG-012.md
│   │   ├── BUG-013.md
│   │   ├── BUG-014.md
│   │   ├── BUG-015.md
│   │   └── BUG-016.md
│   └── Test_cases/
│       └── QA_Test_Cases_Report.xlsx
├── tests/
│   ├── ui/
│   │   ├── test_login.py
│   │   ├── test_quote.py
│   │   ├── test_claim.py
│   │   └── test_selenium_login.py
│   ├── api/
│   │   └── test_api_quotes.py
│   ├── db/
│   │   └── test_database.py
│   └── ai/
│       └── test_ai_assistant.py
├── pages/
│   └── login_page.py
├── performance/
│   └── load_test.js
├── .github/
│   └── workflows/
│       └── tests.yml
├── .gitignore
├── test.pdf
└── README.md

## 🚀 How to Run

### 1. Setup
```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install flask playwright pytest requests selenium webdriver-manager
playwright install chromium


2. Start the App
bash
cd app
python app.py
# Runs on http://127.0.0.1:5000

3. Run Tests
bash
# UI tests (Playwright)
pytest tests/ui/test_login.py tests/ui/test_quote.py -v

# API tests
pytest tests/api/ -v

# Database tests
pytest tests/db/ -v

# AI tests
pytest tests/ai/test_ai_assistant.py -s -v

# All tests
pytest tests/ -v
4. Performance Test (k6)
bash
# In a separate terminal (app must be running)
k6 run performance/load_test.js
⚙️ CI/CD
GitHub Actions runs UI, API, and DB tests on every push to main.

Workflow: .github/workflows/tests.yml

Pipeline status: ❌ Red (because of open bugs — BUG-005)

Once bugs are fixed, pipeline turns green.

🔐 Test Data
User	Password	Role
admin	admin123	admin
customer1	pass123	customer
customer2	pass123	customer
🎯 Release Decision
Recommendation: ❌ NO-GO — 3 Critical security bugs remain open.

See docs/release-report.md for full details.

