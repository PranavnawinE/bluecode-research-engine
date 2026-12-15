
from uuid import uuid4

from research.research_processor import process_webpage
from storage.supabase_client import get_supabase_client

from tests.test_evidence_history import get_source_evidence


def test_disappearing_signal():

    supabase = get_supabase_client()

    test_url = (
        "https://example.com/techflow/disappearing-signal-test-"
        + str(uuid4())
    )

    original_page = {
        "company_domain": "techflow.in",
        "url": test_url,
        "title": "TechFlow Company Update",
        "published_date": "2026-12-01",
        "content": (
            "TechFlow Solutions has raised 10 million dollars "
            "in Series A funding. The company is also hiring "
            "five Sales Development Representatives."
        )
    }

    print("\nTEST 1: Save original evidence")

    first = process_webpage(original_page)

    assert first["evidence_saved"] >= 2

    source_id = first["source_id"]

    print("\nTEST 2: Remove funding signal")

    updated_page = {
        **original_page,
        "content": (
            "TechFlow Solutions is hiring twelve "
            "Sales Development Representatives."
        )
    }

    second = process_webpage(updated_page)

    assert second["status"] == "changed"
    assert second["evidence_saved"] >= 1

    print("\nTEST 3: Verify source-specific evidence statuses")

    records = get_source_evidence(supabase, source_id)

    for record in records:
        print(
            record["evidence_type"],
            "|",
            record["evidence_text"],
            "| Evidence:", record["status"],
            "| Source active:", record["relationship_active"]
        )

    funding_records = [
        r for r in records
        if r["evidence_type"] == "company_funding"
    ]

    hiring_records = [
        r for r in records
        if r["evidence_type"] == "sales_hiring"
    ]

    assert funding_records, "Original funding evidence was not found."

    assert all(
        not r["relationship_active"]
        for r in funding_records
    ), "Funding relationship should be inactive for the updated source."

    assert hiring_records, "Hiring evidence was not found."

    assert any(
        r["relationship_active"]
        and "hiring twelve" in r["evidence_text"].lower()
        for r in hiring_records
    ), "Updated hiring evidence should remain supported by this source."

    print("\nDisappearing signal test passed!")


if __name__ == "__main__":
    test_disappearing_signal()
