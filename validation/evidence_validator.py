
import re


SIGNAL_RULES = {
    "sales_hiring": {
        "patterns": [
            r"\bhiring\b.{0,100}\b(sales|sdr|business development)\b",
            r"\b(recruiting|recruitment)\b.{0,100}\b(sales|sdr)\b",
            r"\b(sales|sdr)\b.{0,60}\b(roles|positions|representatives|executives|managers)\b"
        ]
    },

    "company_funding": {
        "patterns": [
            r"\braised\b.{0,100}\b(funding|million|investment|capital)\b",
            r"\b(series [a-f]|seed funding|venture funding)\b",
            r"\bsecured\b.{0,100}\b(funding|investment|capital)\b"
        ]
    },

    "business_expansion": {
        "patterns": [
            r"\b(expanding|expanded|expansion)\b",
            r"\b(new markets|international markets)\b",
            r"\b(entered|entering)\b.{0,100}\b(markets|countries|regions)\b"
        ]
    },

    "technology_adoption": {
        "patterns": [
            r"\b(adopted|implemented|deployed|migrated to|rolled out)\b"
            r".{0,100}\b(crm|software|platform|technology|automation)\b"
        ]
    },

    "product_growth": {
        "patterns": [
            r"\b(launched|launching|introduced|released)\b"
            r".{0,100}\b(new product|product line|platform|solution)\b",
            r"\b(new product launch|product release)\b"
        ]
    }
}


def split_sentences(text):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def validate_evidence(text, signal_type):

    if not text or not text.strip():
        return {
            "accepted": False,
            "reason": "Empty webpage content",
            "evidence_text": None
        }

    rules = SIGNAL_RULES.get(signal_type)

    if not rules:
        return {
            "accepted": False,
            "reason": "Unknown signal category",
            "evidence_text": None
        }

    sentences = split_sentences(text)

    for sentence in sentences:
        for pattern in rules["patterns"]:

            if re.search(pattern, sentence, re.IGNORECASE):

                return {
                    "accepted": True,
                    "reason": "Supporting sentence matched validation rule",
                    "evidence_text": sentence
                }

    return {
        "accepted": False,
        "reason": "No supporting sentence found",
        "evidence_text": None
    }
