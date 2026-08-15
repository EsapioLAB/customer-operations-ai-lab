from app.support_workflow import run_support_workflow


def test_password_request_is_resolved():
    result = run_support_workflow("I forgot my password and cannot sign in.")
    assert result["status"] == "resolved"
    assert result["intent"] == "account_access"


def test_billing_request_is_resolved():
    result = run_support_workflow("Where can I find my invoice?")
    assert result["status"] == "resolved"
    assert result["intent"] == "billing"


def test_unknown_request_is_escalated():
    result = run_support_workflow("Something strange is happening with my account.")
    assert result["status"] == "escalated"
    assert result["intent"] == "unknown"


def test_security_request_is_escalated():
    result = run_support_workflow("I think someone hacked my account.")
    assert result["status"] == "escalated"
    assert result["handoff"]["status"] == "needs_human_review"
