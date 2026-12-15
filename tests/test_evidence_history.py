
from uuid import uuid4

from research.research_processor import process_webpage
from storage.supabase_client import get_supabase_client


def get_source_evidence(supabase, source_id):
    relationships = (
        supabase.table("evidence_sources")
        .select("evidence_id, is_active, superseded_at")
        .eq("source_id", source_id)
        .execute()
    )

    relationship_rows = relationships.data or []

    evidence_ids = list({
        row["evidence_id"] for row in relationship_rows
    })

    if not evidence_ids:
        return []

    evidence_response = (
        supabase.table("evidence_items")
        .select("id, evidence_type, evidence_text, status")
        .in_("id", evidence_ids)
        .execute()
    )

    evidence_by_id = {
        item["id"]: item
        for item in evidence_response.data or []
    }

    results = []

    for relationship in relationship_rows:
        evidence = evidence_by_id.get(relationship["evidence_id"])

        if evidence:
            results.append({
                **evidence,
                "relationship_active": relationship["is_active"],
                "relationship_superseded_at": relationship["superseded_at"]
            })

    return results


def test_evidence_history():

    supabase = get_supabase_client()

    test_url = (
        "https://example.com/techflow/evidence-history-test-"
        + str(uuid4())
    )

    original_page = {
        "company_domain": "techflow.in",
        "url": test_url,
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

    print("\nTEST 3: Verify source-specific evidence history")

    records = get_source_evidence(supabase, source_id)

    for record in records:
        print(
            record["evidence_type"],
            "|",
            record["evidence_text"],
            "| Evidence:", record["status"],
            "| Source active:", record["relationship_active"]
        )

    old_evidence = [
        r for r in records
        if "hiring five" in r["evidence_text"].lower()
    ]

    new_evidence = [
        r for r in records
        if "hiring twelve" in r["evidence_text"].lower()
    ]

    assert old_evidence, "Original hiring evidence was not found."

    assert all(
        not r["relationship_active"]
        for r in old_evidence
    ), "Old source relationship should be inactive."

    assert new_evidence, "Updated hiring evidence was not found."

    assert any(
        r["relationship_active"]
        for r in new_evidence
    ), "Updated hiring evidence should have an active source relationship."

    print("\nEvidence history test passed!")


if __name__ == "__main__":
    test_evidence_history()
