"""Simple rule-based customer support workflow.

This is intentionally dependency-free so the workflow can be understood
before an LLM is introduced as the classification and response layer.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent.parent
KB_PATH = BASE_DIR / "data" / "knowledge_base.json"


def load_knowledge_base() -> list[dict[str, Any]]:
    with KB_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)["articles"]


def classify_intent(message: str) -> str:
    text = message.lower()

    if any(word in text for word in ["password", "login", "sign in"]):
        return "account_access"
    if any(word in text for word in ["invoice", "receipt", "billing", "charge"]):
        return "billing"
    if any(word in text for word in ["download", "export", "error", "broken"]):
        return "technical_issue"
    if any(word in text for word in ["how do i", "how can i", "where do i"]):
        return "how_to"
    if any(word in text for word in ["feature", "request", "would be nice"]):
        return "feature_request"
    if any(word in text for word in ["human", "agent", "representative", "person"]):
        return "escalation"
    return "unknown"


def find_article(message: str, intent: str, articles: list[dict[str, Any]]) -> dict[str, Any] | None:
    text = message.lower()
    candidates = [article for article in articles if article["intent"] == intent]

    best_article = None
    best_score = 0
    for article in candidates:
        score = sum(keyword in text for keyword in article["keywords"])
        if score > best_score:
            best_article = article
            best_score = score

    return best_article


def should_escalate(message: str, intent: str, article: dict[str, Any] | None) -> bool:
    text = message.lower()
    explicit_handoff = any(word in text for word in ["human", "agent", "representative"])
    security_issue = any(word in text for word in ["hacked", "stolen", "security", "unauthorized"])
    return explicit_handoff or security_issue or intent == "unknown" or article is None


def build_escalation_context(message: str, intent: str) -> dict[str, str]:
    return {
        "customer_message": message,
        "detected_intent": intent,
        "status": "needs_human_review",
    }


def run_support_workflow(message: str) -> dict[str, Any]:
    articles = load_knowledge_base()
    intent = classify_intent(message)
    article = find_article(message, intent, articles)

    if should_escalate(message, intent, article):
        return {
            "status": "escalated",
            "intent": intent,
            "response": "I want to make sure this gets handled correctly. I’m going to route this to a support specialist with the details you provided.",
            "handoff": build_escalation_context(message, intent),
        }

    return {
        "status": "resolved",
        "intent": intent,
        "knowledge_article": article["id"],
        "response": article["answer"],
    }


if __name__ == "__main__":
    examples = [
        "I forgot my password and can't sign in.",
        "Where can I find my latest invoice?",
        "My video won't download.",
        "I think someone hacked my account.",
    ]

    for example in examples:
        print(f"Customer: {example}")
        print(run_support_workflow(example))
        print()
