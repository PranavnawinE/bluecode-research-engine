
from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence,
    supersede_all_active_evidence
)
from storage.supabase_client import get_supabase_client


def test_evidence_reactivation():

    supabase = get_supabase_client()
    company_domain = "techflow.in"
    company_id = get_company_id(company_domain)

    # Create a dedicated synthetic source for this test.
    page = {
        "url": "https://example.com/techflow/reactivation-test",
        "title": "TechFlow Reactivation Test",
        "content": (
            "TechFlow announced a new dedicated sales "
            "automation team for its growing business."
        ),
        "company_domain": company_domain
    }

    source = save_research_source(page)
    source_id = source["id"]

    # Unique claim text prevents interference with other tests.
    evidence = {
        "signal_type": "sales_hiring",
        "description": "TechFlow is expanding its sales automation team.",
        "evidence_text": (
            "TechFlow announced a new dedicated sales "
            "automation team for its growing business."
        ),
        "source_url": page["url"],
        "source_title": page["title"],
        "matched_keywords": ["sales automation"],
        "extraction_method": "test",
        "validation_status": "validated"
    }

    # First save: create or retrieve the evidence claim.
    first_saved = save_evidence(company_id, source_id, evidence)
    evidence_id = first_saved["id"]

    # Supersede the source and its evidence relationship.
    supersede_all_active_evidence(company_id, source_id)

    # Verify the claim became superseded.
    superseded = (
        supabase.table("evidence_items")
        .select("status")
        .eq("id", evidence_id)
        .single()
        .execute()
    )

    assert superseded.data["status"] == "superseded"

    # Save the same claim from the same source again.
    second_saved = save_evidence(company_id, source_id, evidence)

    assert second_saved["id"] == evidence_id
    assert second_saved["status"] == "active"

    # Verify the source relationship is active again.
    relationship = (
        supabase.table("evidence_sources")
        .select("is_active", "superseded_at")
        .eq("evidence_id", evidence_id)
        .eq("source_id", source_id)
        .single()
        .execute()
    )

    assert relationship.data["is_active"] is True
    assert relationship.data["superseded_at"] is None

    # Verify that no duplicate claim was created.
    duplicate_check = (
        supabase.table("evidence_items")
        .select("id")
        .eq("company_id", company_id)
        .eq("fingerprint", first_saved["fingerprint"])
        .execute()
    )

    assert len(duplicate_check.data) == 1

    print("Evidence reactivation test passed!")
    print("Original evidence ID:", evidence_id)
    print("Claim successfully reactivated.")
    print("Source relationship successfully reactivated.")
    print("No duplicate evidence claim created.")


if __name__ == "__main__":
    test_evidence_reactivation()
