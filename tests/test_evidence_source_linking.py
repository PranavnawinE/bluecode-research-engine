
from storage.research_repository import (
    get_company_id,
    save_research_source,
    save_evidence
)

from storage.supabase_client import get_supabase_client


def test_evidence_source_linking():

    supabase = get_supabase_client()

    company_id = get_company_id("techflow.in")

    # Synthetic source A
    page_a = {
        "url": "https://example.com/techflow/linking-test-a",
        "title": "Synthetic Hiring Test A",
        "content": "TechFlow is hiring twelve sales development representatives.",
        "is_test_data": True
    }

    # Synthetic source B
    page_b = {
        "url": "https://example.com/techflow/linking-test-b",
        "title": "Synthetic Hiring Test B",
        "content": "TechFlow is hiring twelve sales development representatives.",
        "is_test_data": True
    }

    source_a = save_research_source(page_a)
    source_b = save_research_source(page_b)

    evidence = {
        "signal_type": "sales_hiring",
        "description": "TechFlow hiring sales representatives",
        "evidence_text": (
            "TechFlow is hiring twelve sales development representatives."
        ),
        "source_url": page_a["url"],
        "source_title": page_a["title"]
    }

    # Save the same claim from source A twice.
    evidence_a1 = save_evidence(
        company_id, source_a["id"], evidence
    )

    evidence_a2 = save_evidence(
        company_id, source_a["id"], evidence
    )

    # Save the same claim from source B.
    evidence_b = dict(evidence)
    evidence_b["source_url"] = page_b["url"]
    evidence_b["source_title"] = page_b["title"]

    evidence_b1 = save_evidence(
        company_id, source_b["id"], evidence_b
    )

    # All saves should reuse the same evidence claim.
    assert evidence_a1["id"] == evidence_a2["id"]
    assert evidence_a1["id"] == evidence_b1["id"]

    # Verify exactly two source relationships exist.
    relationships = (
        supabase.table("evidence_sources")
        .select("id, source_id, is_active")
        .eq("evidence_id", evidence_a1["id"])
        .execute()
    )

    assert len(relationships.data) == 2

    assert all(
        item["is_active"] is True
        for item in relationships.data
    )

    source_ids = {
        item["source_id"] for item in relationships.data
    }

    assert source_ids == {
        source_a["id"],
        source_b["id"]
    }

    print("Evidence-source linking test passed!")
    print("One evidence claim:", evidence_a1["id"])
    print("Unique source relationships:", len(relationships.data))


if __name__ == "__main__":
    test_evidence_source_linking()
