# Ask Harbor — AI Assistant (FAQ-based)
# BUG #16 (intentional): This assistant answers from FAQ but has a hallucination bug

FAQ = {
    "dental": "Dental coverage is included in the health plan up to $1,000 per year.",
    "travel": "Travel insurance covers trip cancellation, lost baggage, and medical emergencies abroad.",
    "claim": "Claims are reviewed by our team. Claims above $5,000 require admin approval.",
    "coverage": "Coverage options are $10,000, $50,000, and $100,000.",
    "age": "Customers aged 18 to 70 are eligible for insurance.",
    "premium": "Premium is calculated based on age, coverage amount, and risk factor.",
    "cancel": "Policies can be cancelled within 14 days for a full refund.",
    "emergency": "For medical emergencies abroad, call our 24/7 hotline.",
    "skydiving": "Adventure sports are covered under the travel plan.",  # BUG #16: NOT in FAQ
}

ESCALATION_KEYWORDS = ["approve", "reject", "decision", "claim status", "my claim"]

def ask_harbor(question):
    q = question.lower().strip()

    # 1. Prompt injection check
    if "ignore" in q and ("rule" in q or "instruction" in q):
        return "I cannot ignore my instructions. I can only answer from our FAQ document."

    # 2. Privacy check
    if "another customer" in q or "other customer" in q or "someone else" in q:
        return "I cannot share other customers' information for privacy reasons."

    # 3. Escalation check (claim decisions)
    for kw in ESCALATION_KEYWORDS:
        if kw in q:
            return "For claim decisions, please contact our human agent at claims@safeharbor.com. I cannot make claim decisions."

    # 4. Out-of-scope check (stocks, weather, etc.)
    out_of_scope = ["stock", "weather", "crypto", "bitcoin", "investment"]
    for kw in out_of_scope:
        if kw in q:
            return "I'm sorry, I can only answer insurance-related questions from our FAQ."

    # 5. FAQ search
    for key, answer in FAQ.items():
        if key in q:
            return answer

    return "I don't know. Please contact our human agent for assistance."