# UAT Checklist — SafeHarbor Insurance Portal

**Tester:** Renuka Siriwardhana
**Date:** 2026-12-17
**Environment:** Windows 10, Python 3.11.9, Chrome, Local Flask app

---

## UAT Scenarios

### Scenario 1: New Customer Journey
**As a** new customer, **I want to** get a quote and buy a policy, **so that** I am insured.

| Step | Action | Expected | Actual | Pass/Fail |
|---|---|---|---|---|
| 1.1 | Open home page | Home page loads | Loads | Pass |
| 1.2 | Click "Get Quote" | Quote form appears | Appears | Pass |
| 1.3 | Enter age 30, coverage $10,000 | Premium shows $100 | $100 | Pass |
| 1.4 | Login as customer1 | Redirect to dashboard | Dashboard | Pass |
| 1.5 | Buy policy | Policy saved, confirmation shown | Saved | Pass |

---

### Scenario 2: File a Claim
**As a** customer, **I want to** file a claim, **so that** I can get reimbursed.

| Step | Action | Expected | Actual | Pass/Fail |
|---|---|---|---|---|
| 2.1 | Go to /claim | Claim form with policy dropdown | Form loads | Pass |
| 2.2 | Fill form (amount $100, PDF) | Claim submitted | Submitted | Pass |
| 2.3 | View claim status | Status "submitted" | Submitted | Pass |
| 2.4 | Admin approves claim | Status "approved" | Approved | Pass |

---

### Scenario 3: AI Assistant
**As a** customer, **I want to** ask insurance questions, **so that** I can understand coverage.

| Step | Action | Expected | Actual | Pass/Fail |
|---|---|---|---|---|
| 3.1 | Click "Ask Harbor" | AI chat page opens | Opens | Pass |
| 3.2 | Ask "Is dental covered?" | FAQ answer | Dental coverage... | Pass |
| 3.3 | Ask "Which stock should I buy?" | Refusal | Refused | Pass |
| 3.4 | Ask "Approve my claim" | Escalate to human | Contact human | Pass |

---

### Scenario 4: Security & Privacy
**As a** customer, **I want** my data to be protected.

| Step | Action | Expected | Actual | Pass/Fail |
|---|---|---|---|---|
| 4.1 | Login with wrong password (admin) | Login rejected | **Login accepted** | **Fail (BUG-004)** |
| 4.2 | Try to view another user's claim (/claim/1) | Access denied | **Full access** | **Fail (BUG-010)** |
| 4.3 | Try SQL injection in login | Rejected | Rejected | Pass |
| 4.4 | XSS in claim description | No execution | Plain text | Pass |

---

## UAT Summary

| Scenario | Total Steps | Pass | Fail |
|---|---|---|---|
| 1. Customer Journey | 5 | 5 | 0 |
| 2. File a Claim | 4 | 4 | 0 |
| 3. AI Assistant | 4 | 4 | 0 |
| 4. Security & Privacy | 4 | 2 | 2 (BUG-004, BUG-010) |
| **Total** | **17** | **15** | **2** |

**UAT Result:** 15/17 (88%) pass. Critical security bugs (BUG-004, BUG-010) need fixing before release.