
import re

from research.relevance_scorer import calculate_relevance


INTENT_INDICATORS = {
    "vendor_evaluation": {
        "patterns": [
            r"\bevaluating\b.{0,60}\b(vendors|solutions|platforms|tools)\b",
            r"\bcomparing\b.{0,60}\b(vendors|solutions|platforms|tools)\b",
            r"\brequesting proposals\b",
            r"\bshortlisting (vendors|providers)\b"
        ],
        "weight": 30
    },

    "implementation": {
        "patterns": [
            r"\bimplementing (a |new )?(system|platform|solution|software)\b",
            r"\bdeploying (a |new )?(system|platform|solution|software)\b",
            r"\blooking to implement\b",
            r"\bplanning to adopt\b"
        ],
        "weight": 25
    },

    "budget": {
        "patterns": [
            r"\ballocated budget\b",
            r"\bapproved budget\b",
            r"\bincreased budget for\b",
            r"\bbudget allocated for\b"
        ],
        "weight": 25
    },

    "operational_pain": {
        "patterns": [
            r"\bmanual processes\b",
            r"\bworkflow inefficienc(y|ies)\b",
            r"\bstruggling with\b",
            r"\boperational bottleneck(s)?\b",
            r"\bprocess automation\b"
        ],
        "weight": 15
    },

    "urgent_need": {
        "patterns": [
            r"\bimmediate requirement\b",
            r"\burgently need\b",
            r"\burgently seeking\b.{0,40}\b(solution|tool|platform|software)\b",
            r"\bcritical requirement\b",
            r"\bseeking a solution immediately\b"
        ],
        "weight": 20
    }
}


def calculate_intent_score(evidence_records, icp):
    """
    Calculate ICP-aware buying-intent scores.

    First detects buying-intent indicators.
    Then adjusts the score according to ICP relevance.

    Returns one result per evidence record.
    """

    results = []

    for index, evidence in enumerate(evidence_records):

        evidence_text = evidence.get("evidence_text", "")
        evidence_type = evidence.get("evidence_type", "")

        # 1. Detect buying-intent indicators.
        matched_indicators = []
        raw_intent_score = 0

        for indicator, config in INTENT_INDICATORS.items():

            matched = any(
                re.search(pattern, evidence_text, re.IGNORECASE)
                for pattern in config["patterns"]
            )

            if matched:
                raw_intent_score += config["weight"]
                matched_indicators.append(indicator)

        raw_intent_score = min(raw_intent_score, 100)

        # 2. Calculate relevance to the startup's ICP.
        relevance_input = {
            "signal_type": evidence_type,
            "evidence_text": evidence_text
        }

        relevance_result = calculate_relevance(
            relevance_input,
            icp
        )

        icp_relevance = relevance_result["relevance_score"]

        # 3. Adjust buying intent using ICP relevance.
        final_intent_score = (
            raw_intent_score * (icp_relevance / 100)
        )

        results.append({
            "index": index,
            "raw_intent_score": raw_intent_score,
            "icp_relevance": icp_relevance,
            "intent_score": round(final_intent_score, 2),
            "matched_indicators": matched_indicators,
            "matched_keywords": relevance_result["matched_keywords"],
            "status": (
                "intent_indicators_found"
                if matched_indicators
                else "no_clear_intent"
            )
        })

    return results
