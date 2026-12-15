
import re


def calculate_evidence_confidence(evidence):

    text = evidence.get("evidence_text", "").strip()

    if not text:
        return {
            "confidence_score": 0.0,
            "confidence_level": "low"
        }

    score = 0.30

    # 1. Specific numerical information.
    if re.search(r"\b\d+\b", text):
        score += 0.25

    # 2. Explicit business action.
    action_patterns = [
        r"\bhiring\b",
        r"\braised\b",
        r"\bexpanding\b",
        r"\blaunched\b",
        r"\badopted\b",
        r"\bimplemented\b"
    ]

    if any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in action_patterns
    ):
        score += 0.25

    # 3. Supporting keyword matches.
    if evidence.get("matched_keywords"):
        score += 0.20

    score = min(score, 1.0)

    if score >= 0.75:
        level = "high"
    elif score >= 0.50:
        level = "medium"
    else:
        level = "low"

    return {
        "confidence_score": round(score, 2),
        "confidence_level": level
    }
