
from datetime import datetime


SIGNAL_KEYWORDS = {
    "sales_hiring": [
        "hiring", "sales development representative",
        "sales executive", "sales manager", "sdr"
    ],
    "funding": [
        "raised", "funding", "series a",
        "series b", "investment"
    ],
    "expansion": [
        "expanding", "expansion", "new markets",
        "international markets"
    ],
    "technology_adoption": [
        "crm", "sales automation",
        "sales platform", "sales software"
    ],
    "product_growth": [
        "product launch", "new product",
        "launched a product"
    ]
}


def extract_signals(webpage_data):
    results = []

    for page in webpage_data.get("pages", []):
        content = page.get("content", "")
        text = content.lower()

        for signal_type, keywords in SIGNAL_KEYWORDS.items():
            matched = [
                keyword for keyword in keywords
                if keyword in text
            ]

            if not matched:
                continue

            results.append({
                "company_domain": page.get("company_domain"),
                "signal_type": signal_type,
                "description": content,
                "matched_keywords": matched,
                "source_url": page.get("url"),
                "published_date": page.get("published_date"),
                "extraction_method": "keyword_baseline"
            })

    return results
