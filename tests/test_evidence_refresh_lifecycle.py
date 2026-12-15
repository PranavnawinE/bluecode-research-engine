
from storage.supabase_client import get_supabase_client
from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence,
    supersede_all_active_evidence
)


def test_evidence_refresh_lifecycle():

    supabase = get_supabase_client()
    company_id = get_company_id("techflow.in")

    page_a = {
        "url": "https://example.com/techflow/lifecycle-a",
        "title": "Lifecycle Test A",
        "content": "Initial synthetic hiring announcement.",
        "is_test_data": True
    }

    page_b = {
        "url": "https://example.com/techflow/lifecycle-b",
        "title": "Lifecycle Test B",
        "content": "Supporting synthetic hiring announcement.",
        "is_test_data": True
    }

    source_a = save_research_source(page_a)
    source_b = save_research_source(page_b)

    evidence = {
        "signal_type": "sales_hiring",
        "description": "Synthetic sales hiring announcement",
        "evidence_text": (
            "TechFlow is hiring eleven synthetic sales representatives."
        ),
        "source_url": page_a["url"],
        "source_title": page_a["title"]
    }

    # Save the same claim from two sources.
    claim = save_evidence(company_id, source_a["id"], evidence)

    evidence_b = dict(evidence)
    evidence_b["source_url"] = page_b["url"]
    evidence_b["source_title"] = page_b["title"]

    save_evidence(company_id, source_b["id"], evidence_b)

    # Simulate Source A changing and removing its old claim.
    supersede_all_active_evidence(company_id, source_a["id"])

    # Verify that the claim remains active through Source B.
    claim_response = (
        supabase.table("evidence_items")
        .select("status")
        .eq("id", claim["id"])
        .single()
        .execute()
    )

    assert claim_response.data["status"] == "active"

    # Simulate Source B also removing the claim.
    supersede_all_active_evidence(company_id, source_b["id"])

    # Now no active source supports the claim.
    final_response = (
        supabase.table("evidence_items")
        .select("status")
        .eq("id", claim["id"])
        .single()
        .execute()
    )

    assert final_response.data["status"] == "superseded"

    print("Evidence refresh lifecycle test passed!")
    print("One active source preserved the claim.")
    print("Claim superseded after all sources became inactive.")


if __name__ == "__main__":
    test_evidence_refresh_lifecycle()
