
from research.research_processor import process_webpage
from storage.supabase_client import get_supabase_client


def test_evidence_history():

    supabase = get_supabase_client()

    original_page = {
        "company_domain": "techflow.in",
        "url": "https://example.com/techflow/evidence-history-test",
        "title": "TechFlow Hiring Announcement",
        "published_date": "2026-12-01",
        "content": (
            "TechFlow Solutions is hiring five "
            "Sales Development Representatives."
        )
    }

    print("\nTEST 1: Save original evidence")

    first = process_webpage(original_page)

    assert first["evidence_saved"] > 0

    source_id = first["source_id"]

    print("Original evidence saved.")

    print("\nTEST 2: Update webpage content")

    updated_page = {
        **original_page,
        "content": (
            "TechFlow Solutions is hiring twelve "
            "Sales Development Representatives."
        )
    }

    second = process_webpage(updated_page)

    assert second["status"] == "changed"
    assert second["evidence_saved"] > 0

    print("Updated evidence saved.")

    print("\nTEST 3: Check evidence history")

    response = (
        supabase
        .table("evidence_items")
        .select("id, evidence_text, status, superseded_at")
        .eq("source_id", source_id)
        .eq("evidence_type", "sales_hiring")
        .order("created_at")
        .execute()
    )

    records = response.data

    for record in records:
        print("\nEvidence:", record["evidence_text"])
        print("Status:", record["status"])
        print("Superseded at:", record["superseded_at"])

    superseded = [
        record for record in records
        if record["status"] == "superseded"
    ]

    active = [
        record for record in records
        if record["status"] == "active"
    ]

    assert len(superseded) >= 1
    assert len(active) >= 1

    print("\nEvidence history test passed!")


if __name__ == "__main__":
    test_evidence_history()
