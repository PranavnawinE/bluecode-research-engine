
import json

from discovery.normalizer import normalize_companies
from research.pipeline import extract_validated_signals

from storage.company_repository import save_company
from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence
)


def test_research_storage():

    # Load synthetic company data
    with open(
        "data/mock_hunter_response.json",
        "r",
        encoding="utf-8"
    ) as file:
        hunter_data = json.load(file)

    # Load synthetic webpage data
    with open(
        "data/mock_webpages.json",
        "r",
        encoding="utf-8"
    ) as file:
        webpage_data = json.load(file)

    # Step 1: Ensure all companies exist
    companies = normalize_companies(hunter_data)

    for company in companies:
        save_company({
            "name": company["name"],
            "domain": company["domain"],
            "country": company["country"],
            "industry": company["industry"],
            "employee_count": company["employee_count"]
        })

    # Step 2: Extract validated evidence
    evidence_records = extract_validated_signals(
        webpage_data
    )

    saved_count = 0

    # Step 3: Save each webpage and its evidence
    for page in webpage_data["pages"]:

        company_id = get_company_id(
            page["company_domain"]
        )

        source = save_research_source(page)

        page_evidence = [
            item for item in evidence_records
            if item["company_domain"] == page["company_domain"]
            and item["source_url"] == page["url"]
        ]

        for evidence in page_evidence:

            saved = save_evidence(
                company_id,
                source["id"],
                evidence
            )

            saved_count += 1

            print(
                "Saved evidence:",
                saved["evidence_type"],
                "for",
                page["company_domain"]
            )

    print("\nResearch storage test completed!")
    print("Validated evidence processed:", saved_count)


if __name__ == "__main__":
    test_research_storage()
