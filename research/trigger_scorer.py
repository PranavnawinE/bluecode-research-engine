
from research.relevance_scorer import calculate_relevance


# Intrinsic strength of each business event.
TRIGGER_STRENGTH = {
    "sales_hiring": 90,
    "company_funding": 85,
    "business_expansion": 85,
    "technology_adoption": 75,
    "product_growth": 65,
    "leadership_change": 65,
}


def calculate_trigger_score(evidence, icp):
    """
    Calculate the ICP-specific trigger score for one evidence record.

    Evidence quality is scored separately by the ranking engine.
    Returns a score between 0 and 100.
    """

    evidence_type = evidence.get("evidence_type", "")
    evidence_text = evidence.get("evidence_text", "")

    # 1. Get the intrinsic strength of the event.
    base_strength = TRIGGER_STRENGTH.get(evidence_type, 0)

    if base_strength == 0:
        return {
            "trigger_score": 0,
            "base_strength": 0,
            "icp_relevance": 0,
            "status": "unknown_trigger_type"
        }

    # 2. Calculate relevance to the startup's ICP.
    relevance_input = {
        "signal_type": evidence_type,
        "evidence_text": evidence_text
    }

    relevance_result = calculate_relevance(relevance_input, icp)
    relevance_score = relevance_result["relevance_score"]

    # 3. Read evidence quality for reporting only.
    quality_score = evidence.get("quality_score")

    if quality_score is None:
        quality_score = 0

    quality_score = max(0, min(float(quality_score), 1))

    # 4. Calculate trigger score without evidence quality.
    trigger_score = (
        base_strength * (relevance_score / 100)
    )

    return {
        "trigger_score": round(trigger_score, 2),
        "base_strength": base_strength,
        "icp_relevance": relevance_score,
        "evidence_quality": quality_score,
        "matched_keywords": relevance_result["matched_keywords"],
        "signal_matched": relevance_result["signal_matched"],
        "status": "scored"
    }
