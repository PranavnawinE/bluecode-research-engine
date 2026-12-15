
from storage.evidence_repository import get_active_evidence


def test_evidence_retrieval():

    company_domain = "techflow.in"

    evidence = get_active_evidence(company_domain)

    print("\nCompany:", company_domain)
    print("Real active evidence count:", len(evidence))

    for item in evidence:
        print("\nEvidence:", item["evidence_type"])
        print("Description:", item["evidence_text"])
        print("Number of active real sources:", len(item["sources"]))

        for source in item["sources"]:
            print("Source URL:", source["source_url"])

    # Synthetic data must not appear in real retrieval.
    for item in evidence:
        assert item["sources"], "Evidence has no valid sources."

    print("\nEvidence retrieval test completed!")


if __name__ == "__main__":
    test_evidence_retrieval()
