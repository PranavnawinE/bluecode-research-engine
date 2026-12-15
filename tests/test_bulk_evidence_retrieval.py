
from storage.evidence_repository import get_all_active_test_evidence


def test_bulk_evidence_retrieval():

    evidence_records = get_all_active_test_evidence()

    print("\nBULK TEST EVIDENCE RETRIEVAL")
    print("Total unique evidence records:", len(evidence_records))

    evidence_ids = [
        item["id"] for item in evidence_records
    ]

    # Every evidence claim should appear only once.
    assert len(evidence_ids) == len(set(evidence_ids))

    # Every retrieved record must have at least one supporting source.
    for item in evidence_records:
        assert len(item["sources"]) > 0

    for item in evidence_records[:5]:
        print("\nCompany:", item["company_domain"])
        print("Evidence:", item["evidence_type"])
        print("Sources:", len(item["sources"]))

    assert len(evidence_records) > 0, "No active test evidence was retrieved."

    print("\nBulk evidence retrieval test passed!")


if __name__ == "__main__":
    test_bulk_evidence_retrieval()
