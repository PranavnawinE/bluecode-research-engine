
from storage.supabase_client import get_supabase_client
from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence,
    supersede_all_active_evidence
)


def test_evidence_source_superseding():

    supabase = get_supabase_client()
    company_id = get_company_id("techflow.in")

    page_a = {
        "url": "https://example.com/techflow/supersede-test-a",
        "title": "Supersede Test A",
        "content": "Synthetic hiring announcement source A.",
        "is_test_data": True
    }

    page_b = {
        "url": "https://example.com/techflow/supersede-test-b",
        "title": "Supersede Test B",
        "content": "Synthetic hiring announcement source B.",
        "is_test_data": True
    }

    source_a = save_research_source(page_a)
    source_b = save_research_source(page_b)

    evidence = {
        "signal_type": "sales_hiring",
        "description": "Synthetic hiring announcement",
        "evidence_text": (
            "TechFlow is hiring nine synthetic sales representatives."
        ),
        "source_url": page_a["url"],
        "source_title": page_a["title"]
    }

    saved = save_evidence(company_id, source_a["id"], evidence)

    evidence_b = dict(evidence)
    evidence_b["source_url"] = page_b["url"]
    evidence_b["source_title"] = page_b["title"]

    save_evidence(company_id, source_b["id"], evidence_b)

    # Deactivate Source A's relationship.
    supersede_all_active_evidence(company_id, source_a["id"])

    # Check that the claim remains active.
    claim = (
        supabase.table("evidence_items")
        .select("status")
        .eq("id", saved["id"])
        .single()
        .execute()
    )

    assert claim.data["status"] == "active"

    # Check that Source A is inactive and Source B is active.
    relationships = (
        supabase.table("evidence_sources")
        .select("source_id, is_active")
        .eq("evidence_id", saved["id"])
        .execute()
    )

    states = {
        item["source_id"]: item["is_active"]
        for item in relationships.data
    }

    assert states[source_a["id"]] is False
    assert states[source_b["id"]] is True

    print("Source superseding test passed!")
    print("Evidence claim remains active.")
    print("Source A inactive; Source B active.")


if __name__ == "__main__":
    test_evidence_source_superseding()
