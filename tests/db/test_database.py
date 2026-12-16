import sqlite3
import os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'app', 'safeharbor.db'))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def test_audit_log_has_entries():
    """R6: audit_log should have entries after operations"""
    conn = get_db()
    rows = conn.execute("SELECT * FROM audit_log").fetchall()
    conn.close()
    assert len(rows) > 0, "audit_log is empty"


def test_policy_premium_correct():
    """After buying a policy, the premium should be stored correctly"""
    conn = get_db()
    rows = conn.execute("SELECT * FROM policies").fetchall()
    conn.close()
    assert len(rows) > 0, "No policies found"
    for row in rows:
        assert row['premium'] > 0, f"Policy {row['id']} has invalid premium"