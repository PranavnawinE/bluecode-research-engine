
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


NEGATION_PATTERNS = [
    r"\bnot\b",
    r"\bnever\b",
    r"\bno longer\b",
    r"\bisn't\b",
    r"\baren't\b",
    r"\bwasn't\b",
    r"\bweren't\b",
    r"\bhasn't\b",
    r"\bhaven't\b",
    r"\bdidn't\b",
    r"\bdoesn't\b",
    r"\bcannot\b",
    r"\bcan't\b",
    r"\bno plans to\b",
    r"\bnot interested in\b",
    r"\bnot a priority\b"
]


HISTORICAL_PATTERNS = [
    r"\blast year\b",
    r"\bpreviously\b",
    r"\bformerly\b",
    r"\bin the past\b",
    r"\bhistorically\b",
    r"\bused to\b",
    r"\bformer(?:ly)?\b",
    r"\bin 20\d{2}\b",
    r"\bago\b"
]


HYPOTHETICAL_PATTERNS = [
    r"\bmay\b",
    r"\bmight\b",
    r"\bcould\b",
    r"\bwould\b",
    r"\bpossibly\b",
    r"\bpotentially\b",
    r"\bif we\b",
    r"\bif the company\b",
    r"\bif they\b"
]


def split_sentences(text):
    """
    Split evidence into sentences so that context in one sentence
    does not automatically invalidate another sentence.
    """

    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text)
        if sentence.strip()
    ]


def has_blocking_context(sentence):
    """
    Conservatively reject evidence containing explicit negation,
    historical context or hypothetical language.

    This is a rule-based baseline, not a full natural-language
    understanding system.
    """

    context_patterns = (
        NEGATION_PATTERNS
        + HISTORICAL_PATTERNS
        + HYPOTHETICAL_PATTERNS
    )

    return any(
        re.search(pattern, sentence, re.IGNORECASE)
        for pattern in context_patterns
    )


def has_current_positive_match(text, patterns):
    """
    Detect an indicator only when its sentence does not contain
    an obvious negative, historical or hypothetical qualifier.
    """

    for sentence in split_sentences(text):

        if has_blocking_context(sentence):
            continue

        for pattern in patterns:
            if re.search(pattern, sentence, re.IGNORECASE):
                return True

    return False


def calculate_intent_score(evidence_records, icp):
    """
    Calculate ICP-aware buying-intent scores.

    Detects intent indicators only in sentences that pass
    basic context filtering, then adjusts the score according
    to ICP relevance.

    Returns one result per evidence record.
    """

    results = []

    for index, evidence in enumerate(evidence_records):

        evidence_text = evidence.get("evidence_text", "")
        evidence_type = evidence.get("evidence_type", "")

        matched_indicators = []
        raw_intent_score = 0

        for indicator, config in INTENT_INDICATORS.items():

            matched = has_current_positive_match(
                evidence_text,
                config["patterns"]
            )

            if matched:
                raw_intent_score += config["weight"]
                matched_indicators.append(indicator)

        raw_intent_score = min(raw_intent_score, 100)

        relevance_input = {
            "signal_type": evidence_type,
            "evidence_text": evidence_text
        }

        relevance_result = calculate_relevance(
            relevance_input,
            icp
        )

        icp_relevance = relevance_result["relevance_score"]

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
