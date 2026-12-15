
from research.extractor import extract_signals
from validation.evidence_validator import validate_evidence


# Map the existing extractor's names to our standard signal taxonomy.
SIGNAL_NAME_MAPPING = {
    "sales_hiring": "sales_hiring",
    "funding": "company_funding",
    "expansion": "business_expansion",
    "technology_adoption": "technology_adoption",
    "product_growth": "product_growth"
}


def extract_validated_signals(webpage_data):

    validated_records = []

    for page in webpage_data.get("pages", []):

        # Step 1: Detect possible signals on this webpage.
        candidates = extract_signals({"pages": [page]})

        # Step 2: Validate each detected signal.
        for candidate in candidates:

            original_type = candidate["signal_type"]

            standard_type = SIGNAL_NAME_MAPPING.get(original_type)

            if not standard_type:
                continue

            validation = validate_evidence(
                page.get("content", ""),
                standard_type
            )

            # Step 3: Keep only validated evidence.
            if not validation["accepted"]:
                continue

            record = {
                "company_domain": page.get("company_domain"),
                "signal_type": standard_type,
                "description": validation["evidence_text"],
                "evidence_text": validation["evidence_text"],
                "source_url": page.get("url"),
                "source_title": page.get("title"),
                "published_date": page.get("published_date"),
                "matched_keywords": candidate["matched_keywords"],
                "validation_status": "accepted",
                "extraction_method": "keyword_plus_rule_validation"
            }

            validated_records.append(record)

    return validated_records
