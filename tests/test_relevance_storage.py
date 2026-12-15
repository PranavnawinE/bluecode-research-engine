from storage.relevance_repository import save_relevance
from storage.company_repository import save_company
from storage.research_repository import get_company_id, save_research_source, save_evidence


def test_relevance_storage():

    # 1. Get an existing company.
    company_id = get_company_id("techflow.in")

    # 2. Get the existing evidence record.
    supabase = __import__(
        "storage.supabase_client",
        fromlist=["get_supabase_client"]
    ).get_supabase_client()

    evidence_response = (
        supabase.table("evidence_items")
        .select("id")
        .eq("company_id", company_id)
        .limit(1)
        .execute()
    )

    assert evidence_response.data, "No evidence record found."

    evidence_id = evidence_response.data[0]["id"]

    # 3. Get the sample ICP.
    icp_response = (
        supabase.table("icps")
        .select("id")
        .eq("name", "B2B SaaS Sales Automation")
        .limit(1)
        .execute()
    )

    assert icp_response.data, "Sample ICP not found."

    icp_id = icp_response.data[0]["id"]

    # 4. Create sample relevance result.
    relevance = {
        "relevance_score": 70,
        "relevance_level": "high",
        "matched_keywords": [
            "sales automation",
            "sales development representatives"
        ],
        "signal_matched": True
    }

    # 5. Save relevance.
    result = save_relevance(
        evidence_id,
        icp_id,
        relevance
    )

    print("\nSaved relevance:")
    print(result)

    assert result, "Relevance was not saved."

    print("\nRelevance storage test passed!")


if __name__ == "__main__":
    test_relevance_storage()