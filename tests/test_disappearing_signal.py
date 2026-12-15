
from research.research_processor import process_webpage
from storage.supabase_client import get_supabase_client


def test_disappearing_signal():

    supabase = get_supabase_client()

    original_page = {
        "company_domain": "techflow.in",
        "url": "https://example.com/techflow/disappearing-signal-test-2",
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

    print("Original funding and hiring evidence saved.")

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

    print("Updated webpage processed.")

    print("\nTEST 3: Verify evidence statuses")

    response = (
        supabase.table("evidence_items")
        .select("evidence_type, evidence_text, status")
        .eq("source_id", source_id)
        .execute()
    )

    records = response.data

    for record in records:
        print(
            record["evidence_type"],
            "|",
            record["status"],
            "|",
            record["evidence_text"]
        )

    funding_records = [
        r for r in records
        if r["evidence_type"] == "company_funding"
    ]

    hiring_records = [
        r for r in records
        if r["evidence_type"] == "sales_hiring"
    ]

    assert funding_records
    assert all(r["status"] == "superseded" for r in funding_records)

    assert any(r["status"] == "active" for r in hiring_records)

    print("\nDisappearing signal test passed!")


if __name__ == "__main__":
    test_disappearing_signal()
